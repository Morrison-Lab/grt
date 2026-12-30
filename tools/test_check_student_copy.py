#!/usr/bin/env python3
"""Self-test for check_student_copy.py: python3 tools/test_check_student_copy.py"""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import check_student_copy as check


class MisplacedAssessments(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def misplaced(self, name):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
        found = check.misplaced_sources(self.root, check.ASSESSMENT_FOLDERS)
        return [path.as_posix() for path in found]

    def test_document_in_an_offering_is_in_place(self):
        self.assertEqual(self.misplaced("Exams/2026-fall-x/final.qmd"), [])

    def test_document_beside_the_offerings_is_misplaced(self):
        self.assertEqual(self.misplaced("Exams/final.qmd"), ["Exams/final.qmd"])

    def test_document_below_an_offering_is_misplaced(self):
        name = "Labs/2026-fall-x/lab1/lab1.qmd"
        self.assertEqual(self.misplaced(name), [name])

    def test_included_part_is_not_an_assessment(self):
        self.assertEqual(self.misplaced("Exams/_intro.qmd"), [])
        self.assertEqual(self.misplaced("Labs/2026-fall-x/parts/_a.qmd"), [])

    def test_underscore_on_a_directory_does_not_exempt_its_files(self):
        name = "Labs/2026-fall-x/_parts/a.qmd"
        self.assertEqual(self.misplaced(name), [name])

    def test_other_folders_are_not_assessments(self):
        self.assertEqual(self.misplaced("Surveys/start.qmd"), [])

    def test_check_fails_and_names_the_file(self):
        self.misplaced("Handouts/sheet.qmd")
        printed = io.StringIO()
        with mock.patch.object(check, "ROOT", self.root):
            with contextlib.redirect_stdout(printed):
                self.assertEqual(check.main(), 1)
        # One error line: the check stops at this file, not at a later failure.
        self.assertEqual(printed.getvalue().count("::error::"), 1)
        self.assertIn("::error::Handouts/sheet.qmd: ", printed.getvalue())


class UnlistedAssessment(unittest.TestCase):
    def test_check_fails_and_names_the_render_list(self):
        printed = io.StringIO()
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            source = root / "Handouts" / "2026-fall-x" / "sheet.qmd"
            source.parent.mkdir(parents=True)
            source.write_text("Question\n", encoding="utf-8")
            with (
                mock.patch.object(check, "ROOT", root),
                mock.patch.object(check, "OUTPUT", root / "_output"),
                mock.patch.object(check, "SOURCES", [source]),
                mock.patch.object(check, "parse", return_value={"blocks": []}),
                mock.patch.object(check, "FRAGMENTS", []),
                contextlib.redirect_stdout(printed),
            ):
                self.assertEqual(check.main(), 1)
        self.assertIn(
            "is Handouts/2026-fall-x/sheet.qmd in the render list", printed.getvalue()
        )


if __name__ == "__main__":
    unittest.main()
