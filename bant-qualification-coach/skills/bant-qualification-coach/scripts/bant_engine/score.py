"""The arithmetic of a BANT score. Pure functions over the tables and the evidence of one lead.

A piece of evidence names a sign from a closed list. The sign fixes the letter
and the level the evidence can reach: 1 a hypothesis of the founder, 2 the
customer said it, 3 the customer gave a number, a name, a date or a deed. A
letter stands at the highest level its supporting evidence reaches. Evidence
that contradicts a sign gives no level; it marks the letter.

Nothing here decides anything about a lead. The thresholds are rows of the
tables, where the author can read and change them.
"""

from ._core import rules, state as st

SUPPORTS, CONTRADICTS = "supports", "contradicts"
HYPOTHESIS, CUSTOMER = "hypothesis", "customer"


def sign_of(tables, sign_id):
    for sign in tables["signs"]:
        if sign["id"] == sign_id:
            return sign
    raise st.StateError("unknown sign %r" % (sign_id,))


def signs_for(tables, kind, letter=None):
    """The signs that apply to one type of customer, in the order of the table."""
    return [sign for sign in tables["signs"] if kind in sign["types"] and letter in (None, sign["letter"])]


def wants_value(sign, item):
    """True when the evidence could reach level 3 and the thing the customer gave was not written down."""
    return (item["direction"] == SUPPORTS and item["basis"] == CUSTOMER and sign["level"] == 3
            and bool(sign.get("needs_value")) and not item.get("value"))


def item_level(sign, item):
    """The level one piece of evidence reaches."""
    if item["direction"] != SUPPORTS:
        return 0
    if item["basis"] == HYPOTHESIS:
        return 1
    if wants_value(sign, item):
        return 2
    return sign["level"]


def is_stale(item, today, days):
    return st.days_between(item["date"], today) > days


def letter_rows(tables, items, today):
    """One row for every letter, in the order of the table: its level and what the level rests on."""
    days = tables["settings"]["stale_days"]
    rows = []
    for letter in tables["letters"]:
        mine = [item for item in items if item["letter"] == letter["id"]]
        levels = {item["id"]: item_level(sign_of(tables, item["sign"]), item) for item in mine}
        level = max(levels.values(), default=0)
        top = [item for item in mine if level > 0 and levels[item["id"]] == level]
        against = [item for item in mine if item["direction"] == CONTRADICTS]
        rows.append({"id": letter["id"], "letter": letter["letter"], "level": level,
                     "top": [item["id"] for item in top], "against": [item["id"] for item in against],
                     "contradicted": bool(against),
                     "stale": bool(top) and all(is_stale(item, today, days) for item in top),
                     "unverified": level >= 2 and not any(item.get("verified") for item in top)})
    return rows


def code_of(rows):
    """The score in one line, such as N3 A2 B1- T0. A minus marks a letter the customer answered against."""
    return " ".join("%s%d%s" % (row["letter"], row["level"], "-" if row["contradicted"] else "") for row in rows)


def total_of(rows):
    return sum(row["level"] for row in rows)


def out_of(tables):
    return len(tables["letters"]) * (len(tables["levels"]) - 1)


def band_of(tables, total):
    """The total on the founder's own scale of 1 to 5, so that the two can be set side by side."""
    return min(5, 1 + total // tables["settings"]["band_step"])


def facts(tables, rows, items, confidence=None):
    """What the rule tables ask about one lead."""
    total = total_of(rows)
    view = {row["id"]: row["level"] for row in rows}
    view.update(total=total, items=len(items), band=band_of(tables, total),
                contradicted=sum(1 for row in rows if row["contradicted"]),
                need_contradicted=any(row["contradicted"] for row in rows if row["id"] == "need"),
                stale_ids=[row["id"] for row in rows if row["stale"]],
                unverified_ids=[row["id"] for row in rows if row["unverified"]],
                gap_alert=tables["settings"]["gap_alert"], stale_days=tables["settings"]["stale_days"])
    if confidence is not None:
        view.update(confidence=confidence, gap=confidence - view["band"], gap_down=view["band"] - confidence)
    return view


def advice_for(tables, view):
    """The first row of the advice table whose conditions hold, and the recommendation it gives."""
    for row in tables["advice_rows"]:
        if rules.meets(row, view):
            for advice in tables["advice"]:
                if advice["id"] == row["gives"]:
                    return row, advice
    raise st.StateError("the advice table has no row that always holds")


def open_signs(tables, kind, items):
    """The signs the customer has not yet answered, for or against. A hypothesis does not close a sign."""
    answered = {item["sign"] for item in items if item["basis"] == CUSTOMER}
    return [sign for sign in signs_for(tables, kind) if sign["id"] not in answered]


def question_of(tables, kind, sign, reference):
    """One question a sign points at: from the frame of the customer's type, or from the bank by its id."""
    name, _, explicit = reference.partition(":")
    if name == "frame":
        for row in tables["frame"]:
            if row["id"] == sign["letter"]:
                asked = explicit or kind
                return {"id": "frame:%s:%s" % (row["id"], asked),
                        "he": row["%s_he" % asked], "en": row["%s_en" % asked]}
    for question in tables["questions"].get(sign["letter"], []):
        if question["id"] == reference:
            return {"id": question["id"], "he": question["he"], "en": question["en"]}
    raise st.StateError("sign %s points at a question that does not exist: %s" % (sign["id"], reference))


def next_questions(tables, kind, rows, items, count):
    """The next questions to ask: from the lowest letter up, the first open sign of each that has a question.

    Letters at the same level are taken in the order of the table, need first.
    A letter at the top level is left alone. A second round takes the next open
    sign of each letter, until the count is reached.
    """
    order = sorted(range(len(rows)), key=lambda index: (rows[index]["level"], index))
    still = {row["id"]: [sign for sign in open_signs(tables, kind, items)
                         if sign["letter"] == row["id"] and sign["questions"]] for row in rows}
    asked, picked = set(), []
    progress = True
    while progress:
        progress = False
        for index in order:
            row = rows[index]
            if row["level"] >= 3 or len(picked) >= count:
                continue
            while still[row["id"]]:
                sign = still[row["id"]].pop(0)
                question = next((candidate for candidate in
                                 (question_of(tables, kind, sign, reference) for reference in sign["questions"])
                                 if candidate["id"] not in asked), None)
                if question is None:
                    continue
                asked.add(question["id"])
                picked.append({"letter": row["id"], "level": row["level"], "sign": sign, "question": question})
                progress = True
                break
    return picked
