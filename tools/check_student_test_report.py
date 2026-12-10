#!/usr/bin/env python3
"""Flag a PR that changes an assessment but adds no student-test report.

CLAUDE.md, "Conventions", requires a PR that adds or changes a homework, exam,
quiz or lab, or an `exercises/` question, to re-run the student test on the
changed items and link the report. A report is a file under
`reports/student-test/` (other than the README that describes the method).

Usage: check_student_test_report.py [--base REF] [--fail]
Prints a GitHub Actions warning and exits 0, or exits 1 with --fail.
"""

import argparse
import subprocess
import sys

ASSESSMENT_DIRS = ("Handouts/", "Homework/", "Exams/", "Quizzes/", "Labs/", "exercises/")
REPORT_DIR = "reports/student-test/"
# Directory READMEs describe a folder; they are not assessments.
README = "README.md"


def is_assessment(path):
    """True for a changed file that is assessment content."""
    return path.startswith(ASSESSMENT_DIRS) and not path.endswith(README)


def is_report(path):
    """True for a changed file that is a student-test report."""
    return path.startswith(REPORT_DIR) and path != REPORT_DIR + README


def missing_report(changed):
    """Return the assessment files changed when no report accompanies them."""
    assessments = [p for p in changed if is_assessment(p)]
    if assessments and not any(is_report(p) for p in changed):
        return assessments
    return []


def changed_files(base):
    """List files changed on this branch relative to `base`."""
    out = subprocess.run(
        ["git", "diff", "--name-only", f"{base}...HEAD"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return [line for line in out.splitlines() if line]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="origin/main")
    parser.add_argument("--fail", action="store_true")
    args = parser.parse_args()

    flagged = missing_report(changed_files(args.base))
    if not flagged:
        print("student-test: no assessment changed without a report")
        return 0
    listing = ", ".join(flagged)
    print(
        "::warning title=No student-test report::This PR changes "
        f"assessment files ({listing}) but adds nothing under "
        f"{REPORT_DIR}. Re-run the student test on the changed items and "
        "link the report (CLAUDE.md, Conventions)."
    )
    return 1 if args.fail else 0


if __name__ == "__main__":
    sys.exit(main())
