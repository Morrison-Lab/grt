#!/usr/bin/env python3
"""Flag a PR that changes an assessment but adds no test report.

CLAUDE.md, "Conventions", requires two reports:

- A PR that adds or changes a homework, exam, quiz or lab, or an `exercises/`
  question, re-runs the simulated student test on the changed items and adds
  its report under `reports/student-test/`.
- A PR that adds or changes an exam also records a timed TA pilot of it
  under `reports/ta-pilot/`, or names the pilot report that already
  covers it.

A report is any file under its folder other than the README that describes the
method.

Usage: check_student_test_report.py [--base REF] [--fail]
Prints a GitHub Actions warning per missing report and exits 0, or exits 1
with --fail.
"""

import argparse
import subprocess
import sys


class ReportCheck:
    """Which changed assessments lack the report that must accompany them."""

    README = "README.md"
    STUDENT_TEST = {
        "sources": ("Handouts/", "Homework/", "Exams/", "Quizzes/", "Labs/", "exercises/"),
        "reports": "reports/student-test/",
        "title": "No student-test report",
        "ask": "Re-run the student test on the changed items and link the report",
    }
    TA_PILOT = {
        "sources": ("Exams/",),
        "reports": "reports/ta-pilot/",
        "title": "No TA-pilot report",
        "ask": (
            "Have a TA take the exam under its time limit with the note sheet and "
            "record it as reports/ta-pilot/README.md describes, or name the pilot "
            "report that already covers this change in the PR description"
        ),
    }
    RULES = (STUDENT_TEST, TA_PILOT)

    @classmethod
    def is_source(cls, path, rule):
        """True for a changed file that is assessment content under `rule`."""
        return path.startswith(rule["sources"]) and not path.endswith(cls.README)

    @classmethod
    def is_report(cls, path, rule):
        """True for a changed file that is a report under `rule`."""
        return path.startswith(rule["reports"]) and path != rule["reports"] + cls.README

    @classmethod
    def missing(cls, changed, rule):
        """Return the changed sources of `rule` when no report accompanies them."""
        sources = [p for p in changed if cls.is_source(p, rule)]
        if sources and not any(cls.is_report(p, rule) for p in changed):
            return sources
        return []

    @staticmethod
    def changed_files(base):
        """List files changed on this branch relative to `base`."""
        out = subprocess.run(
            ["git", "diff", "--name-only", f"{base}...HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        return [line for line in out.splitlines() if line]

    @classmethod
    def warnings(cls, changed):
        """Return one GitHub Actions warning per rule with a missing report."""
        found = []
        for rule in cls.RULES:
            flagged = cls.missing(changed, rule)
            if flagged:
                found.append(
                    f"::warning title={rule['title']}::This PR changes "
                    f"{', '.join(flagged)} but adds nothing under "
                    f"{rule['reports']}. {rule['ask']} (CLAUDE.md, Conventions)."
                )
        return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="origin/main")
    parser.add_argument("--fail", action="store_true")
    args = parser.parse_args()

    found = ReportCheck.warnings(ReportCheck.changed_files(args.base))
    if not found:
        print("reports: no assessment changed without its test reports")
        return 0
    for line in found:
        print(line)
    return 1 if args.fail else 0


if __name__ == "__main__":
    sys.exit(main())
