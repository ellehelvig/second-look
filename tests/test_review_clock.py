"""Acknowledgment, extension, reviewer record, and review response.

Each refusal is paired with the valid version of the same step.
"""

import unittest
from datetime import date
from pathlib import Path

from secondlook import Case, CaseError, Request
from secondlook.example import build_case
from test_case import decision, person

RATIONALE = "I reread the peer feedback themes and the project history before deciding this."
REASON = "Two feedback authors are on leave until next month."


def open_review(**overrides):
    case = Case("C1", decision(**overrides))
    case.send_explanation(date(2027, 3, 3), "HR")
    case.receive_request(Request("review", date(2027, 3, 5), "Please look at the Atlas project."))
    return case


class Acknowledgment(unittest.TestCase):
    def test_due_ten_days_after_the_request(self):
        case = open_review()
        self.assertEqual(case.acknowledge_by(case.requests[0]), date(2027, 3, 15))
        self.assertEqual(case.overdue(date(2027, 3, 15)), [])
        self.assertEqual(case.overdue(date(2027, 3, 16)), ["Review acknowledgment was due 2027-03-15."])

    def test_on_time_clears_the_flag(self):
        case = open_review()
        case.acknowledge_review(date(2027, 3, 15), "HR", "Lee Park will read the full file.")
        self.assertEqual(case.overdue(date(2027, 3, 20)), [])
        self.assertNotIn("late", case.log[-1].what)

    def test_late_is_accepted_and_logged_late(self):
        case = open_review()
        case.acknowledge_review(date(2027, 3, 16), "HR", "Lee Park will read the full file.")
        self.assertIn("(late)", case.log[-1].what)

    def test_must_say_what_happens_next(self):
        with self.assertRaises(CaseError):
            open_review().acknowledge_review(date(2027, 3, 6), "HR", " ")

    def test_only_once(self):
        case = open_review()
        case.acknowledge_review(date(2027, 3, 6), "HR", "Lee Park will read the full file.")
        with self.assertRaises(CaseError):
            case.acknowledge_review(date(2027, 3, 7), "HR", "Again.")


class Extension(unittest.TestCase):
    def setUp(self):
        self.case = open_review()

    def acknowledge(self, on=date(2027, 3, 8)):
        self.case.acknowledge_review(on, "HR", "Lee Park will read the full file.")

    def test_review_due_after_45_days(self):
        self.assertEqual(self.case.due_date(self.case.requests[0]), date(2027, 4, 19))

    def test_valid_extension_moves_the_date_and_holds_the_outcome(self):
        self.acknowledge()
        self.case.extend_review(date(2027, 4, 19), "HR", REASON, hold_outcome=True)
        self.assertEqual(self.case.due_date(self.case.requests[0]), date(2027, 6, 3))
        self.assertTrue(self.case.outcome_on_hold)
        self.case.assign_reviewer(date(2027, 4, 20), person("Lee Park"))
        self.case.reconsider(date(2027, 5, 1), "Lee Park", "upheld", RATIONALE, evidence=["The full file"])
        self.assertFalse(self.case.outcome_on_hold)
        self.assertEqual(self.case.review_record()["extension_reason"], REASON)

    def refuse(self, on=date(2027, 4, 1), reason=REASON, hold=True):
        before = len(self.case.log)
        with self.assertRaises(CaseError):
            self.case.extend_review(on, "HR", reason, hold_outcome=hold)
        self.assertEqual(len(self.case.log), before)
        self.assertFalse(self.case.outcome_on_hold)

    def test_needs_the_outcome_on_hold(self):
        self.acknowledge()
        self.refuse(hold=False)

    def test_needs_a_specific_reason(self):
        self.acknowledge()
        self.refuse(reason="Busy.")

    def test_not_after_the_due_date(self):
        self.acknowledge()
        self.refuse(on=date(2027, 4, 20))

    def test_needs_an_on_time_acknowledgment(self):
        self.refuse()
        self.acknowledge(on=date(2027, 3, 16))
        self.refuse()

    def test_not_when_the_explanation_was_late(self):
        self.case = Case("C1", decision())
        self.case.send_explanation(date(2027, 4, 2), "HR")
        self.case.receive_request(Request("review", date(2027, 4, 3)))
        self.acknowledge(on=date(2027, 4, 4))
        self.refuse(on=date(2027, 4, 5))

    def test_only_once(self):
        self.acknowledge()
        self.case.extend_review(date(2027, 4, 1), "HR", REASON, hold_outcome=True)
        with self.assertRaises(CaseError):
            self.case.extend_review(date(2027, 4, 2), "HR", REASON, hold_outcome=True)


class ReviewerRecord(unittest.TestCase):
    def test_authority_training_and_independence_are_required(self):
        for label in ["authority", "training", "independence"]:
            with self.subTest(label=label), self.assertRaises(CaseError):
                person("Lee Park", **{label: " "})

    def test_reviewer_needs_the_tools_intended_use_and_limits(self):
        for label in ["intended_use", "limitations"]:
            with self.subTest(label=label), self.assertRaises(CaseError):
                open_review(**{label: ""}).assign_reviewer(date(2027, 3, 6), person("Lee Park"))

    def test_evidence_is_required(self):
        case = open_review()
        case.assign_reviewer(date(2027, 3, 6), person("Lee Park"))
        with self.assertRaises(CaseError):
            case.reconsider(date(2027, 3, 9), "Lee Park", "upheld", RATIONALE, evidence=[" "])
        self.assertIsNone(case.review_outcome)

    def test_no_record_before_the_review_is_finished(self):
        with self.assertRaises(CaseError):
            open_review().review_record()

    def test_record_and_response_match_the_review(self):
        case = open_review()
        case.acknowledge_review(date(2027, 3, 8), "HR", "Lee Park will read the full file.")
        case.assign_reviewer(date(2027, 3, 9), person("Lee Park"))
        text = case.reconsider(date(2027, 3, 12), "Lee Park", "upheld", RATIONALE, evidence=["The Atlas project notes"])
        for expected in ["original decision stands", "Lee Park", "The Atlas project notes", RATIONALE]:
            self.assertIn(expected, text)
        record = case.review_record()
        self.assertEqual(record["acknowledged_on"], "2027-03-08")
        self.assertEqual(record["completed_on"], "2027-03-12")
        self.assertEqual(record["keep_until"], "2030-03-12")
        self.assertEqual(record["person_provided"], "Please look at the Atlas project.")
        self.assertTrue(all(record[k] for k in ["authority", "training", "independence", "evidence", "justification"]))

    def test_late_review_is_logged_late(self):
        case = open_review()
        case.assign_reviewer(date(2027, 3, 9), person("Lee Park"))
        case.reconsider(date(2027, 4, 20), "Lee Park", "upheld", RATIONALE, evidence=["The full file"])
        self.assertIn("(late)", case.log[-1].what)

    def test_example_response_reports_the_change(self):
        _, _, response = build_case()
        self.assertIn("original decision has been changed", response)

    def test_published_example_matches_the_code(self):
        page = (Path(__file__).resolve().parent.parent / "docs" / "example-explanation.md").read_text(encoding="utf-8")
        _, explanation, response = build_case()
        self.assertIn(explanation, page)
        self.assertIn(response, page)


if __name__ == "__main__":
    unittest.main()
