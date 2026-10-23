# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository purpose

Instructor-facing materials for COURSE_NAME (COURSE_CODE): handouts, homework, labs, quizzes and exams, together with their solutions and answer keys.
The notes the course teaches from live in NOTES_REPO.

This is the grading part of a three-repository split (see `README.md`).
**Every repository of the split is private except possibly the notes repository; this one stays private.**
The dividing line between this repository and the notes repository is the answer, not the audience: anything that reveals an answer to something being graded belongs here, and must never be committed to the notes repository.

This repository holds the *current* offering's assessments and keys.
It is not an archive: other people's exercises and solutions and our own past versions belong in ARCHIVE_REPO.

## Structure

- `Handouts/` --- in-class handouts, distributed verbatim, so keep any answer key in a separate file.
- `Homework/` --- homework assignments and their solutions.
- `Labs/` --- lab materials and their solutions, in separate files.
- `Quizzes/` --- quizzes and their answer keys.
- `Exams/` --- exams and their answer keys.
- `exercises/` --- the question bank: one `<topic>/_exr-<slug>.qmd` fragment per question, each with its answer in a `.sol` div.
- `_quarto.yml`, `_quarto-assign.yml`, `_quarto-solution.yml`, `_extensions/` --- the Quarto project that renders the assessments as a website (`index.qmd` is its home page).
  Its render list is explicit, so it never touches the `notes/` submodule.
  A new assignment or exam goes in both the render list and the navbar.
- `Surveys/` --- course surveys, as source text for forms built elsewhere.
  Response exports are student records and stay out.
- `CANVAS.md`, `canvas.yml` --- the course's Canvas host and ID, and the homework sync configuration.
- `.claude/settings.json` --- denies Claude Code the `canvas-cli` commands that read student data.
- `latex-macros/` --- the [`Morrison-Lab/macros`](https://github.com/Morrison-Lab/macros) submodule of shared semantic math macros.
  It is public, so `git submodule update --init latex-macros` fetches it alone.
- `_macros.qmd` --- the one wrapper around `latex-macros/macros.qmd`.
  An assessment document that uses the macros includes it once, before its first math.
- `reports/` --- instructor-only reports, including the student-test reports.

## Student records are FERPA-protected

Never read, open, commit or send to any model: rosters, grades, submissions, gradebook exports, survey response exports, Canvas exports of student data, or student emails.
No LLM account used here is FERPA-approved.
When a task needs one of these, stop and hand that step to the instructor.

## Conventions

- **Theorem-type and exercise divs render as callouts in HTML**, as in `lds`, `rme` and `epi204`.
  `callouty-theorem` (vendored under `_extensions/Morrison-Lab/`) wraps each `#exr-`, `#def-`, `#exm-`, `#thm-` ... div in a callout,
  and `coatless-quarto/custom-callout` colors it; both are configured in `_quarto.yml`.
  `custom-callout` publishes no license, so `tools/install-extensions.py` fetches it at a pinned commit
  as the first `pre-render` step, and it is git-ignored.
  The PDF keeps Quarto's own headings.
  The `.sol` answer divs stay the assign filter's job.

- **Answer beside the question.**
  Each question is written once in `exercises/`, with its answer in a `.sol` div.
  The default Quarto profile is `assign`, which hides `.sol` divs, so a bare `quarto render` produces the student copy.
  `quarto render --profile solution` produces the answer key.
- **Student test.**
  A PR that adds or changes a homework, exam, quiz or lab, or an `exercises/` question they include, re-runs the student test on the changed items and links the report in the PR description.
  The method is in `reports/student-test/README.md`; `check-student-test-report.yml` warns when the report is missing.
- **Past offerings** go to ARCHIVE_REPO.
- **Do not commit inside the `notes/` submodule from here**: a commit made there goes to the notes repository, which students can read.
- Follow the cross-project rules in `AGENTS.md`.
