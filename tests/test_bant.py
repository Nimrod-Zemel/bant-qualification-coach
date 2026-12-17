"""bant-qualification-coach: evidence, the score, what is missing, the next question, the recommendation."""

import copy
import os
import unittest

from helpers import SHARED, STRINGS, TABLES, SkillWorkspace, codes, engine, quotes, score, state

LONG = "We lose about twelve hours a week keying claims in by hand."


def item(number, sign, basis="customer", direction="supports", date="2026-12-10", **more):
    row = {"id": "E%d" % number, "sign": sign, "letter": score.sign_of(TABLES, sign)["letter"], "basis": basis,
           "direction": direction, "date": date, "lead": "L1"}
    row.update(more)
    return row


def levels(*items, today="2026-12-17"):
    return score.letter_rows(TABLES, list(items), today)


def view(need=0, authority=0, budget=0, timeline=0, contradicted=0, need_contradicted=False):
    return {"need": need, "authority": authority, "budget": budget, "timeline": timeline,
            "total": need + authority + budget + timeline, "contradicted": contradicted,
            "need_contradicted": need_contradicted}


class QuotesTest(unittest.TestCase):
    def test_a_quote_is_found_through_marks_case_and_spacing(self):
        source = "Dana:  \u201cWe LOSE about twelve\u2011hours\u200f a week\u201d \u2013 she said.\nIt\u2019s the CFO."
        self.assertEqual(quotes.normalize(source), 'dana: "we lose about twelve-hours a week" - she said. it\'s the cfo.')
        self.assertTrue(quotes.found_in('"we lose about TWELVE-hours   a week"', source))
        self.assertTrue(quotes.found_in("it's the cfo", source))
        self.assertFalse(quotes.found_in("we lose about twenty hours", source))

    def test_an_empty_quote_is_never_found(self):
        self.assertFalse(quotes.found_in("", "anything"))
        self.assertFalse(quotes.found_in("  \n ", "anything"))
        self.assertFalse(quotes.found_in("\u200f", "anything"))

    def test_hebrew_marks_are_made_plain_too(self):
        self.assertEqual(quotes.normalize("\u05de\u05e0\u05db\u05f4\u05dc \u05d1\u05e2\u05f3\u05de \u05d0\u05d1\u05be\u05d1\u05d9\u05ea"),
                         '\u05de\u05e0\u05db"\u05dc \u05d1\u05e2\'\u05de \u05d0\u05d1-\u05d1\u05d9\u05ea')

    def test_a_word_is_used_only_as_a_word_of_its_own(self):
        self.assertEqual(quotes.uses("You must call. He was disqualified. No  Doubt about it.", ["must", "disqualif", "no doubt", "never"]),
                         ["must", "disqualif", "no doubt"])
        self.assertEqual(quotes.uses("It is almost done, and the customs office agreed.", ["must", "most", "cust"]), ["cust"])
        self.assertEqual(quotes.uses("what's   your budget?", ["what's your budget", "what is your budget"]), ["what's your budget"])

    def test_a_hebrew_word_is_found_with_one_prefix_letter_and_not_inside_another_word(self):
        must, promise = "\u05d7\u05d9\u05d9\u05d1", "\u05d4\u05ea\u05d7\u05d9\u05d9\u05d1\u05d5\u05ea"
        self.assertEqual(quotes.uses("\u05d0\u05ea\u05d4 " + must, [must]), [must])
        self.assertEqual(quotes.uses("\u05d0\u05d5\u05de\u05e8\u05d9\u05dd \u05e9" + must, [must]), [must])
        self.assertEqual(quotes.uses(promise, [must]), [])
        self.assertEqual(quotes.uses("\u05e9\u05e9" + must, [must]), [])
        self.assertEqual(quotes.uses("x" + must, [must]), [])

    def test_every_mark_in_the_lists_is_made_plain(self):
        for code in (0x201C, 0x201D, 0x201E, 0x05F4, 0x00AB, 0x00BB):
            self.assertEqual(quotes.normalize("a%sb" % chr(code)), 'a"b', hex(code))
        for code in (0x2018, 0x2019, 0x05F3, 0x0060):
            self.assertEqual(quotes.normalize("a%sb" % chr(code)), "a'b", hex(code))
        for code in (0x2010, 0x2011, 0x2012, 0x2013, 0x2014, 0x2015, 0x05BE):
            self.assertEqual(quotes.normalize("a%sb" % chr(code)), "a-b", hex(code))
        hidden = list(range(0x200B, 0x2010)) + list(range(0x202A, 0x202F)) + list(range(0x2066, 0x206A)) + [0xFEFF, 0x00AD]
        self.assertEqual(len(hidden), 16)
        for code in hidden:
            self.assertEqual(quotes.normalize("a%sb" % chr(code)), "ab", hex(code))
        for code in (0x200A, 0x202F):
            self.assertEqual(quotes.normalize("a%sb" % chr(code)), "a b", hex(code))
        for code in (0x206A, 0xFF00, 0x00AE, 0x00AC, 0x2016, 0x201A):
            self.assertEqual(quotes.normalize("a%sb" % chr(code)), "a%sb" % chr(code), hex(code))

    def test_each_of_the_seven_prefix_letters_is_known(self):
        word = "\u05ea\u05de\u05d9\u05d3"
        for code in (0x05D5, 0x05E9, 0x05D4, 0x05DC, 0x05D1, 0x05DB, 0x05DE):
            self.assertEqual(quotes.uses(chr(code) + word, [word]), [word], hex(code))
        for code in (0x05D0, 0x05D2, 0x05D3, 0x05D6, 0x05DA, 0x05DD, 0x05DF, 0x05E0, 0x05EA):
            self.assertEqual(quotes.uses(chr(code) + word, [word]), [], hex(code))

    def test_words_leave_digits_and_marks_out(self):
        self.assertEqual(quotes.words("N3 is_the 12 Hours, ok?"), ["n", "is", "the", "hours", "ok"])


class LevelTest(unittest.TestCase):
    def test_the_level_of_one_piece_of_evidence(self):
        said, gave = score.sign_of(TABLES, "need_today"), score.sign_of(TABLES, "need_number")
        self.assertEqual(score.item_level(said, item(1, "need_today")), 2)
        self.assertEqual(score.item_level(said, item(1, "need_today", basis="hypothesis")), 1)
        self.assertEqual(score.item_level(gave, item(1, "need_number", value="12 hours")), 3)
        self.assertEqual(score.item_level(gave, item(1, "need_number")), 2)
        self.assertEqual(score.item_level(gave, item(1, "need_number", value="")), 2)
        self.assertEqual(score.item_level(gave, item(1, "need_number", basis="hypothesis", value="12 hours")), 1)
        self.assertEqual(score.item_level(gave, item(1, "need_number", direction="contradicts", value="12")), 0)

    def test_the_thing_given_is_asked_for_only_where_it_would_lift_the_level(self):
        said, gave = score.sign_of(TABLES, "need_today"), score.sign_of(TABLES, "need_number")
        self.assertTrue(score.wants_value(gave, item(1, "need_number")))
        self.assertFalse(score.wants_value(gave, item(1, "need_number", value="12 hours")))
        self.assertFalse(score.wants_value(gave, item(1, "need_number", basis="hypothesis")))
        self.assertFalse(score.wants_value(gave, item(1, "need_number", direction="contradicts")))
        self.assertFalse(score.wants_value(said, item(1, "need_today")))
        plain = dict(gave, needs_value=False)
        self.assertFalse(score.wants_value(plain, item(1, "need_number")))
        self.assertEqual(score.item_level(plain, item(1, "need_number")), 3)

    def test_an_unknown_sign_is_refused(self):
        with self.assertRaises(state.StateError):
            score.sign_of(TABLES, "nothing")

    def test_a_letter_stands_at_its_highest_supporting_evidence(self):
        rows = levels(item(1, "need_today"), item(2, "need_number", value="12 hours"), item(3, "need_felt"),
                      item(4, "budget_spend", basis="hypothesis"))
        self.assertEqual([row["id"] for row in rows], ["need", "authority", "budget", "timeline"])
        self.assertEqual([row["letter"] for row in rows], ["N", "A", "B", "T"])
        self.assertEqual([row["level"] for row in rows], [3, 0, 1, 0])
        self.assertEqual(rows[0]["top"], ["E2"])
        self.assertEqual(rows[1]["top"], [])
        self.assertEqual(rows[2]["top"], ["E4"])
        self.assertEqual(score.code_of(rows), "N3 A0 B1 T0")
        self.assertEqual(score.total_of(rows), 4)

    def test_evidence_against_marks_the_letter_and_gives_no_level(self):
        rows = levels(item(1, "budget_approved", direction="contradicts"), item(2, "need_today"),
                      item(3, "need_consequence", direction="contradicts"))
        self.assertEqual([row["level"] for row in rows], [2, 0, 0, 0])
        self.assertEqual([row["contradicted"] for row in rows], [True, False, True, False])
        self.assertEqual(rows[2]["against"], ["E1"])
        self.assertEqual(rows[2]["top"], [])
        self.assertEqual(rows[0]["against"], ["E3"])
        self.assertEqual(score.code_of(rows), "N2- A0 B0- T0")

    def test_a_letter_is_old_only_when_all_its_strongest_evidence_is(self):
        fresh, old = "2026-10-18", "2026-10-17"
        self.assertFalse(score.is_stale(item(1, "need_today", date=fresh), "2026-12-17", 60))
        self.assertTrue(score.is_stale(item(1, "need_today", date=old), "2026-12-17", 60))
        rows = levels(item(1, "need_today", date=old), item(2, "need_felt", date=fresh), item(3, "budget_spend", date=old),
                      item(4, "timeline_goals", basis="hypothesis", date=old), item(5, "timeline_event", date=fresh))
        self.assertEqual([row["stale"] for row in rows], [False, False, True, False])
        self.assertEqual(rows[3]["top"], ["E5"])
        only_old = levels(item(1, "need_today", date=old), item(2, "need_felt", basis="hypothesis", date=fresh))
        self.assertTrue(only_old[0]["stale"])

    def test_a_letter_rests_on_memory_when_none_of_its_strongest_evidence_has_a_checked_source(self):
        rows = levels(item(1, "need_today"), item(2, "authority_others", verified=True), item(3, "authority_champion"),
                      item(4, "budget_spend", basis="hypothesis"), item(5, "timeline_goals", verified=False))
        self.assertEqual([row["unverified"] for row in rows], [True, False, False, True])

    def test_the_total_is_set_on_the_founders_scale(self):
        self.assertEqual(score.out_of(TABLES), 12)
        self.assertEqual([score.band_of(TABLES, total) for total in range(13)], [1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5])
        self.assertEqual(score.band_of(dict(TABLES, settings=dict(TABLES["settings"], band_step=1)), 12), 5)

    def test_the_facts_the_rules_ask_about(self):
        items = [item(1, "need_number", value="12", date="2026-01-01"), item(2, "need_consequence", direction="contradicts"),
                 item(3, "budget_approved", direction="contradicts"), item(4, "timeline_goals", verified=True)]
        seen = score.facts(TABLES, levels(*items), items, 5)
        self.assertEqual((seen["need"], seen["authority"], seen["budget"], seen["timeline"]), (3, 0, 0, 2))
        self.assertEqual((seen["total"], seen["items"], seen["band"]), (5, 4, 2))
        self.assertEqual((seen["contradicted"], seen["need_contradicted"]), (2, True))
        self.assertEqual((seen["stale_ids"], seen["unverified_ids"]), (["need"], ["need"]))
        self.assertEqual((seen["confidence"], seen["gap"], seen["gap_down"]), (5, 3, -3))
        self.assertEqual((seen["gap_alert"], seen["stale_days"]), (2, 60))
        bare = score.facts(TABLES, levels(item(1, "budget_approved", direction="contradicts")), [], None)
        self.assertEqual((bare["contradicted"], bare["need_contradicted"]), (1, False))
        for key in ("confidence", "gap", "gap_down"):
            self.assertNotIn(key, bare)


class AdviceTest(unittest.TestCase):
    def given(self, **facts):
        rule, advice = score.advice_for(TABLES, view(**facts))
        return rule["id"], advice["id"]

    def test_enough_evidence_and_nothing_against_points_at_a_proof_of_value(self):
        self.assertEqual(self.given(need=2, authority=2, budget=2, timeline=2), ("enough", "advance"))
        self.assertEqual(self.given(need=3, authority=3, budget=2, timeline=0), ("enough", "advance"))
        self.assertEqual(self.given(need=3, authority=3, budget=3, timeline=3), ("enough", "advance"))

    def test_below_the_total_the_direction_is_more_discovery(self):
        self.assertEqual(self.given(need=3, authority=2, budget=2, timeline=0), ("otherwise", "deepen"))
        self.assertEqual(self.given(), ("otherwise", "deepen"))

    def test_need_is_a_gate_whatever_the_total(self):
        self.assertEqual(self.given(need=1, authority=3, budget=3, timeline=3), ("otherwise", "deepen"))
        self.assertEqual(self.given(need=0, authority=3, budget=3, timeline=3), ("otherwise", "deepen"))

    def test_one_answer_against_holds_the_lead_in_discovery(self):
        self.assertEqual(self.given(need=3, authority=3, budget=2, timeline=2, contradicted=1), ("otherwise", "deepen"))
        self.assertEqual(self.given(need=2, authority=3, budget=3, timeline=3, contradicted=1, need_contradicted=True),
                         ("otherwise", "deepen"))

    def test_a_need_answered_against_with_no_need_heard_raises_the_question_of_release(self):
        self.assertEqual(self.given(need=1, contradicted=1, need_contradicted=True), ("need_against", "consider_release"))
        self.assertEqual(self.given(need=0, authority=3, contradicted=1, need_contradicted=True),
                         ("need_against", "consider_release"))
        self.assertEqual(self.given(need=1, contradicted=1), ("otherwise", "deepen"))

    def test_two_letters_answered_against_raise_it_too(self):
        self.assertEqual(self.given(need=3, authority=3, budget=3, timeline=3, contradicted=2), ("two_against", "consider_release"))
        self.assertEqual(self.given(need=3, contradicted=3, need_contradicted=True), ("two_against", "consider_release"))

    def test_a_table_with_no_row_that_always_holds_is_an_error(self):
        broken = dict(TABLES, advice_rows=TABLES["advice_rows"][:-1])
        with self.assertRaises(state.StateError):
            score.advice_for(broken, view())
        unknown = dict(TABLES, advice_rows=[{"id": "x", "gives": "nothing", "when": []}])
        with self.assertRaises(state.StateError):
            score.advice_for(unknown, view())


class QuestionTest(unittest.TestCase):
    def ids(self, kind, items, count):
        picked = score.next_questions(TABLES, kind, levels(*items), list(items), count)
        return [(entry["letter"], entry["sign"]["id"], entry["question"]["id"]) for entry in picked]

    def test_signs_follow_the_type_of_customer(self):
        small = [sign["id"] for sign in score.signs_for(TABLES, "sme")]
        large = [sign["id"] for sign in score.signs_for(TABLES, "enterprise")]
        self.assertEqual(len(large), 19)
        self.assertEqual(sorted(set(large) - set(small)),
                         ["authority_process", "budget_approved", "need_users", "timeline_process"])
        self.assertEqual([sign["id"] for sign in score.signs_for(TABLES, "sme", "budget")],
                         ["budget_mechanism", "budget_spend", "budget_resources"])

    def test_a_sign_is_closed_by_the_customer_and_not_by_a_hypothesis(self):
        items = [item(1, "need_today"), item(2, "need_number", direction="contradicts"),
                 item(3, "need_felt", basis="hypothesis")]
        still = [sign["id"] for sign in score.open_signs(TABLES, "sme", items) if sign["letter"] == "need"]
        self.assertEqual(still, ["need_felt", "need_consequence"])

    def test_a_question_comes_from_the_frame_of_the_type_or_from_the_bank(self):
        sign = score.sign_of(TABLES, "budget_resources")
        frame = {row["id"]: row for row in TABLES["frame"]}
        self.assertEqual(score.question_of(TABLES, "enterprise", sign, "frame"),
                         {"id": "frame:budget:enterprise", "he": frame["budget"]["enterprise_he"], "en": frame["budget"]["enterprise_en"]})
        self.assertEqual(score.question_of(TABLES, "enterprise", sign, "frame:sme")["en"], frame["budget"]["sme_en"])
        self.assertEqual(score.question_of(TABLES, "enterprise", sign, "frame:sme")["id"], "frame:budget:sme")
        bank = score.question_of(TABLES, "sme", sign, "B2")
        self.assertEqual(bank, {"id": "B2", "he": TABLES["questions"]["budget"][1]["he"], "en": TABLES["questions"]["budget"][1]["en"]})
        for missing in ("N1", "B9", "other"):
            with self.assertRaises(state.StateError):
                score.question_of(TABLES, "sme", sign, missing)

    def test_with_nothing_known_the_first_question_is_about_need(self):
        self.assertEqual(self.ids("sme", [], 1), [("need", "need_felt", "frame:need:sme")])
        self.assertEqual(self.ids("enterprise", [], 1), [("need", "need_felt", "frame:need:enterprise")])

    def test_the_lowest_letter_is_asked_first_and_ties_follow_the_table(self):
        items = [item(1, "need_today"), item(2, "authority_others", basis="hypothesis")]
        self.assertEqual(self.ids("sme", items, 3), [("budget", "budget_mechanism", "B1"),
                                                     ("timeline", "timeline_trigger", "frame:timeline:sme"),
                                                     ("authority", "authority_decider", "frame:authority:sme")])
        self.assertEqual(self.ids("sme", items, 1), [("budget", "budget_mechanism", "B1")])

    def test_a_letter_at_the_top_is_left_alone_and_an_answered_sign_is_not_asked_again(self):
        items = [item(1, "need_number", value="12"), item(2, "budget_mechanism", direction="contradicts"),
                 item(3, "authority_decider", value="CFO"), item(4, "timeline_event", value="2027-01-01")]
        self.assertEqual(self.ids("sme", items, 3), [("budget", "budget_spend", "B3"), ("budget", "budget_resources", "B2")])

    def test_a_second_round_takes_the_next_open_sign_and_no_question_twice(self):
        got = self.ids("enterprise", [], 3)
        self.assertEqual([entry[0] for entry in got], ["need", "authority", "budget"])
        full = score.next_questions(TABLES, "enterprise", levels(), [], 99)
        asked = [entry["question"]["id"] for entry in full]
        self.assertEqual(len(asked), len(set(asked)))
        self.assertEqual([entry["letter"] for entry in full[:5]], ["need", "authority", "budget", "timeline", "need"])
        self.assertEqual(asked.count("frame:authority:enterprise"), 1)
        self.assertNotIn("authority_met", [entry["sign"]["id"] for entry in full])
        self.assertIn("B2", asked)
        self.assertIn("frame:budget:enterprise", asked)

    def test_a_sign_whose_first_question_was_asked_gives_its_next_one(self):
        both = score.next_questions(TABLES, "enterprise", levels(), [], 99)
        by_sign = {entry["sign"]["id"]: entry["question"]["id"] for entry in both}
        self.assertEqual(by_sign["need_felt"], "frame:need:enterprise")
        self.assertNotIn("need_users", by_sign)
        self.assertEqual(by_sign["budget_resources"], "B2")


class Workspace(SkillWorkspace):
    def source(self, text=LONG + " It is the CFO, Mark Levi, who signs.", name="call.txt"):
        path = os.path.join(self.folder, name)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        return path

    def file(self, lead, sign, quote=LONG, expect=None, source=None, **fields):
        fields.setdefault("basis", "customer")
        fields.setdefault("date", "2026-12-10")
        argv = ["evidence", "--lead", lead, "--write", "--add", "sign=" + sign] + ["%s=%s" % pair for pair in fields.items()]
        if source:
            argv += ["--source", source]
        code, payload = self.run_json(*argv, "--stdin", stdin=quote)
        if expect is not None:
            self.assertEqual(code, expect, payload)
        return payload

    def evidence(self):
        return self.saved().get("bant", {}).get("evidence", [])


class EvidenceTest(Workspace):
    def test_a_quote_with_a_source_is_checked_and_filed(self):
        lead = self.add_lead()
        payload = self.file(lead, "need_number", source=self.source(), value="12 hours a week", gave="time", **{"from": "C1"})
        self.assertEqual((payload["status"], payload["level"], payload["code"]), ("ok", 3, "N3 A0 B0 T0"))
        self.assertEqual(payload["written"], self.state)
        self.assertEqual(self.evidence(), [{"id": "E1", "sign": "need_number", "basis": "customer", "date": "2026-12-10",
                                            "value": "12 hours a week", "gave": ["time"], "from": "C1", "direction": "supports",
                                            "quote": LONG, "lead": lead, "letter": "need", "verified": True,
                                            "created": self.TODAY}])

    def test_a_quote_that_is_not_in_the_source_is_refused_and_nothing_is_filed(self):
        lead = self.add_lead()
        error = self.refused("evidence", "--lead", lead, "--write", "--add", "sign=need_number", "basis=customer",
                             "date=2026-12-10", "--source", self.source(), "--stdin", stdin="We lose twenty hours a week.")
        self.assertIn("does not appear in", error)
        self.assertEqual(self.evidence(), [])
        missing = self.refused("evidence", "--lead", lead, "--write", "--add", "sign=need_number", "basis=customer",
                               "date=2026-12-10", "--source", os.path.join(self.folder, "none.txt"), "--stdin", stdin=LONG)
        self.assertIn("none.txt", missing)

    def test_without_a_source_the_line_is_marked_as_memory(self):
        lead = self.add_lead()
        payload = self.file(lead, "need_today", expect=0)
        self.assertEqual(codes(payload["findings"]), ["from_memory"])
        self.assertFalse(self.evidence()[0]["verified"])
        self.assertEqual(payload["level"], 2)
        checked = self.file(lead, "need_felt", source=self.source(), expect=0)
        self.assertEqual(codes(checked["findings"]), [])

    def test_level_three_asks_for_the_thing_given(self):
        lead = self.add_lead()
        payload = self.file(lead, "authority_decider", source=self.source(), quote="It is the CFO, Mark Levi, who signs.", expect=1)
        self.assertEqual(codes(payload["findings"]), ["value_missing"])
        self.assertIn(TABLES["signs"][5]["he"], payload["findings"][0]["text"])
        self.assertEqual((payload["level"], payload["code"]), (2, "N0 A2 B0 T0"))

    def test_an_answer_against_is_filed_as_an_answer(self):
        lead = self.add_lead()
        payload = self.file(lead, "budget_approved", direction="contradicts", quote="There is no budget line this year.", expect=0)
        self.assertEqual(codes(payload["findings"]), ["from_memory", "answered_no"])
        self.assertEqual((payload["level"], payload["code"]), (0, "N0 A0 B0- T0"))
        self.assertEqual(self.evidence()[0]["direction"], "contradicts")

    def test_a_hypothesis_is_level_one_and_needs_no_quote(self):
        lead = self.add_lead()
        payload = self.file(lead, "timeline_trigger", basis="hypothesis", quote="", expect=0)
        self.assertEqual((payload["level"], payload["code"], payload["findings"]), (1, "N0 A0 B0 T1", []))
        self.assertNotIn("quote", self.evidence()[0])
        kept = self.file(lead, "timeline_goals", basis="hypothesis", quote="  New regulation in Q2  ", expect=0)
        self.assertEqual(kept["added"]["quote"], "New regulation in Q2")

    def test_what_the_engine_refuses(self):
        lead, small = self.add_lead(), self.add_lead("Corner Shop", kind="sme")
        source = self.source()
        cases = [
            (lead, [], ["sign=need_today", "basis=customer"], "short", "at least 12 characters"),
            (lead, [], ["sign=need_today", "basis=customer"], "", "at least 12 characters"),
            (lead, [], ["sign=need_today", "basis=hypothesis", "direction=contradicts"], LONG, "cannot contradict"),
            (lead, ["--source", source], ["sign=need_today", "basis=hypothesis"], LONG, "no source"),
            (small, [], ["sign=budget_approved", "basis=customer"], LONG, "does not apply"),
            (lead, [], ["sign=nothing", "basis=customer"], LONG, "sign must be one of"),
            (lead, [], ["sign=need_today", "basis=guess"], LONG, "basis must be one of"),
            (lead, [], ["sign=need_today"], LONG, "basis is required"),
            ("L9", [], ["sign=need_today", "basis=customer"], LONG, "L9"),
        ]
        for who, options, pairs, quote, expected in cases:
            error = self.refused("evidence", "--lead", who, "--write", "--stdin", *options, "--add", "date=2026-12-10", *pairs,
                                 stdin=quote)
            self.assertIn(expected, error, pairs)
        future = self.refused("evidence", "--lead", lead, "--write", "--add", "sign=need_today", "basis=customer",
                              "date=2026-12-18", "--stdin", stdin=LONG)
        self.assertIn("after today", future)
        self.assertIn("--add", self.refused("evidence", "--lead", lead, "sign=need_today"))
        self.assertEqual(self.evidence(), [])
        today = self.file(lead, "need_today", date=self.TODAY, expect=0)
        self.assertEqual(today["added"]["date"], self.TODAY)
        exact = self.file(lead, "need_felt", quote="twelve chars", expect=0)
        self.assertEqual(exact["added"]["quote"], "twelve chars")

    def test_listing_and_removing(self):
        lead, other = self.add_lead(), self.add_lead("Other", kind="sme")
        self.file(lead, "need_number", value="12", date="2026-10-01")
        self.file(lead, "need_today")
        self.file(other, "need_today")
        listed = self.ok("evidence", "--lead", lead)["evidence"]
        self.assertEqual([(row["id"], row["level"], row["stale"]) for row in listed], [("E1", 3, True), ("E2", 2, False)])
        self.assertEqual(listed[0]["sign_text"], TABLES["signs"][3]["he"])
        self.assertIn("no record", self.refused("evidence", "--lead", lead, "--write", "--remove", "E3"))
        removed = self.ok("evidence", "--lead", lead, "--write", "--remove", "E1")
        self.assertEqual((removed["removed"], removed["code"]), ("E1", "N2 A0 B0 T0"))
        self.assertEqual([row["id"] for row in self.evidence()], ["E2", "E3"])


class RelationTest(Workspace):
    def test_only_a_customer_is_scored(self):
        lead = self.add_lead("Seed Fund", kind="sme")
        self.assertEqual(self.ok("relation", "--lead", lead)["relation"], "customer")
        self.file(lead, "need_today", expect=0)
        code, payload = self.run_json("relation", "--lead", lead, "--is", "investor", "--write")
        self.assertEqual((code, payload["relation"], codes(payload["findings"], "stop")), (2, "investor", ["not_a_customer"]))
        self.assertIn("Seed Fund", payload["findings"][0]["text"])
        self.assertIn(TABLES["relations"][1]["he"], payload["findings"][0]["text"])
        self.assertEqual(self.saved()["bant"]["relations"], {lead: "investor"})
        for argv in (["score", "--lead", lead], ["gaps", "--lead", lead], ["ask", "--lead", lead],
                     ["confidence", "--lead", lead, "--value", "3", "--write"],
                     ["decide", "--lead", lead, "--write", "kind=pov"], ["evidence", "--lead", lead]):
            code, payload = self.run_json(*argv)
            self.assertEqual((code, codes(payload["findings"])), (2, ["not_a_customer"]), argv)
            for key in ("code", "total", "next", "recommendation", "decision", "evidence"):
                self.assertNotIn(key, payload, argv)
        self.assertEqual(self.file(lead, "need_felt", expect=2)["status"], "stop")
        self.assertEqual(len(self.evidence()), 1)
        saved = self.saved()["bant"]
        self.assertNotIn("confidence", saved)
        self.assertNotIn("decisions", saved)
        code, out, _ = self.run_text("card", "--lead", lead, "--lang", "en")
        self.assertEqual(code, 2)
        self.assertEqual(out, "# BANT card: Seed Fund\n\nThis lead is not a customer, so no score is worked out for it.\n")
        for kind in ("partner", "other"):
            self.assertEqual(self.run_json("relation", "--lead", lead, "--is", kind, "--write")[0], 2)
        self.ok("relation", "--lead", lead, "--is", "customer", "--write")
        self.assertEqual(self.run_json("score", "--lead", lead)[1]["code"], "N2 A0 B0 T0")


class ScoreTest(Workspace):
    def test_the_score_of_a_lead(self):
        lead = self.add_lead()
        source = self.source()
        self.file(lead, "need_number", source=source, value="12 hours")
        self.file(lead, "authority_decider", source=source, quote="It is the CFO, Mark Levi, who signs.")
        self.file(lead, "budget_approved", direction="contradicts", quote="There is no budget line this year.")
        self.file(lead, "timeline_trigger", basis="hypothesis", quote="")
        payload = self.ask("score", "--lead", lead, "--lang", "en")
        self.assertEqual((payload["lead"], payload["name"], payload["customer_type"]), (lead, "Acme", "enterprise"))
        self.assertEqual((payload["code"], payload["total"], payload["out_of"]), ("N3 A2 B0- T1", 6, 12))
        self.assertEqual((payload["confidence"], payload["band"]), (None, 3))
        need, authority, budget, timeline = payload["letters"]
        self.assertEqual(need, {"id": "need", "letter": "N", "name": "Need", "level": 3, "level_name": TABLES["levels"][3]["en"],
                                "contradicted": False, "stale": False, "unverified": False, "rests_on": ["E1"], "against": []})
        self.assertEqual((authority["level"], authority["level_name"]), (2, "The customer said"))
        self.assertEqual((budget["level"], budget["contradicted"], budget["against"]), (0, True, ["E3"]))
        self.assertEqual((timeline["level"], timeline["unverified"]), (1, False))
        advice = payload["recommendation"]
        self.assertEqual((advice["id"], advice["rule"]), ("deepen", "otherwise"))
        self.assertEqual(advice["text"], TABLES["advice"][0]["en"])
        self.assertEqual(advice["only"], TABLES["advice_frame"]["only_en"])
        self.assertEqual(advice["ask_yourself"], TABLES["advice_frame"]["counter_en"])
        self.assertEqual(advice["does_not_see"], [row["en"] for row in TABLES["blind_spots"]])
        self.assertEqual(advice["rests_on"], ["E1", "E2", "E3", "E4"])
        self.assertEqual(codes(payload["findings"]), ["no_confidence"])
        self.assertIsNone(payload.get("written"))

    def test_an_empty_lead_asks_what_the_customer_said(self):
        lead = self.add_lead()
        payload = self.ask("score", "--lead", lead)
        self.assertEqual((payload["code"], payload["total"], codes(payload["findings"])), ("N0 A0 B0 T0", 0, ["nothing_recorded"]))
        self.assertEqual(payload["recommendation"]["rests_on"], [])
        self.assertEqual(payload["recommendation"]["text"], TABLES["advice"][0]["he"])

    def test_the_need_gate_is_said_out_loud(self):
        lead = self.add_lead()
        self.file(lead, "need_felt", basis="hypothesis", quote="")
        self.file(lead, "authority_decider", value="CFO")
        self.file(lead, "budget_resources", value="Dana, two hours a week")
        self.file(lead, "timeline_event", value="2027-02-01")
        self.ok("confidence", "--lead", lead, "--value", "4", "--write")
        payload = self.ok("score", "--lead", lead)
        self.assertEqual((payload["code"], payload["total"], payload["recommendation"]["id"]), ("N1 A3 B3 T3", 10, "deepen"))
        self.assertEqual(codes(payload["findings"]), ["need_gate", "from_memory_only"])
        self.assertIn("(10)", payload["findings"][0]["text"])
        self.file(lead, "need_today", source=self.source())
        lifted = self.ok("score", "--lead", lead)
        self.assertEqual((lifted["code"], lifted["recommendation"]["id"], lifted["recommendation"]["rule"]),
                         ("N2 A3 B3 T3", "advance", "enough"))
        self.assertEqual(codes(lifted["findings"]), ["from_memory_only"])
        names = [row["he"] for row in TABLES["letters"]]
        self.assertIn(", ".join(names[1:]), lifted["findings"][0]["text"])
        self.assertNotIn(names[0], lifted["findings"][0]["text"])

    def test_old_evidence_is_marked_and_the_score_stays(self):
        lead = self.add_lead()
        self.file(lead, "need_number", value="12", date="2026-10-01", source=self.source())
        self.ok("confidence", "--lead", lead, "--value", "2", "--write")
        payload = self.ok("score", "--lead", lead, "--lang", "en")
        self.assertEqual((payload["code"], payload["letters"][0]["stale"]), ("N3 A0 B0 T0", True))
        self.assertEqual(codes(payload["findings"]), ["evidence_stale"])
        self.assertEqual(payload["findings"][0]["text"], STRINGS["finding.evidence_stale"]["en"].format(days=60, letters="Need"))

    def test_a_lead_outside_the_scope_is_noted_and_scored(self):
        self.ok("lead", "--write", "--add", "name=Ministry", "customer_type=enterprise", "channel=event", "source=cold",
                "beyond=government")
        self.file("L1", "need_today", source=self.source())
        self.ok("confidence", "--lead", "L1", "--value", "1", "--write")
        payload = self.ok("score", "--lead", "L1")
        self.assertEqual(codes(payload["findings"]), ["beyond_scope"])


class ConfidenceTest(Workspace):
    def setUp(self):
        super().setUp()
        self.lead = self.add_lead()
        self.file(self.lead, "need_today", source=self.source())
        self.file(self.lead, "authority_others", source=self.source(), quote="It is the CFO, Mark Levi, who signs.")

    def set(self, value):
        return self.run_json("confidence", "--lead", self.lead, "--value", str(value), "--write")

    def test_the_founders_estimate_is_set_beside_the_evidence(self):
        code, payload = self.set(3)
        self.assertEqual((code, payload["confidence"], payload["band"], payload["code"], payload["findings"]),
                         (0, 3, 2, "N2 A2 B0 T0", []))
        self.assertEqual(self.saved()["bant"]["confidence"], {self.lead: {"value": 3, "date": self.TODAY}})

    def test_a_gap_of_two_is_a_finding_in_either_direction(self):
        code, payload = self.set(4)
        self.assertEqual((code, codes(payload["findings"])), (1, ["optimism_gap"]))
        self.assertEqual(payload["findings"][0]["text"], STRINGS["finding.optimism_gap"]["he"].format(confidence=4, band=2, total=4))
        self.assertEqual(self.set(5)[0], 1)
        for value in (1, 2, 3):
            code, payload = self.set(value)
            self.assertEqual((code, payload["findings"]), (0, []), value)
        for sign, value in (("budget_resources", "Dana"), ("timeline_event", "2027-01-01"), ("need_number", "12")):
            self.file(self.lead, sign, value=value)
        code, payload = self.set(2)
        self.assertEqual((code, payload["band"], codes(payload["findings"])), (0, 4, ["caution_gap", "from_memory_only"]))
        self.assertEqual(codes(self.set(3)[1]["findings"]), ["from_memory_only"])

    def test_only_one_to_five_is_an_estimate(self):
        for value in ("0", "6", "high"):
            self.refused("confidence", "--lead", self.lead, "--value", value, "--write")

    def test_the_estimate_of_the_last_call_review_is_used_until_one_is_given_here(self):
        data = self.saved()
        data["calls"] = {"debriefs": [{"id": "D1", "lead": self.lead, "confidence": 5}, {"id": "D2", "lead": "L9", "confidence": 1},
                                      {"id": "D3", "lead": self.lead, "confidence": 4}, {"id": "D4", "lead": self.lead}]}
        state.save(self.state, data)
        payload = self.ask("score", "--lead", self.lead)
        self.assertEqual((payload["confidence"], codes(payload["findings"])), (4, ["optimism_gap"]))
        self.set(2)
        self.assertEqual(self.ok("score", "--lead", self.lead)["confidence"], 2)


class GapsTest(Workspace):
    def test_what_is_missing_and_what_was_answered_against(self):
        lead = self.add_lead("Corner Shop", kind="sme")
        self.file(lead, "need_today")
        self.file(lead, "need_consequence", direction="contradicts", quote="Nothing happens if we wait a year.")
        self.file(lead, "budget_mechanism", direction="contradicts", quote="We do not buy new software at all.", date="2026-12-11")
        self.file(lead, "timeline_goals", basis="hypothesis", quote="")
        payload = self.ok("gaps", "--lead", lead, "--lang", "en")
        self.assertEqual(payload["code"], "N2- A0 B0- T1")
        missing = [(row["letter"], row["sign"]) for row in payload["missing"]]
        self.assertEqual(missing[:2], [("need", "need_felt"), ("need", "need_number")])
        self.assertEqual([letter for letter, _ in missing], ["need"] * 2 + ["authority"] * 4 + ["budget"] * 2 + ["timeline"] * 4)
        self.assertIn(("timeline", "timeline_goals"), missing)
        number = payload["missing"][1]
        self.assertEqual((number["text"], number["reaches"], number["by_question"]), (TABLES["signs"][3]["en"], 3, True))
        met = [row for row in payload["missing"] if row["sign"] == "authority_met"][0]
        self.assertFalse(met["by_question"])
        vitamin, plain = payload["against"]
        self.assertEqual(vitamin, {"evidence": "E2", "letter": "need", "sign": "need_consequence", "text": TABLES["signals"][0]["en"],
                                   "quote": "Nothing happens if we wait a year.", "date": "2026-12-10",
                                   "check": TABLES["signals"][0]["ask_en"]})
        self.assertEqual(plain, {"evidence": "E3", "letter": "budget", "sign": "budget_mechanism", "text": TABLES["signs"][10]["en"],
                                 "quote": "We do not buy new software at all.", "date": "2026-12-11"})


class AskTest(Workspace):
    def test_the_next_question_and_how_to_run_it(self):
        lead = self.add_lead()
        self.file(lead, "need_today")
        payload = self.ok("ask", "--lead", lead, "--lang", "en")
        self.assertEqual(payload["code"], "N2 A0 B0 T0")
        self.assertEqual(payload["next"], [{"letter": "authority", "letter_name": "Authority", "level_now": 0,
                                            "sign": "authority_decider", "would_show": TABLES["signs"][5]["en"], "reaches": 3,
                                            "question": "frame:authority:enterprise",
                                            "ask": TABLES["frame"][1]["enterprise_en"]}])
        self.assertEqual(payload["reminders"], [row["en"] for row in TABLES["reminders"]])
        three = self.ok("ask", "--lead", lead, "--count", "3")["next"]
        self.assertEqual([row["letter"] for row in three], ["authority", "budget", "timeline"])
        self.assertEqual(three[1]["ask"], TABLES["questions"]["budget"][0]["he"])
        self.refused("ask", "--lead", lead, "--count", "4")
        self.assertEqual(len(self.ok("ask", "--lead", lead, "--count", "1")["next"]), 1)
        self.assertEqual(len(self.ok("ask", "--lead", lead, "--count", "2")["next"]), 2)
        for argv in (["ask"], ["score"], ["gaps"], ["card"], ["decide", "kind=pov"], ["evidence"], ["relation"],
                     ["confidence", "--value", "3"]):
            self.assertIn("required: --lead", self.refused(*argv), argv)
        self.assertIn("required: --value", self.refused("confidence", "--lead", lead))

    def test_when_every_letter_is_at_the_top_there_is_nothing_to_ask(self):
        lead = self.add_lead("Corner Shop", kind="sme")
        for sign in ("need_number", "authority_decider", "budget_resources", "timeline_event"):
            self.file(lead, sign, value="given")
        payload = self.ok("ask", "--lead", lead)
        self.assertEqual((payload["next"], codes(payload["findings"], "note")), ([], ["nothing_to_ask"]))


class CheckTest(Workspace):
    def test_a_direct_budget_question_is_caught_in_both_languages(self):
        code, payload = self.run_json("check", "--lang", "en", "--text", "So, what\u2019s  your Budget for this?")
        self.assertEqual((code, payload["clear"], codes(payload["findings"], "ask")), (1, False, ["do_not_ask"]))
        self.assertIn(TABLES["questions"]["budget"][0]["en"], payload["findings"][0]["text"])
        self.assertIn("(what's your budget)", payload["findings"][0]["text"])
        hebrew = TABLES["do_not_ask"][0]["he"][0]
        code, payload = self.run_json("check", "--stdin", stdin="\u05d0\u05d6 " + hebrew + "?")
        self.assertEqual((code, payload["clear"]), (1, False))
        self.assertIn(TABLES["questions"]["budget"][0]["he"], payload["findings"][0]["text"])

    def test_the_guides_own_questions_pass(self):
        for letter in TABLES["questions"].values():
            for question in letter:
                for lang in ("he", "en"):
                    payload = self.ok("check", "--text", question[lang])
                    self.assertEqual((payload["clear"], payload["checked"]), (True, question[lang]))
        for row in TABLES["frame"]:
            for key in ("sme_he", "sme_en", "enterprise_he", "enterprise_en"):
                self.assertTrue(self.ok("check", "--text", row[key])["clear"], key)

    def test_there_must_be_something_to_check(self):
        self.assertIn("--stdin or --text", self.refused("check"))
        self.assertIn("--stdin or --text", self.refused("check", "--stdin", stdin="  \n"))


class DecideTest(Workspace):
    def test_the_decision_is_recorded_beside_the_recommendation_of_that_moment(self):
        lead = self.add_lead()
        self.file(lead, "need_today")
        payload = self.ok("decide", "--lead", lead, "--write", "kind=go_on", "note=The CFO joins next week")
        self.assertEqual(codes(payload["findings"], "note"), ["decision_recorded"])
        self.assertIn(TABLES["decisions"][0]["he"], payload["findings"][0]["text"])
        self.assertEqual(payload["decision"], {"id": "K1", "kind": "go_on", "note": "The CFO joins next week", "lead": lead,
                                               "date": self.TODAY, "advice": "deepen", "code": "N2 A0 B0 T0", "total": 2,
                                               "created": self.TODAY})
        other = self.ok("decide", "--lead", lead, "--write", "kind=pov", "--lang", "en")
        self.assertEqual(codes(other["findings"], "note"), ["decision_differs"])
        self.assertEqual(other["findings"][0]["text"], STRINGS["finding.decision_differs"]["en"].format(
            decision="Move to a Proof of Value", advice=TABLES["advice"][0]["en"].rstrip(".")))
        self.assertEqual([row["id"] for row in self.saved()["bant"]["decisions"]], ["K1", "K2"])
        self.assertEqual(codes(self.ok("decide", "--lead", lead, "--write", "kind=released")["findings"]), ["decision_differs"])
        self.assertIn("kind must be one of", self.refused("decide", "--lead", lead, "--write", "kind=drop"))
        self.assertIn("kind is required", self.refused("decide", "--lead", lead, "--write"))

    def test_each_decision_fits_its_recommendation(self):
        lead = self.add_lead()
        self.file(lead, "need_consequence", direction="contradicts", quote="Nothing happens if we wait a year.")
        for kind in ("released", "deferred"):
            self.assertEqual(codes(self.ok("decide", "--lead", lead, "--write", "kind=" + kind)["findings"]), ["decision_recorded"])
        self.assertEqual(self.saved()["bant"]["decisions"][0]["advice"], "consider_release")


class DocumentTest(Workspace):
    def build(self):
        lead = self.add_lead("Northwind")
        source = self.source()
        self.file(lead, "need_number", source=source, value="12 hours", date="2026-10-01")
        self.file(lead, "need_consequence", direction="contradicts", quote="Nothing happens if we wait a year.")
        self.file(lead, "budget_approved", direction="contradicts", quote="There is no budget line this year.")
        self.file(lead, "timeline_goals", quote="Our goal for Q1 is cutting handling time.")
        return lead

    def test_the_card_of_a_lead(self):
        lead = self.build()
        code, out, _ = self.run_text("card", "--lead", lead, "--lang", "en")
        self.assertEqual(code, 1)
        lines = out.split("\n")
        self.assertEqual(lines[:5], ["# BANT card: Northwind", "", "Customer type: Large customer, enterprise", "",
                                     "Score: N3- A0 B0- T2. Total: 5 out of 12."])
        self.assertIn("| Letter | Level | What it rests on | Marks |", lines)
        self.assertIn("| N, Need | 3: %s | %s | answered against, old evidence |"
                      % (TABLES["levels"][3]["en"], TABLES["signs"][3]["en"]), lines)
        self.assertIn("| A, Authority | 0: Nothing known | None |  |", lines)
        self.assertIn("| T, Timeline | 2: The customer said | %s | from memory |" % TABLES["signs"][15]["en"], lines)
        self.assertIn("- Authority: %s (reaches level 3)" % TABLES["signs"][5]["en"], lines)
        self.assertNotIn("- Need: %s (reaches level 3)" % TABLES["signs"][3]["en"], lines)
        self.assertIn('- %s. The customer: "Nothing happens if we wait a year.". A question to check it: %s'
                      % (TABLES["signals"][0]["en"], TABLES["signals"][0]["ask_en"]), lines)
        self.assertIn('- %s. The customer: "There is no budget line this year."' % TABLES["signs"][13]["en"], lines)
        ask = lines.index("## The next question")
        self.assertEqual(lines[ask + 2], TABLES["frame"][1]["enterprise_en"])
        self.assertEqual(lines[ask + 4], "Letter: Authority. An answer would show: %s." % TABLES["signs"][5]["en"])
        self.assertEqual(lines[ask + 6], "## The recommendation")
        advice = lines.index("## The recommendation")
        self.assertEqual(lines[advice + 2], TABLES["advice"][2]["en"])
        self.assertEqual(lines[advice + 4], TABLES["advice_frame"]["only_en"])
        self.assertEqual(lines[advice + 6], "### What the engine does not see")
        self.assertIn("A question for you: " + TABLES["advice_frame"]["counter_en"], lines)
        self.assertIn("You have not given your own confidence score yet.", lines)
        self.assertEqual(lines[-5:], ["## What was checked and what was not", "", "- " + STRINGS["doc.checked_yes"]["en"],
                                      "- " + STRINGS["doc.checked_no"]["en"], ""])
        self.assertTrue(out.endswith("- " + STRINGS["doc.checked_no"]["en"] + "\n"))
        order = [lines.index(heading) for heading in ("## What is missing", "## What the customer answered against",
                                                       "## The next question", "## The recommendation",
                                                       "## Your estimate and your decision", "## What was checked and what was not")]
        self.assertEqual(order, sorted(order))

    def test_the_card_after_an_estimate_and_a_decision_and_to_a_file(self):
        lead = self.build()
        self.run_json("confidence", "--lead", lead, "--value", "2", "--write")
        self.ok("decide", "--lead", lead, "--write", "kind=deferred")
        path = os.path.join(self.folder, "cards", "northwind.md")
        code, payload = self.run_json("card", "--lead", lead, "--out", path)
        self.assertEqual((code, payload["out"], codes(payload["findings"])), (0, path, ["evidence_stale", "from_memory_only"]))
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn(STRINGS["doc.estimate"]["he"].format(confidence=2, band=2), text)
        self.assertIn(STRINGS["doc.decision"]["he"].format(decision=TABLES["decisions"][3]["he"], date=self.TODAY), text)
        self.assertNotIn(STRINGS["doc.no_estimate"]["he"], text)
        self.assertEqual(os.listdir(os.path.dirname(path)), ["northwind.md"])

    def test_a_card_with_nothing_against_and_nothing_left_to_ask(self):
        lead = self.add_lead("Corner Shop", kind="sme")
        for sign in ("need_number", "authority_decider", "budget_resources", "timeline_event"):
            self.file(lead, sign, value="given")
        code, out, _ = self.run_text("card", "--lead", lead, "--lang", "en")
        self.assertEqual(code, 1)
        self.assertNotIn("## What the customer answered against", out)
        self.assertIn("## The next question\n\n%s\n" % STRINGS["finding.nothing_to_ask"]["en"], out)
        self.assertIn("## What is missing\n\n- Need: ", out)
        every = score.signs_for(TABLES, "sme")
        for number, sign in enumerate(every):
            if sign["id"] not in ("need_number", "authority_decider", "budget_resources", "timeline_event"):
                self.file(lead, sign["id"], value="given", quote="Answered in the call, number %d." % number)
        _, done, _ = self.run_text("card", "--lead", lead, "--lang", "en")
        self.assertIn("## What is missing\n\nEvery sign was answered.\n", done)

    def test_the_board_sets_the_leads_side_by_side(self):
        first, second, third = self.add_lead("Beta"), self.add_lead("Alpha", kind="sme"), self.add_lead("Gamma")
        fund, gone = self.add_lead("Fund", kind="sme"), self.add_lead("Gone", kind="sme")
        self.file(first, "need_today")
        self.file(second, "need_today")
        self.file(third, "need_number", value="12")
        self.file(gone, "need_number", value="12")
        self.run_json("relation", "--lead", fund, "--is", "investor", "--write")
        self.ok("stop", "--lead", gone, "--kind", "released", "--reason", "timing", "--write")
        self.ok("decide", "--lead", second, "--write", "kind=go_on")
        code, out, _ = self.run_text("board", "--lang", "en")
        self.assertEqual(code, 0)
        lines = out.split("\n")
        self.assertEqual(lines[0], "# The leads by BANT")
        self.assertEqual(lines[2], "| Lead | Type | Score | Total | Recommendation | Your decision |")
        advice = TABLES["advice"][0]["en"]
        self.assertEqual(lines[4:7], ["| Gamma | Large customer, enterprise | N3 A0 B0 T0 | 3 / 12 | %s | None |" % advice,
                                      "| Alpha | Small customer, SMB | N2 A0 B0 T0 | 2 / 12 | %s | Go on with discovery |" % advice,
                                      "| Beta | Large customer, enterprise | N2 A0 B0 T0 | 2 / 12 | %s | None |" % advice])
        self.assertEqual(lines[7:], ["", TABLES["advice_frame"]["only_en"], "", STRINGS["doc.board_note"]["en"], ""])

    def test_a_board_with_no_leads_says_so(self):
        code, out, _ = self.run_text("board")
        self.assertEqual(code, 0)
        self.assertIn(STRINGS["doc.no_leads"]["he"], out)
        self.assertNotIn("|", out)


class ListsTest(Workspace):
    def test_the_tables_can_be_read_from_the_command_line(self):
        sizes = {"signs": 19, "levels": 4, "signals": 5, "postmortem": 5, "reminders": 5, "blindspots": 4}
        for name, size in sizes.items():
            items = self.ok(name, "--lang", "en")["items"]
            self.assertEqual(len(items), size, name)
            self.assertTrue(all(row["text"] for row in items), name)

    def test_the_frame_and_the_bank_for_one_type(self):
        lead = self.add_lead("Corner Shop", kind="sme")
        payload = self.ok("questions", "--lead", lead, "--lang", "en")
        self.assertEqual(payload["type"], "sme")
        budget = payload["frame"][0]
        self.assertEqual((budget["id"], budget["letter"], budget["name"], budget["ask"]),
                         ("budget", "B", "Budget", TABLES["frame"][0]["sme_en"]))
        self.assertEqual(budget["bank"][0], {"id": "B1", "ask": TABLES["questions"]["budget"][0]["en"]})
        large = self.ok("questions", "--type", "enterprise")
        self.assertEqual(large["frame"][0]["ask"], TABLES["frame"][0]["enterprise_he"])
        for argv in (["questions"], ["questions", "--type", "huge"]):
            self.assertIn("--type sme or enterprise", self.refused(*argv))

    def test_the_self_check_passes(self):
        payload = self.ok("doctor")
        self.assertEqual((payload["problems"], payload["network"], payload["subprocess"], payload["environment"],
                          payload["dynamic_code"]), ([], False, False, False, []))


class RubricTest(unittest.TestCase):
    def problems(self, change, strings=None):
        tables = copy.deepcopy(TABLES)
        change(tables)
        return engine.check_tables(tables, SHARED, strings or STRINGS)

    def expect(self, change, sentence, strings=None):
        found = self.problems(change, strings)
        self.assertTrue(any(sentence in problem for problem in found), (sentence, found))

    def test_the_rubric_as_written_is_sound(self):
        self.assertEqual(engine.check_tables(TABLES, SHARED, STRINGS), [])

    def test_a_broken_sign_is_named(self):
        def sign(index, **changes):
            return lambda tables: tables["signs"][index].update(changes)

        self.expect(sign(0, letter="price"), "sign need_felt has an unknown letter")
        self.expect(sign(0, level=1), "sign need_felt must reach level 2 or 3")
        self.expect(sign(0, level=4), "sign need_felt must reach level 2 or 3")
        self.expect(sign(0, types=[]), "sign need_felt has no customer type")
        self.expect(sign(0, types=["sme", "giant"]), "sign need_felt has no customer type")
        self.expect(sign(1, questions=["N9"]), "sign need_today points at a question that does not exist: N9")
        self.expect(sign(1, questions=["frame:giant"]), "sign need_today points at a question that does not exist")
        self.expect(sign(1, signal="no_trigger"), "sign need_today points at a sign of the guide that is not of its letter")
        self.expect(sign(1, signal="unknown"), "sign need_today points at a sign of the guide that is not of its letter")
        self.expect(sign(1, signal="vitamin"), "the guide's sign vitamin must be carried by exactly one sign")
        self.expect(lambda tables: tables["signs"][2].pop("signal"), "the guide's sign vitamin must be carried by exactly one sign")
        self.assertEqual(self.problems(sign(0, level=3)), [])

    def test_every_letter_keeps_a_way_up_and_a_question_for_each_type(self):
        def drop(*names):
            return lambda tables: tables.update(signs=[sign for sign in tables["signs"] if sign["id"] not in names])

        self.expect(drop("need_number"), "letter need has no sign that reaches level 3 for sme")
        self.expect(drop("need_number"), "letter need has no sign that reaches level 3 for enterprise")
        found = self.problems(drop("budget_resources"))
        self.assertIn("letter budget has no sign that reaches level 3 for sme", found)
        self.assertNotIn("letter budget has no sign that reaches level 3 for enterprise", found)

        def mute(tables):
            for sign in tables["signs"]:
                if sign["letter"] == "timeline" and "sme" in sign["types"]:
                    sign["questions"] = []

        found = self.problems(mute)
        self.assertIn("letter timeline has no sign with a question for sme", found)
        self.assertNotIn("letter timeline has no sign with a question for enterprise", found)

    def test_the_advice_table_is_checked(self):
        self.expect(lambda tables: tables["advice_rows"].pop(), "the last row of the advice table must always hold")
        self.expect(lambda tables: tables.update(advice_rows=[]), "the last row of the advice table must always hold")
        self.expect(lambda tables: tables["advice_rows"][0].update(gives="drop"), "advice row need_against gives a recommendation that does not exist")
        self.expect(lambda tables: tables["advice_rows"][1]["when"][0].update(op="about"), "advice row two_against has a broken condition")
        self.expect(lambda tables: tables["advice_rows"][1]["when"][0].update(path=""), "advice row two_against has a broken condition")
        self.expect(lambda tables: tables["advice_rows"].pop(2), "the recommendation advance is given by no row")
        self.expect(lambda tables: tables["decisions"][0].update(fits=["drop"]), "decision go_on fits a recommendation that does not exist")
        self.expect(lambda tables: tables["decisions"][0].update(fits=[]), "decision go_on fits a recommendation that does not exist")

    def test_nothing_the_founder_reads_is_worded_as_a_ruling(self):
        must = TABLES["verdict_words"]["he"][0]
        self.expect(lambda tables: tables["advice"][0].update(en="You must drop this lead."), "worded as a ruling (must)")
        self.expect(lambda tables: tables["advice"][1].update(he="\u05d0\u05ea\u05d4 %s \u05dc\u05e7\u05d3\u05dd." % must), "worded as a ruling (%s)" % must)
        self.expect(lambda tables: tables["advice_frame"].update(only_en="It is never wrong."), "worded as a ruling (never)")
        self.expect(lambda tables: tables["blind_spots"][0].update(en="It always knows."), "worded as a ruling (always)")
        for key in ("doc.board_note", "finding.need_gate"):
            strings = copy.deepcopy(STRINGS)
            strings[key]["en"] = "This lead is definitely lost."
            self.expect(lambda tables: None, "worded as a ruling (definitely): This lead is definitely lost.", strings)
        other = copy.deepcopy(STRINGS)
        other["note.internal"] = {"he": must, "en": "must"}
        self.assertEqual(self.problems(lambda tables: None, other), [])

    def test_the_rest_of_the_tables(self):
        self.expect(lambda tables: tables["do_not_ask"][0].update(instead="B9"), "do_not_ask budget_direct names a question that does not exist")
        self.expect(lambda tables: tables["settings"].update(stale_days=0), "setting stale_days must be a whole number")
        self.expect(lambda tables: tables["settings"].update(gap_alert=True), "setting gap_alert must be a whole number")
        self.expect(lambda tables: tables["settings"].update(band_step="3"), "setting band_step must be a whole number")
        self.expect(lambda tables: tables.pop("reminders"), "the shared table reminders is missing")
        self.expect(lambda tables: tables["frame"].pop(), "the frame and the question bank must hold exactly the four letters")
        self.expect(lambda tables: tables["questions"].pop("need"), "the frame and the question bank must hold exactly the four letters")
        self.assertEqual(self.problems(lambda tables: tables["settings"].update(stale_days=1)), [])


if __name__ == "__main__":
    unittest.main()
