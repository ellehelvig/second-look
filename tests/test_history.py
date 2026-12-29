import unittest
from datetime import date

from secondlook import Case, CaseError, Request
from test_case import decision, person


class HistoryRules(unittest.TestCase):
    def test_request_cannot_precede_decision(self):
        case = Case("audit", decision())
        with self.assertRaises(CaseError):
            case.receive_request(Request("review", date(2020, 1, 1)))
        self.assertEqual(case.requests, [])
        self.assertEqual(case.log, [])

    def test_explanation_cannot_precede_decision(self):
        case = Case("audit", decision())
        with self.assertRaises(CaseError):
            case.send_explanation(date(2020, 1, 1), "HR")
        self.assertIsNone(case.explanation_sent_on)

    def test_review_cannot_close_before_assignment(self):
        case = Case("audit", decision())
        case.receive_request(Request("review", date(2027, 3, 5)))
        case.assign_reviewer(date(2027, 3, 6), person("Reviewer"))
        for on in [date(2020, 1, 1), date(2027, 3, 5)]:
            with self.subTest(on=on), self.assertRaises(CaseError):
                case.reconsider(on, "Reviewer", "changed", "I reviewed all relevant facts carefully and reached this conclusion independently.", evidence=["The full file"])
        self.assertIsNone(case.review_outcome)
        self.assertIsNone(case.requests[0].resolved_on)

    def test_request_resolutions_cannot_be_backdated(self):
        for kind in ["data_access", "correction", "review"]:
            with self.subTest(kind=kind):
                case = Case("audit", decision())
                case.receive_request(Request(kind, date(2027, 3, 5), field_name="Projects led", corrected_value="3"))
                with self.assertRaises(CaseError):
                    if kind == "data_access":
                        case.answer_data_access(date(2027, 3, 4), "HR")
                    elif kind == "correction":
                        case.decide_correction(date(2027, 3, 4), "HR", True, "Checked evidence")
                    else:
                        case.assign_reviewer(date(2027, 3, 4), person("Reviewer"))
                self.assertIsNone(case.requests[0].resolved_on)

    def test_notice_before_decision_and_same_day_steps_are_valid(self):
        case = Case("audit", decision())
        case.give_notice(date(2027, 2, 28), "HR")
        case.receive_request(Request("review", date(2027, 3, 1)))
        case.assign_reviewer(date(2027, 3, 1), person("Reviewer"))
        case.reconsider(date(2027, 3, 1), "Reviewer", "changed", "I reviewed all relevant facts carefully and reached this conclusion independently.", evidence=["The full file"])
        self.assertEqual(case.review_outcome, "changed")

    def test_every_accepted_correction_must_be_named(self):
        case = Case("audit", decision())
        for field in ["Projects led", "Tenure in level (months)"]:
            case.receive_request(Request("correction", date(2027, 3, 5), field_name=field, corrected_value="3"))
        for _ in range(2):
            case.decide_correction(date(2027, 3, 6), "HR", True, "Verified evidence")
        case.receive_request(Request("review", date(2027, 3, 7)))
        case.assign_reviewer(date(2027, 3, 8), person("Reviewer"))
        with self.assertRaises(CaseError):
            case.reconsider(date(2027, 3, 9), "Reviewer", "changed", "I considered Projects led carefully and reviewed supporting evidence before reaching my revised decision.", evidence=["The full file"])
        self.assertIsNone(case.review_outcome)
        case.reconsider(date(2027, 3, 9), "Reviewer", "changed", "Projects led and Tenure in level (months) were corrected and both informed my revised decision.", evidence=["The full file"])
        self.assertEqual(case.review_outcome, "changed")

    def test_later_notice_cannot_rewrite_history(self):
        case = Case("audit", decision())
        case.receive_request(Request("review", date(2027, 3, 5)))
        with self.assertRaises(CaseError):
            case.give_notice(date(2027, 2, 28), "HR")
        self.assertIsNone(case.notice_given_on)
