"""BANT qualification: evidence for each letter, a score, what is missing, the next question, a recommendation.

The model reads what the founder brings and proposes evidence. The engine
files it against a closed list of signs, refuses a quote that is not in the
source it was said to come from, and works out the rest from tables: the level
of each letter, the total, the open signs, the next question and the
recommendation. A recommendation is never a ruling. It is printed with what it
rests on, what the engine cannot see and a question back to the founder, and
the founder's own decision is recorded beside it.
"""

import os
import sys

from . import __version__, quotes, score
from ._core import kit, ledger, rules, state as st
from ._core.text import finding

HERE = os.path.dirname(os.path.abspath(__file__))


# What is known about one lead.

def relation_of(ctx, lead):
    return st.get(ctx.data, "bant.relations.%s" % lead["id"]) or "customer"


def guard(ctx, lead):
    """BANT is for a customer. For an investor or a partner the engine stops and scores nothing."""
    row = ledger.item(ctx.tables["relations"], relation_of(ctx, lead))
    return ctx.check("relation", {"scored": row["scored"], "name": lead["name"], "relation_name": kit.both(row)})


def evidence_of(ctx, lead):
    return [item for item in st.get(ctx.data, "bant.evidence") or [] if item["lead"] == lead["id"]]


def confidence_of(ctx, lead):
    """The founder's own estimate, 1 to 5: the one given here, or else the one in the last call review."""
    own = st.get(ctx.data, "bant.confidence.%s" % lead["id"])
    if own:
        return own["value"]
    for entry in reversed(st.get(ctx.data, "calls.debriefs") or []):
        if entry.get("lead") == lead["id"] and entry.get("confidence") is not None:
            return entry["confidence"]
    return None


def picture(ctx, lead):
    """Everything the engine works out for one lead."""
    items = evidence_of(ctx, lead)
    rows = score.letter_rows(ctx.tables, items, ctx.today)
    view = score.facts(ctx.tables, rows, items, confidence_of(ctx, lead))
    names = {letter["id"]: kit.both(letter) for letter in ctx.tables["letters"]}
    view["stale_names"] = [names[letter] for letter in view["stale_ids"]]
    view["unverified_names"] = [names[letter] for letter in view["unverified_ids"]]
    rule, advice = score.advice_for(ctx.tables, view)
    return {"items": items, "rows": rows, "view": view, "rule": rule, "advice": advice}


def advice_block(ctx, seen):
    """The recommendation with the three things that always go with it."""
    frame = ctx.tables["advice_frame"]
    rests = [item for row in seen["rows"] for item in row["top"] + row["against"]]
    return {"id": seen["advice"]["id"], "rule": seen["rule"]["id"], "text": seen["advice"][ctx.lang],
            "only": frame["only_" + ctx.lang], "rests_on": sorted(set(rests), key=rests.index),
            "does_not_see": [row["text"] for row in ctx.rows("blind_spots")],
            "ask_yourself": frame["counter_" + ctx.lang]}


def summary(ctx, lead, seen):
    letters = []
    for row in seen["rows"]:
        letters.append({"id": row["id"], "letter": row["letter"], "name": ctx.name("letters", row["id"]),
                        "level": row["level"], "level_name": ctx.name("levels", str(row["level"])),
                        "contradicted": row["contradicted"], "stale": row["stale"], "unverified": row["unverified"],
                        "rests_on": row["top"], "against": row["against"]})
    view = seen["view"]
    return {"lead": lead["id"], "name": lead["name"], "customer_type": lead["customer_type"],
            "code": score.code_of(seen["rows"]), "total": view["total"], "out_of": score.out_of(ctx.tables),
            "letters": letters, "confidence": view.get("confidence"), "band": view["band"],
            "recommendation": advice_block(ctx, seen)}


def score_findings(ctx, lead, seen):
    return ctx.check("scope", ledger.lead_view(ctx.data, ctx.shared, lead, ctx.today)) + ctx.check("score", seen["view"])


def against_rows(ctx, seen):
    """What the customer answered against: the sign of the guide where there is one, and the question that checks it."""
    rows = []
    for item in seen["items"]:
        if item["direction"] != score.CONTRADICTS:
            continue
        sign = score.sign_of(ctx.tables, item["sign"])
        row = {"evidence": item["id"], "letter": item["letter"], "sign": sign["id"], "text": sign[ctx.lang],
               "quote": item.get("quote", ""), "date": item["date"]}
        if sign.get("signal"):
            signal = kit.localized(ledger.item(ctx.tables["signals"], sign["signal"]), ctx.lang)
            row.update(text=signal["text"], check=signal["ask"])
        rows.append(row)
    return rows


def gap_rows(ctx, lead, seen):
    """The signs the customer has not answered yet, letter by letter in the order of the table."""
    rows = []
    for sign in score.open_signs(ctx.tables, lead["customer_type"], seen["items"]):
        rows.append({"letter": sign["letter"], "sign": sign["id"], "text": sign[ctx.lang], "reaches": sign["level"],
                     "by_question": bool(sign["questions"])})
    order = [letter["id"] for letter in ctx.tables["letters"]]
    return sorted(rows, key=lambda row: order.index(row["letter"]))


def question_rows(ctx, lead, seen, count):
    picked = score.next_questions(ctx.tables, lead["customer_type"], seen["rows"], seen["items"], count)
    return [{"letter": entry["letter"], "letter_name": ctx.name("letters", entry["letter"]), "level_now": entry["level"],
             "sign": entry["sign"]["id"], "would_show": entry["sign"][ctx.lang], "reaches": entry["sign"]["level"],
             "question": entry["question"]["id"], "ask": entry["question"][ctx.lang]} for entry in picked]


# Commands.

def relation(ctx, args):
    """Say what a lead is: a customer, an investor, a partner. Only a customer is scored."""
    lead = ctx.lead(args.lead)
    if args.to:
        ledger.node_at(ctx.data, "bant.relations")[lead["id"]] = args.to
    return {"lead": lead["id"], "relation": relation_of(ctx, lead), "findings": guard(ctx, lead)}


def _shown(ctx, item):
    sign = score.sign_of(ctx.tables, item["sign"])
    return dict(item, sign_text=sign[ctx.lang], level=score.item_level(sign, item),
                stale=score.is_stale(item, ctx.today, ctx.tables["settings"]["stale_days"]))


def _read_source(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def evidence(ctx, args):
    """File one piece of evidence, remove one, or list what a lead has."""
    lead = ctx.lead(args.lead)
    stopped = guard(ctx, lead)
    if stopped:
        return {"findings": stopped}
    if args.remove:
        rows = ledger.rows_at(ctx.data, "bant.evidence")
        record = ledger.find(evidence_of(ctx, lead), args.remove)
        rows.remove(record)
        return {"removed": record["id"], "code": score.code_of(picture(ctx, lead)["rows"]), "findings": []}
    if not args.add:
        if args.pairs:
            raise st.StateError("give --add to file evidence, or --remove with its id")
        return {"evidence": [_shown(ctx, item) for item in evidence_of(ctx, lead)], "findings": []}
    record = ctx.form("evidence", args.pairs, text=sys.stdin.read() if args.stdin else None)
    sign = score.sign_of(ctx.tables, record["sign"])
    if lead["customer_type"] not in sign["types"]:
        raise st.StateError("the sign %s does not apply to a lead of the type %s" % (sign["id"], lead["customer_type"]))
    if record["date"] > ctx.today:
        raise st.StateError("date is after today: evidence is something that already happened")
    record.setdefault("direction", score.SUPPORTS)
    quote = (record.pop("quote", None) or "").strip()
    verified = False
    if record["basis"] == score.HYPOTHESIS:
        if record["direction"] == score.CONTRADICTS:
            raise st.StateError("a hypothesis cannot contradict a sign: only what the customer said or did can")
        if args.source:
            raise st.StateError("a hypothesis has no source to be checked against")
    else:
        least = ctx.tables["settings"]["quote_min_chars"]
        if len(quote) < least:
            raise st.StateError("evidence from the customer needs the customer's words, at least %d characters, "
                                "through --stdin" % least)
        if args.source:
            if not quotes.found_in(quote, _read_source(args.source)):
                raise st.StateError("the quote does not appear in %s: quote the customer's words as they are written there"
                                    % args.source)
            verified = True
    if quote:
        record["quote"] = quote
    filed = ledger.add(ledger.rows_at(ctx.data, "bant.evidence"), ctx.tables["forms"]["evidence"]["prefix"],
                       dict(record, lead=lead["id"], letter=sign["letter"], verified=verified), ctx.today)
    found = ctx.check("evidence", dict(filed, wants_value=score.wants_value(sign, filed), sign_name=kit.both(sign)))
    return {"added": filed, "level": score.item_level(sign, filed),
            "code": score.code_of(picture(ctx, lead)["rows"]), "findings": found}


def confidence(ctx, args):
    """The founder's own estimate, 1 to 5, set beside what the evidence shows."""
    lead = ctx.lead(args.lead)
    stopped = guard(ctx, lead)
    if stopped:
        return {"findings": stopped}
    ledger.node_at(ctx.data, "bant.confidence")[lead["id"]] = {"value": args.value, "date": ctx.today}
    seen = picture(ctx, lead)
    return {"lead": lead["id"], "confidence": args.value, "band": seen["view"]["band"],
            "code": score.code_of(seen["rows"]), "findings": ctx.check("score", seen["view"])}


def show_score(ctx, args):
    """The score of one lead: a level for each letter, the total and the recommendation."""
    lead = ctx.lead(args.lead)
    stopped = guard(ctx, lead)
    if stopped:
        return {"findings": stopped}
    seen = picture(ctx, lead)
    return dict(summary(ctx, lead, seen), findings=score_findings(ctx, lead, seen))


def gaps(ctx, args):
    """What is still missing for one lead, and what the customer answered against."""
    lead = ctx.lead(args.lead)
    stopped = guard(ctx, lead)
    if stopped:
        return {"findings": stopped}
    seen = picture(ctx, lead)
    return {"lead": lead["id"], "code": score.code_of(seen["rows"]), "missing": gap_rows(ctx, lead, seen),
            "against": against_rows(ctx, seen), "findings": []}


def ask(ctx, args):
    """The next question to ask the customer, picked from the guide's bank by what is still missing."""
    lead = ctx.lead(args.lead)
    stopped = guard(ctx, lead)
    if stopped:
        return {"findings": stopped}
    seen = picture(ctx, lead)
    picked = question_rows(ctx, lead, seen, args.count)
    found = [] if picked else [finding("nothing_to_ask", "note")]
    return {"lead": lead["id"], "code": score.code_of(seen["rows"]), "next": picked,
            "reminders": [row["text"] for row in ctx.rows("reminders")], "findings": found}


def check(ctx, args):
    """Check the wording of a question before it is asked, against what the guide says not to ask."""
    text = (sys.stdin.read() if args.stdin else args.text or "").strip()
    if not text:
        raise st.StateError("give the question through --stdin or --text")
    found = []
    for row in ctx.tables["do_not_ask"]:
        used = quotes.uses(text, row["he"] + row["en"])
        if used:
            better = score.question_of(ctx.tables, "sme", {"id": row["id"], "letter": "budget"}, row["instead"])
            found.append(finding("do_not_ask", "ask", used=", ".join(used), instead=kit.both(better)))
    return {"checked": text, "clear": not found, "findings": found}


def decide(ctx, args):
    """Record the founder's own decision beside the recommendation of that moment, whether or not they agree."""
    lead = ctx.lead(args.lead)
    stopped = guard(ctx, lead)
    if stopped:
        return {"findings": stopped}
    record = ctx.form("decide", args.pairs)
    seen = picture(ctx, lead)
    row = ledger.item(ctx.tables["decisions"], record["kind"])
    filed = ledger.add(ledger.rows_at(ctx.data, "bant.decisions"), ctx.tables["forms"]["decide"]["prefix"],
                       dict(record, lead=lead["id"], date=ctx.today, advice=seen["advice"]["id"],
                            code=score.code_of(seen["rows"]), total=seen["view"]["total"]), ctx.today)
    found = ctx.check("decide", {"fits": seen["advice"]["id"] in row["fits"], "decision_name": kit.both(row),
                                 "advice_name": kit.line(seen["advice"])})
    return {"decision": filed, "findings": found}


def last_decision(ctx, lead):
    mine = [entry for entry in st.get(ctx.data, "bant.decisions") or [] if entry["lead"] == lead["id"]]
    return mine[-1] if mine else None


def questions(ctx, args):
    """The BANT frame and the question bank for one type of customer."""
    kind = ctx.lead(args.lead)["customer_type"] if args.lead else args.type
    if kind not in ledger.ids(ctx.shared["customer_types"]):
        raise st.StateError("give --lead, or --type sme or enterprise")
    lang = ctx.lang
    frame = [{"id": row["id"], "letter": row["letter"], "name": row[lang], "ask": row["%s_%s" % (kind, lang)],
              "bank": [{"id": question["id"], "ask": question[lang]} for question in ctx.tables["questions"][row["id"]]]}
             for row in ctx.tables["frame"]]
    return {"type": kind, "frame": frame, "findings": []}


# Documents.

def _marks(ctx, row):
    marks = [ctx.t("doc.mark_" + name) for name in ("contradicted", "stale", "unverified") if row[name]]
    return ", ".join(marks)


def card(ctx, args):
    """The card of one lead: the score, what it rests on, what is missing, the next question, the recommendation."""
    lead = ctx.lead(args.lead)
    stopped = guard(ctx, lead)
    if stopped:
        return {"blocks": [("h1", ctx.t("doc.card_title", name=lead["name"])), ("p", ctx.t("doc.not_scored"))],
                "findings": stopped}
    seen = picture(ctx, lead)
    shown = summary(ctx, lead, seen)
    advice = shown["recommendation"]
    by_id = {item["id"]: item for item in seen["items"]}
    blocks = [("h1", ctx.t("doc.card_title", name=lead["name"])),
              ("p", ctx.t("doc.customer_type", type=ctx.name("customer_types", lead["customer_type"]))),
              ("p", ctx.t("doc.score_line", code=shown["code"], total=shown["total"], out_of=shown["out_of"])),
              ("table", [ctx.t("doc.col_letter"), ctx.t("doc.col_level"), ctx.t("doc.col_rests"), ctx.t("doc.col_marks")],
               [["%s, %s" % (row["letter"], row["name"]), "%d: %s" % (row["level"], row["level_name"]),
                 "; ".join(score.sign_of(ctx.tables, by_id[item]["sign"])[ctx.lang] for item in row["rests_on"])
                 or ctx.t("doc.nothing"), _marks(ctx, row)] for row in shown["letters"]])]
    missing = gap_rows(ctx, lead, seen)
    blocks.append(("h2", ctx.t("doc.missing")))
    if missing:
        blocks.append(("ul", [ctx.t("doc.missing_line", letter=ctx.name("letters", row["letter"]), text=row["text"],
                                    reaches=row["reaches"]) for row in missing]))
    else:
        blocks.append(("p", ctx.t("doc.nothing_missing")))
    against = against_rows(ctx, seen)
    if against:
        blocks.append(("h2", ctx.t("doc.against")))
        blocks.append(("ul", [ctx.t("doc.against_checked" if row.get("check") else "doc.against_line",
                                    text=row["text"], quote=row["quote"], check=row.get("check", ""))
                              for row in against]))
    blocks.append(("h2", ctx.t("doc.next")))
    picked = question_rows(ctx, lead, seen, 1)
    for row in picked:
        blocks += [("p", row["ask"]), ("p", ctx.t("doc.next_why", letter=row["letter_name"], shows=row["would_show"]))]
    if not picked:
        blocks.append(("p", ctx.t("finding.nothing_to_ask")))
    blocks += [("h2", ctx.t("doc.advice")), ("p", advice["text"]), ("p", advice["only"]),
               ("h3", ctx.t("doc.does_not_see")), ("ul", advice["does_not_see"]),
               ("p", ctx.t("doc.counter", question=advice["ask_yourself"]))]
    blocks.append(("h2", ctx.t("doc.yours")))
    if shown["confidence"] is None:
        blocks.append(("p", ctx.t("doc.no_estimate")))
    else:
        blocks.append(("p", ctx.t("doc.estimate", confidence=shown["confidence"], band=shown["band"])))
    decision = last_decision(ctx, lead)
    if decision:
        blocks.append(("p", ctx.t("doc.decision", decision=ctx.name("decisions", decision["kind"]),
                                  date=decision["date"])))
    blocks += [("h2", ctx.t("doc.checked")), ("ul", [ctx.t("doc.checked_yes"), ctx.t("doc.checked_no")])]
    return {"blocks": blocks, "findings": score_findings(ctx, lead, seen)}


def board(ctx, args):
    """Every lead that is a customer, side by side. A table to look at, not a ranking to obey."""
    rows = []
    for lead in ctx.data.get("leads", []):
        if not ledger.is_open(lead, ctx.shared) or guard(ctx, lead):
            continue
        seen = picture(ctx, lead)
        decision = last_decision(ctx, lead)
        rows.append({"total": seen["view"]["total"], "name": lead["name"],
                     "cells": [lead["name"], ctx.name("customer_types", lead["customer_type"]), score.code_of(seen["rows"]),
                               "%d / %d" % (seen["view"]["total"], score.out_of(ctx.tables)), seen["advice"][ctx.lang],
                               ctx.name("decisions", decision["kind"]) if decision else ctx.t("doc.nothing")]})
    rows.sort(key=lambda row: (-row["total"], row["name"]))
    blocks = [("h1", ctx.t("doc.board_title"))]
    if rows:
        blocks.append(("table", [ctx.t("doc.col_lead"), ctx.t("doc.col_type"), ctx.t("doc.col_code"),
                                 ctx.t("doc.col_total"), ctx.t("doc.col_advice"), ctx.t("doc.col_decision")],
                       [row["cells"] for row in rows]))
    else:
        blocks.append(("p", ctx.t("doc.no_leads")))
    blocks += [("p", ctx.tables["advice_frame"]["only_" + ctx.lang]), ("p", ctx.t("doc.board_note"))]
    return {"blocks": blocks, "findings": []}


# The self-check of the tables.

def _texts(node):
    if isinstance(node, str):
        return [node]
    if isinstance(node, dict):
        return [text for key, value in node.items() if key != "id" for text in _texts(value)]
    if isinstance(node, list):
        return [text for value in node for text in _texts(value)]
    return []


def check_tables(tables, shared, strings):
    """Problems in the rubric, as plain sentences. An empty list means sound."""
    problems = []
    letters = [row["id"] for row in tables["letters"]]
    kinds = ledger.ids(shared["customer_types"])
    signals = {row["id"]: row for row in tables["signals"]}
    for key in tables["shared_with_bizdev_cbo"]:
        if key not in tables:
            problems.append("the shared table %s is missing" % key)
    if sorted(row["id"] for row in tables["frame"]) != sorted(letters) or sorted(tables["questions"]) != sorted(letters):
        problems.append("the frame and the question bank must hold exactly the four letters")
    used = []
    for sign in tables["signs"]:
        label = "sign %s" % sign.get("id")
        if sign.get("letter") not in letters:
            problems.append("%s has an unknown letter" % label)
            continue
        if sign.get("level") not in (2, 3):
            problems.append("%s must reach level 2 or 3" % label)
        if not sign.get("types") or any(kind not in kinds for kind in sign["types"]):
            problems.append("%s has no customer type, or an unknown one" % label)
            continue
        for kind in sign["types"]:
            for reference in sign.get("questions", []):
                try:
                    score.question_of(tables, kind, sign, reference)
                except (st.StateError, KeyError):
                    problems.append("%s points at a question that does not exist: %s" % (label, reference))
        if sign.get("signal"):
            used.append(sign["signal"])
            if sign["signal"] not in signals or signals[sign["signal"]]["letter"] != sign["letter"]:
                problems.append("%s points at a sign of the guide that is not of its letter" % label)
    for name in signals:
        if used.count(name) != 1:
            problems.append("the guide's sign %s must be carried by exactly one sign" % name)
    for letter in letters:
        for kind in kinds:
            mine = score.signs_for(tables, kind, letter)
            if not any(sign.get("level") == 3 for sign in mine):
                problems.append("letter %s has no sign that reaches level 3 for %s" % (letter, kind))
            if not any(sign.get("questions") for sign in mine):
                problems.append("letter %s has no sign with a question for %s" % (letter, kind))
    advice = [row["id"] for row in tables["advice"]]
    rows = tables["advice_rows"]
    if not rows or rows[-1].get("when") != []:
        problems.append("the last row of the advice table must always hold")
    for row in rows:
        if row.get("gives") not in advice:
            problems.append("advice row %s gives a recommendation that does not exist" % row.get("id"))
        for condition in row.get("when", []):
            if condition.get("op") not in rules.OPERATORS or not condition.get("path"):
                problems.append("advice row %s has a broken condition" % row.get("id"))
    for name in advice:
        if name not in [row.get("gives") for row in rows]:
            problems.append("the recommendation %s is given by no row" % name)
    for row in tables["decisions"]:
        if not row.get("fits") or any(name not in advice for name in row["fits"]):
            problems.append("decision %s fits a recommendation that does not exist" % row["id"])
    banned = tables["verdict_words"]["he"] + tables["verdict_words"]["en"]
    soft = _texts(tables["advice"]) + _texts(tables["advice_frame"]) + _texts(tables["blind_spots"])
    soft += [text for key, entry in sorted(strings.items()) if key.startswith(("doc.", "finding.")) for text in _texts(entry)]
    for text in soft:
        for word in quotes.uses(text, banned):
            problems.append("a text the founder reads is worded as a ruling (%s): %s" % (word, text))
    for row in tables["do_not_ask"]:
        if row.get("instead") not in [question["id"] for question in tables["questions"]["budget"]]:
            problems.append("do_not_ask %s names a question that does not exist" % row.get("id"))
    for name, value in sorted(tables["settings"].items()):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            problems.append("setting %s must be a whole number, one or more" % name)
    return problems


LEAD = (("--lead",), {"required": True})
PAIRS = (("pairs",), {"nargs": "*", "metavar": "field=value"})
SKILL = kit.Skill(
    name="bant-qualification-coach", prog="bant", version=__version__, package_dir=HERE, section="bant",
    ledger_commands=("lead", "next", "stop"),
    lists={"signs": "signs", "levels": "levels", "signals": "signals", "postmortem": "postmortem",
           "reminders": "reminders", "blindspots": "blind_spots"},
    check=check_tables,
    commands=[
        kit.Command("relation", relation, write=True,
                    options=[LEAD, (("--is",), {"dest": "to", "choices": ["customer", "investor", "partner", "other"]})]),
        kit.Command("evidence", evidence, write=True,
                    options=[LEAD, (("--add",), {"action": "store_true", "help": "file a new piece of evidence"}),
                             (("--remove",), {"metavar": "ID", "help": "remove the piece of evidence with this id"}),
                             (("--source",), {"metavar": "FILE", "help": "the transcript or summary the quote is from"}),
                             (("--stdin",), {"action": "store_true", "help": "read the quote from standard input"}),
                             PAIRS]),
        kit.Command("confidence", confidence, write=True,
                    options=[LEAD, (("--value",), {"type": int, "choices": [1, 2, 3, 4, 5], "required": True})]),
        kit.Command("score", show_score, options=[LEAD]),
        kit.Command("gaps", gaps, options=[LEAD]),
        kit.Command("ask", ask, options=[LEAD, (("--count",), {"type": int, "choices": [1, 2, 3], "default": 1})]),
        kit.Command("check", check, options=[(("--text",), {}), (("--stdin",), {"action": "store_true"})]),
        kit.Command("decide", decide, write=True, options=[LEAD, PAIRS]),
        kit.Command("questions", questions, options=[(("--lead",), {}), (("--type",), {})]),
        kit.Command("card", card, options=[LEAD], document=True),
        kit.Command("board", board, document=True),
    ])


def main(argv=None):
    return kit.main(SKILL, argv)
