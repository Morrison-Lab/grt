"""Find the assessments that check_student_copy.py would not read."""

from __future__ import annotations

from pathlib import Path


def misplaced_sources(root: Path, folders: tuple[str, ...]) -> list[Path]:
    """Assessments in `folders` that are not at <folder>/<offering>/<name>.qmd.

    check_student_copy.py reads only that depth. A document elsewhere, such as
    Exams/final.qmd, could print its answers with nothing noticing (grt#22).
    An underscore at the start of a file name marks a part that other
    documents include, as in that script, not an assessment.
    """
    documents = [
        path.relative_to(root)
        for folder in folders
        for path in sorted((root / folder).rglob("[!_]*.qmd"))
    ]
    return [path for path in documents if len(path.parts) != 3]
