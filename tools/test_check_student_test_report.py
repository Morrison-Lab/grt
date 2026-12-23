#!/usr/bin/env python3
"""Self-test for check_student_test_report.py: python3 tools/test_check_student_test_report.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_student_test_report import ReportCheck  # noqa: E402

STUDENT = ReportCheck.STUDENT_TEST
PILOT = ReportCheck.TA_PILOT


class MissingStudentTest(unittest.TestCase):
    def test_assessment_without_report_is_flagged(self):
        changed = ["Homework/2000-fall-instructor/hw1.qmd", "tools/x.py"]
        self.assertEqual(
            ReportCheck.missing(changed, STUDENT),
            ["Homework/2000-fall-instructor/hw1.qmd"],
        )

    def test_each_assessment_directory_counts(self):
        for path in (
            "Exams/a/midterm.qmd",
            "Quizzes/a/quiz.qmd",
            "Labs/a/lab.qmd",
            "exercises/t/_exr-x.qmd",
        ):
            self.assertEqual(ReportCheck.missing([path], STUDENT), [path], path)

    def test_report_alongside_assessment_passes(self):
        changed = [
            "Exams/a/midterm.qmd",
            "reports/student-test/2026-10-20-mt1/README.md",
        ]
        self.assertEqual(ReportCheck.missing(changed, STUDENT), [])

    def test_method_readme_is_not_a_report(self):
        changed = ["Exams/a/midterm.qmd", "reports/student-test/README.md"]
        self.assertEqual(ReportCheck.missing(changed, STUDENT), ["Exams/a/midterm.qmd"])

    def test_directory_readme_is_not_an_assessment(self):
        self.assertEqual(ReportCheck.missing(["Homework/README.md"], STUDENT), [])

    def test_unrelated_change_passes(self):
        self.assertEqual(ReportCheck.missing(["CLAUDE.md", "tools/a.py"], STUDENT), [])


class MissingTaPilot(unittest.TestCase):
    def test_exam_without_pilot_is_flagged(self):
        changed = ["Exams/a/midterm1.qmd", "reports/student-test/2027-01-20-mt1/README.md"]
        self.assertEqual(ReportCheck.missing(changed, PILOT), ["Exams/a/midterm1.qmd"])

    def test_pilot_report_passes(self):
        changed = ["Exams/a/midterm1.qmd", "reports/ta-pilot/2027-01-25-midterm1/README.md"]
        self.assertEqual(ReportCheck.missing(changed, PILOT), [])

    def test_pilot_method_readme_is_not_a_report(self):
        changed = ["Exams/a/midterm1.qmd", "reports/ta-pilot/README.md"]
        self.assertEqual(ReportCheck.missing(changed, PILOT), ["Exams/a/midterm1.qmd"])

    def test_other_assessments_need_no_pilot(self):
        for path in ("Homework/a/hw1.qmd", "Quizzes/a/q.qmd", "exercises/t/_exr-x.qmd"):
            self.assertEqual(ReportCheck.missing([path], PILOT), [], path)


class Warnings(unittest.TestCase):
    def test_exam_with_no_reports_warns_twice(self):
        found = ReportCheck.warnings(["Exams/a/final.qmd"])
        self.assertEqual(len(found), 2)
        self.assertIn("No student-test report", found[0])
        self.assertIn("No TA-pilot report", found[1])

    def test_homework_with_report_is_clean(self):
        changed = ["Homework/a/hw1.qmd", "reports/student-test/x/README.md"]
        self.assertEqual(ReportCheck.warnings(changed), [])


if __name__ == "__main__":
    unittest.main()
