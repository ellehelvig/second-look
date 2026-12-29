"""Checks added after a do-nothing and shortcut review of the test suite.

Each test pairs a refusal with the valid version of the same step, or checks a
rule the original suite did not reach, so a version of the code that refuses
everything, skips work, or hardcodes answers cannot pass.
"""

import unittest
from datetime import date

from secondlook import Case, CaseError, Policy, Request
from test_case import decision, person


def review_case(**overrides):
    case = Case("C1", decision(**overrides))
    case.receive_request(Request("review", date(2027, 3, 5)))
    return case


RATIONALE = "I reread the peer feedback themes and the project history before deciding this."


class ValidStepsStillWork(unittest.TestCase):
    """Positive controls for the refusal tests in test_case.py."""

    def test_notice_on_decision_day_accepted(self):
        case = Case("C1", decision())
        case.give_notice(date(2027, 3, 1), "HR")
        self.assertEqual(case.notice_given_on, date(2027, 3, 1))

    def test_correction_on_a_used_field_accepted(self):
        case = Case("C1", decision())
        case.receive_request(Request("correction", date(2027, 3, 5), field_name="Projects led", corrected_value="3"))
        self.assertEqual(len(case.requests), 1)

    def test_review_flow_closes_with_valid_inputs(self):
        case = review_case()
        case.assign_reviewer(date(2027, 3, 6), person("Lee Park"))
        case.reconsider(date(2027, 3, 9), "Lee Park", "changed", RATIONALE, evidence=["The full file"])
        self.assertEqual(case.review_outcome, "changed")
        self.assertIsNotNone(case.requests[0].resolved_on)


class RulesTheSuiteMissed(unittest.TestCase):
    def test_on_time_explanation_not_logged_late(self):
        case = Case("C1", decision())
        case.send_explanation(date(2027, 3, 5), "HR")
        self.assertNotIn("late", case.log[-1].what)

    def test_explanation_lists_every_right(self):
        text = Case("C1", decision()).send_explanation(date(2027, 3, 5), "HR")
        for right in ["copy of the personal data", "correct any of that data", "review and reconsider"]:
            self.assertIn(right, text)

    def test_policy_changes_explanation_and_retention(self):
        case = Case("C1", decision(), Policy(explanation_days=14, retention_years=5))
        self.assertEqual(case.explanation_due, date(2027, 3, 15))
        self.assertEqual(case.retain_until, date(2032, 3, 1))

    def test_data_request_uses_data_deadline(self):
        case = Case("C1", decision(), Policy(data_response_days=7, review_days=30))
        case.receive_request(Request("data_access", date(2027, 3, 5)))
        self.assertEqual(case.due_date(case.requests[0]), date(2027, 3, 12))

    def test_overdue_request_flagged(self):
        case = Case("C1", decision())
        case.send_explanation(date(2027, 3, 5), "HR")
        case.receive_request(Request("data_access", date(2027, 3, 5)))
        self.assertEqual(case.overdue(date(2027, 4, 19)), [])
        self.assertEqual(len(case.overdue(date(2027, 4, 20))), 1)

    def test_declined_correction_leaves_data_alone(self):
        case = Case("C1", decision())
        case.receive_request(Request("correction", date(2027, 3, 5), field_name="Projects led", corrected_value="3"))
        case.decide_correction(date(2027, 3, 6), "HR", accept=False, reason="Project list confirms two.")
        self.assertEqual(case.decision.data_used["Projects led"], "2")
        self.assertTrue(case.requests[0].resolution.startswith("Declined"))

    def test_blank_correction_rejected(self):
        case = Case("C1", decision())
        with self.assertRaises(CaseError):
            case.receive_request(Request("correction", date(2027, 3, 5), field_name="Projects led", corrected_value=""))

    def test_unknown_request_type_rejected(self):
        with self.assertRaises(CaseError):
            Case("C1", decision()).receive_request(Request("appeal", date(2027, 3, 5)))

    def test_no_review_for_favorable_decision(self):
        with self.assertRaises(CaseError):
            Case("C1", decision(adverse=False)).receive_request(Request("review", date(2027, 3, 5)))

    def test_outcome_must_be_upheld_or_changed(self):
        case = review_case()
        case.assign_reviewer(date(2027, 3, 6), person("Lee Park"))
        with self.assertRaises(CaseError):
            case.reconsider(date(2027, 3, 9), "Lee Park", "approved", RATIONALE, evidence=["The full file"])

    def test_review_needs_an_assigned_reviewer(self):
        with self.assertRaises(CaseError):
            review_case().reconsider(date(2027, 3, 9), "Lee Park", "upheld", RATIONALE, evidence=["The full file"])


class ToolByName(unittest.TestCase):
    """Fails on the current code: the tool is only blocked when called "tool"."""

    def test_tool_name_cannot_own_decision(self):
        with self.assertRaises(CaseError):
            decision(decided_by="Calibration Helper")

    def test_tool_name_cannot_review(self):
        with self.assertRaises(CaseError):
            review_case().assign_reviewer(date(2027, 3, 6), person("Calibration Helper"))


if __name__ == "__main__":
    unittest.main()
