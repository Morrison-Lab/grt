#!/usr/bin/env python3
"""Check that the student copy of each assessment carries no solutions.

Assessments keep each answer beside its question,
in a `.sol` div that the coatless-quarto/assign filter shows only under the
`solution` profile (see CLAUDE.md, "Conventions"). This script is the check
that replaces the old guarantee of keeping answers in separate files.

Run it after two renders from the repository root:

    quarto render                               # bare render: the default profile
    quarto render --profile solution
    python3 tools/check_student_copy.py

Pass --fragments after also rendering each question on its own, the way an
editor's Render button does:

    for f in exercises/*/_exr-*.qmd; do quarto render "$f" --to html; done
    python3 tools/check_student_copy.py --fragments

The bare render matters. If the default profile ever stopped being `assign`,
it would write to _output/solution/ instead, _output/assign/ would be
missing, and this check fails.

It reads every source document with Quarto's own Pandoc (`quarto pandoc`),
after following {{< include >}} shortcodes, so it finds a `.sol` div however
it is spelled. For each one it checks, in both directions:

- the student copy has no solution callouts and no bare `.sol` divs, and
- the answer key has exactly one callout per `.sol` div in the source, and
- the student HTML carries no instructor HTML comment (the Lua filter
  tools/drop-html-comments.lua removes them; Quarto's own layout comments stay).

The second half is the negative control: without it, a filter that dropped
solutions everywhere, or a render that never ran, would pass the first half.

It also refuses a source div classed `.solution`, `.answer` or the like. The
assign filter passes such a div through untouched, so an answer written in one
would reach every render and the student file with nothing else noticing.

The .qmd files students are given are written and checked by
Morrison-Lab/gha's student-qmd action, which CI runs after this script
(see .github/workflows/check-student-copy.yml).

A question rendered on its own sits outside the project's render list, so
the project's filter does not run on it. Each fragment therefore names the
filter in its own front matter, and this script checks that it does. With
--fragments it also checks each fragment's own HTML for a solution.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "_output"
ASSESSMENT_FOLDERS = ("Handouts", "Homework", "Quizzes", "Exams", "Labs")
# Graded documents draw on the exercises/ bank, so a repository with one of
# these must have fragments and at least one .sol div. A lab or handout may
# carry neither (its key can be a separate file), so Labs/ and Handouts/
# alone get the render and misnamed-div checks only.
GRADED_FOLDERS = ("Homework", "Quizzes", "Exams")
SOURCES = [
    path
    for folder in ASSESSMENT_FOLDERS
    for path in sorted((ROOT / folder).glob("*/[!_]*.qmd"))
]


def misplaced_sources(root: Path) -> list[Path]:
    """Documents that no other check here would look at.

    An assessment lives at <folder>/<offering>/<name>.qmd, and SOURCES reads
    only that depth. A document elsewhere, such as Exams/final.qmd, would
    render with its answers and pass unnoticed (grt#22). An underscore at the
    start of a file or directory name marks a draft or an include, which
    Quarto's website render skips.
    """
    documents = [
        path.relative_to(root)
        for folder in ASSESSMENT_FOLDERS
        for path in sorted((root / folder).rglob("*.qmd"))
    ]
    return [
        path
        for path in documents
        if len(path.parts) != 3
        and not any(part.startswith("_") for part in path.parts)
    ]


INCLUDE = re.compile(r"^\s*\{\{<\s*include\s+(\S+)\s*>\}\}\s*$")
FRAGMENTS = sorted((ROOT / "exercises").glob("*/_exr-*.qmd"))
FRAGMENT_FILTER = "../../_extensions/coatless-quarto/assign/assign.lua"
SOL_CALLOUT = re.compile(r'class="callout callout-style-[a-z]+ callout-solution\b')
# An unfiltered `.sol` div renders as a plain <div class="sol">.
# Quarto's own layout comments, such as <!-- /main -->, are one lowercase word.
# Any other comment in the student HTML is an instructor note.
HTML_COMMENT = re.compile(r"<!--(.*?)-->", re.DOTALL)
LAYOUT_COMMENT = re.compile(r"\s*/?[a-z][a-z-]*\s*")
SOL_PLAIN = re.compile(r'class="(?:[^"]*\s)?sol(?:\s[^"]*)?"')


def front_matter_end(lines: list[str]) -> int:
    """Index of the line closing the leading YAML front matter, or 0 if none.

    As in YAML, only an unindented `---` or `...` ends it: an indented `---`
    is text inside a multi-line value.
    """
    if lines and lines[0].rstrip() == "---":
        for i, line in enumerate(lines[1:], start=1):
            if line.rstrip() in ("---", "..."):
                return i
    return 0


def strip_front_matter(lines: list[str]) -> list[str]:
    """Drop a leading YAML front matter block, as Quarto does for an include."""
    end = front_matter_end(lines)
    return lines[end + 1 :] if end else lines


def resolve_include(target: str, doc: Path) -> Path:
    """Where Quarto finds an include when rendering `doc`.

    As in Quarto, a path starting with `/` is relative to the project root,
    and any other path to the directory of the document being rendered,
    even for an include inside an included file (_macros.qmd relies on both).
    """
    if target.startswith("/"):
        return (ROOT / target.lstrip("/")).resolve()
    return (doc.parent / target).resolve()


def expand(path: Path, seen: tuple[Path, ...] = ()) -> list[str]:
    """Return the lines of `path` with include shortcodes expanded."""
    if path in seen:
        raise SystemExit(f"include cycle: {' -> '.join(map(str, seen + (path,)))}")
    lines = path.read_text(encoding="utf-8").splitlines()
    if seen:
        lines = strip_front_matter(lines)
    doc = seen[0] if seen else path
    out = []
    for line in lines:
        m = INCLUDE.match(line)
        if m:
            out.extend(expand(resolve_include(m.group(1), doc), seen + (path,)))
        else:
            out.append(line)
    return out


def pandoc(text: str, *args: str) -> str:
    """Run Quarto's bundled Pandoc on `text` and return its output."""
    quarto = shutil.which("quarto")
    if quarto is None:
        raise SystemExit("quarto is not on PATH; this check reads documents with its Pandoc")
    result = subprocess.run(
        [quarto, "pandoc", *args], input=text, capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        raise SystemExit(f"pandoc {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def parse(text: str) -> dict:
    """Parse Markdown into Pandoc's JSON AST."""
    return json.loads(pandoc(text, "-f", "markdown", "-t", "json"))


def is_type(node: object, *types: str) -> bool:
    return isinstance(node, dict) and node.get("t") in types


# Div classes that look like an answer but are not `.sol`. The assign filter
# passes such a div through untouched, so its text reaches every render and the
# student file, and nothing else here would notice.
MISNAMED_ANSWER = {"solution", "solutions", "soln", "answer", "answers", "ans", "answer-key", "key"}


def misnamed_answer_div(node: object) -> bool:
    return is_type(node, "Div") and "sol" not in node["c"][0][1] and bool(
        MISNAMED_ANSWER & set(node["c"][0][1])
    )


def sol_div(node: object) -> bool:
    return is_type(node, "Div") and "sol" in node["c"][0][1]


def find(node: object, test) -> list:
    """Every node in `node` for which `test` holds, including nested ones."""
    found = []
    if test(node):
        found.append(node)
    if isinstance(node, dict):
        for value in node.values():
            found.extend(find(value, test))
    elif isinstance(node, list):
        for item in node:
            found.extend(find(item, test))
    return found


def front_matter(path: Path) -> list[str]:
    """Return the lines of `path`'s YAML front matter, or [] if it has none."""
    lines = path.read_text(encoding="utf-8").splitlines()
    return lines[1 : front_matter_end(lines)]


def check_fragments(render_check: bool) -> list[str]:
    """Check that every fragment hides its answer when rendered on its own."""
    failures = []
    if not FRAGMENTS:
        return ["no exercise fragments found under exercises/"]
    for frag in FRAGMENTS:
        rel = frag.relative_to(ROOT)
        fm = front_matter(frag)
        # Any YAML spelling of the list: block (- path) or flow ([path]).
        names_filter = any(line.lstrip().startswith("filters:") for line in fm) and any(
            FRAGMENT_FILTER in line and not line.lstrip().startswith("#") for line in fm
        )
        if not names_filter:
            failures.append(
                f"{rel}: front matter does not name {FRAGMENT_FILTER} as a filter, "
                "so rendering it on its own shows the answer"
            )
        if not render_check:
            continue
        html = frag.with_suffix(".html")
        if not html.is_file():
            failures.append(f"{html.relative_to(ROOT)} is missing; was it rendered?")
            continue
        text = html.read_text(encoding="utf-8")
        if SOL_CALLOUT.search(text) or SOL_PLAIN.search(text):
            failures.append(f"{html.relative_to(ROOT)}: rendered on its own, shows a solution")
    print(
        f"Checked {len(FRAGMENTS)} fragment(s)"
        + (" and their standalone renders." if render_check else "' front matter.")
    )
    return failures


def is_empty_repo() -> bool:
    """True when no `.qmd` file exists yet under an assessment folder or `exercises/`.

    A misspelled folder or a source in the wrong place still has a `.qmd`,
    so it is not empty and the missing-sources error below still fires.
    """
    return not any(
        any(ROOT.glob(f"{folder}/**/*.qmd"))
        for folder in (*ASSESSMENT_FOLDERS, "exercises")
    )


def unrendered(output: Path, source: Path) -> str:
    """The message for a render that is missing, most often an unlisted source."""
    return (
        f"{output.relative_to(ROOT)} is missing; "
        f"is {source} in the render list of _quarto.yml?"
    )


def main() -> int:
    render_check = "--fragments" in sys.argv[1:]
    if is_empty_repo():
        print("No assessments or exercises yet, so there is nothing to check.")
        return 0
    misplaced = misplaced_sources(ROOT)
    for path in misplaced:
        print(
            f"::error::{path}: an assessment goes in <folder>/<offering>/, the only "
            "place this check reads. Move it there, or start its name with an "
            "underscore while it is a draft"
        )
    if misplaced:
        return 1
    if not SOURCES:
        folders = ", ".join(f"{folder}/" for folder in ASSESSMENT_FOLDERS)
        print(f"::error::no assessment sources found under {folders}")
        return 1
    graded = any(src.relative_to(ROOT).parts[0] in GRADED_FOLDERS for src in SOURCES)
    failures = check_fragments(render_check) if graded or FRAGMENTS else []
    sources = {src: parse("\n".join(expand(src))) for src in SOURCES}
    checked_solutions = 0
    for src, source in sources.items():
        rel = src.relative_to(ROOT)
        for div in find(source["blocks"], misnamed_answer_div):
            failures.append(
                f"{rel}: a div classed {' '.join('.' + c for c in div['c'][0][1])}, which the "
                "assign filter does not hide; an answer goes in a .sol div"
            )
        expected = len(find(source["blocks"], sol_div))
        for profile, want in (("assign", 0), ("solution", expected)):
            html = OUTPUT / profile / rel.with_suffix(".html")
            if not html.is_file():
                failures.append(unrendered(html, rel))
                continue
            text = html.read_text(encoding="utf-8")
            got = len(SOL_CALLOUT.findall(text))
            if profile == "assign" and SOL_PLAIN.search(text):
                failures.append(
                    f"{html.relative_to(ROOT)}: contains an unfiltered .sol div"
                )
            if profile == "assign":
                notes = [
                    c.strip()
                    for c in HTML_COMMENT.findall(text)
                    if not LAYOUT_COMMENT.fullmatch(c)
                ]
                if notes:
                    failures.append(
                        f"{html.relative_to(ROOT)}: {len(notes)} instructor HTML comment(s) "
                        f"in the student copy, first: {notes[0][:60]!r}"
                    )
            if got != want:
                failures.append(
                    f"{html.relative_to(ROOT)}: {got} solution callout(s), expected {want}"
                )
            pdf = OUTPUT / profile / rel.with_suffix(".pdf")
            if not pdf.is_file():
                failures.append(unrendered(pdf, rel))
            elif pdf.stat().st_size == 0:
                failures.append(f"{pdf.relative_to(ROOT)} is empty")
            else:
                pdftotext = shutil.which("pdftotext")
                if pdftotext is None:
                    failures.append(
                        f"pdftotext is not on PATH; cannot verify {pdf.relative_to(ROOT)}"
                    )
                else:
                    proc = subprocess.run(
                        [pdftotext, str(pdf), "-"],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    if proc.returncode != 0:
                        failures.append(
                            f"pdftotext {pdf.relative_to(ROOT)} failed: {proc.stderr.strip()}"
                        )
                    else:
                        pdf_sols = len(
                            re.findall(r"(?:^|\x0c)Solution\n", proc.stdout, re.MULTILINE)
                        )
                        if pdf_sols != want:
                            failures.append(
                                f"{pdf.relative_to(ROOT)}: {pdf_sols} solution heading(s), expected {want}"
                            )
        checked_solutions += expected
        print(f"{rel}: {expected} .sol div(s)")
    if checked_solutions == 0 and graded:
        failures.append("no .sol divs found in any source, so nothing was checked")
    for failure in failures:
        print(f"::error::{failure}")
    if failures:
        return 1
    print(
        f"Checked {len(SOURCES)} document(s) and {checked_solutions} solution(s): "
        "none in the student copy, all in the answer key."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
