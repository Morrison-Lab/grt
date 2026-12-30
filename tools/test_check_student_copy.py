#!/usr/bin/env python3
"""Self-test for check_student_copy.py: python3 tools/test_check_student_copy.py"""

import tempfile
import unittest
from pathlib import Path

from check_student_copy import misplaced_sources


class MisplacedSources(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def misplaced(self, name):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
        return [found.as_posix() for found in misplaced_sources(self.root)]

    def test_document_in_an_offering_is_in_place(self):
        self.assertEqual(self.misplaced("Exams/2026-fall-x/final.qmd"), [])

    def test_document_beside_the_offerings_is_misplaced(self):
        self.assertEqual(self.misplaced("Exams/final.qmd"), ["Exams/final.qmd"])

    def test_document_below_an_offering_is_misplaced(self):
        name = "Labs/2026-fall-x/lab1/lab1.qmd"
        self.assertEqual(self.misplaced(name), [name])

    def test_underscore_marks_a_draft(self):
        self.assertEqual(self.misplaced("Exams/_final.qmd"), [])
        self.assertEqual(self.misplaced("Labs/2026-fall-x/_parts/a.qmd"), [])

    def test_other_folders_are_not_assessments(self):
        self.assertEqual(self.misplaced("Surveys/start.qmd"), [])


if __name__ == "__main__":
    unittest.main()
