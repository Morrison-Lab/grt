#!/usr/bin/env python3
"""Self-test for check_student_test_report.py: python3 tools/test_check_student_test_report.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_student_test_report as chk  # noqa: E402


class MissingReport(unittest.TestCase):
    def test_assessment_without_report_is_flagged(self):
        changed = ["Homework/2000-fall-instructor/hw1.qmd", "tools/x.py"]
        self.assertEqual(
            chk.missing_report(changed), ["Homework/2000-fall-instructor/hw1.qmd"]
        )

    def test_each_assessment_directory_counts(self):
        for path in (
            "Exams/a/midterm.qmd",
            "Quizzes/a/quiz.qmd",
            "Labs/a/lab.qmd",
            "exercises/t/_exr-x.qmd",
        ):
            self.assertEqual(chk.missing_report([path]), [path], path)

    def test_report_alongside_assessment_passes(self):
        changed = [
            "Exams/a/midterm.qmd",
            "reports/student-test/2026-10-20-mt1/README.md",
        ]
        self.assertEqual(chk.missing_report(changed), [])

    def test_method_readme_is_not_a_report(self):
        changed = ["Exams/a/midterm.qmd", "reports/student-test/README.md"]
        self.assertEqual(chk.missing_report(changed), ["Exams/a/midterm.qmd"])

    def test_directory_readme_is_not_an_assessment(self):
        self.assertEqual(chk.missing_report(["Homework/README.md"]), [])

    def test_unrelated_change_passes(self):
        self.assertEqual(chk.missing_report(["CLAUDE.md", "tools/a.py"]), [])


if __name__ == "__main__":
    unittest.main()
