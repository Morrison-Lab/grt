#!/usr/bin/env python3
"""Self-test for set-mtimes-from-git.py: python3 tools/test_set_mtimes_from_git.py"""

import importlib.util
import os
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "set_mtimes", os.path.join(HERE, "set-mtimes-from-git.py")
)
mtimes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mtimes)

OLD, MID, NEW = 1_000_000_000, 1_100_000_000, 1_200_000_000


class RaiseToIncludes(unittest.TestCase):
    def setUp(self):
        self.start = os.getcwd()
        self.tmp = tempfile.TemporaryDirectory()
        os.chdir(self.tmp.name)
        os.makedirs("Homework")
        os.makedirs("exercises")

    def tearDown(self):
        os.chdir(self.start)
        self.tmp.cleanup()

    def write(self, path, text, stamp):
        with open(path, "w", encoding="utf-8") as out:
            out.write(text)
        os.utime(path, (stamp, stamp))

    def mtime(self, path):
        return int(os.stat(path).st_mtime)

    def test_document_takes_the_newest_direct_include(self):
        self.write("Homework/hw.qmd", "{{< include ../exercises/a.qmd >}}\n", OLD)
        self.write("exercises/a.qmd", "text\n", NEW)
        tracked = ["Homework/hw.qmd", "exercises/a.qmd"]
        self.assertEqual(mtimes.raise_to_includes(tracked), 1)
        self.assertEqual(self.mtime("Homework/hw.qmd"), NEW)

    def test_nested_include_counts(self):
        self.write("Homework/hw.qmd", "{{< include ../exercises/a.qmd >}}\n", OLD)
        self.write("exercises/a.qmd", "{{< include ../exercises/b.qmd >}}\n", MID)
        self.write("exercises/b.qmd", "text\n", NEW)
        tracked = ["Homework/hw.qmd", "exercises/a.qmd", "exercises/b.qmd"]
        mtimes.raise_to_includes(tracked)
        self.assertEqual(self.mtime("Homework/hw.qmd"), NEW)

    def test_leading_slash_is_the_project_root(self):
        self.write("Homework/hw.qmd", "{{< include /exercises/a.qmd >}}\n", OLD)
        self.write("exercises/a.qmd", "text\n", NEW)
        mtimes.raise_to_includes(["Homework/hw.qmd", "exercises/a.qmd"])
        self.assertEqual(self.mtime("Homework/hw.qmd"), NEW)

    def test_quoted_path_is_followed(self):
        self.write("Homework/hw.qmd", '{{< include "../exercises/a.qmd" >}}\n', OLD)
        self.write("exercises/a.qmd", "text\n", NEW)
        mtimes.raise_to_includes(["Homework/hw.qmd", "exercises/a.qmd"])
        self.assertEqual(self.mtime("Homework/hw.qmd"), NEW)

    def test_untracked_include_is_ignored(self):
        # A submodule file has only a checkout time, so it must not date the page.
        self.write("Homework/hw.qmd", "{{< include /macros.qmd >}}\n", OLD)
        self.write("macros.qmd", "text\n", NEW)
        self.assertEqual(mtimes.raise_to_includes(["Homework/hw.qmd"]), 0)
        self.assertEqual(self.mtime("Homework/hw.qmd"), OLD)

    def test_include_cycle_terminates(self):
        self.write("Homework/hw.qmd", "{{< include ../exercises/a.qmd >}}\n", OLD)
        self.write("exercises/a.qmd", "{{< include ../Homework/hw.qmd >}}\n", NEW)
        mtimes.raise_to_includes(["Homework/hw.qmd", "exercises/a.qmd"])
        self.assertEqual(self.mtime("Homework/hw.qmd"), NEW)

    def test_older_include_leaves_the_document_alone(self):
        self.write("Homework/hw.qmd", "{{< include ../exercises/a.qmd >}}\n", NEW)
        self.write("exercises/a.qmd", "text\n", OLD)
        tracked = ["Homework/hw.qmd", "exercises/a.qmd"]
        self.assertEqual(mtimes.raise_to_includes(tracked), 0)
        self.assertEqual(self.mtime("Homework/hw.qmd"), NEW)


if __name__ == "__main__":
    unittest.main()
