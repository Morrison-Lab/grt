# COURSE_NAME grading repository

Instructor-facing materials for **COURSE_NAME** (COURSE_CODE).

**A grading repository made from this template is private and stays private.**
It holds assessment material and solutions.

This is the grading-repository template, `Morrison-Lab/grt`.
It is the layout of a working course grading repository with the course content taken out.
The template itself is public, because it holds no course content.
Every grading repository made from it holds answers, so it must be private.
Create a course's grading repository from it with
`gh repo create Morrison-Lab/<name> --template Morrison-Lab/grt --private`,
then do the first steps below.

## The three-repository split

| Repository | Holds |
| --- | --- |
| This one (`<name>g`) | Assignments, exams, solutions, answer keys |
| NOTES_REPO | The student-facing course notes website |
| ARCHIVE_REPO | Copyrighted material, large files, past offerings, and anything fitting neither of the others |

The dividing line between this repository and the notes repository is the answer, not the audience.
Anything that reveals an answer to something being graded belongs here, and must never be committed to the notes repository.
Handouts, homework and labs are things students read, and they still live here.

## First steps after creating a repository from this template

1. Replace the placeholders `COURSE_NAME`, `COURSE_CODE`, `NOTES_REPO` and `ARCHIVE_REPO` in `README.md`, `CLAUDE.md`, `DESCRIPTION`, `_quarto.yml`, `index.qmd`, `canvas.yml` and `CANVAS.md`.
2. Rename the `OFFERING` folder placeholders to `<year>-<term>-<instructor>` as you add the first offering (see Layout).
3. Add the course's notes repository as the `notes/` submodule if students' notes should be reachable from assessments:
   `git submodule add <url> notes`.
4. Set `canvas.yml` to the course's Canvas host and course ID (or delete `canvas.yml` and `CANVAS.md` for a course without Canvas).
5. Add the repository secrets the workflows use: `CLAUDE_CODE_OAUTH_TOKEN` (and optionally `ANTHROPIC_API_KEY`).
6. Run `renv::snapshot()` once R chunks exist, so `renv.lock` is created.

## Staying in step with the template

A repository made from this template keeps the files every course shares in step with it.
`.github/workflows/sync-from-template.yml` runs weekly and opens a PR in the child when one of its listed files has changed here ([grt#20](https://github.com/Morrison-Lab/grt/issues/20)).
Edit those files here, never in a child.
Files a course adapts, such as this README, `CLAUDE.md` and `_quarto.yml`, are not listed, so a change to one of them reaches a child only by hand.

## Layout

| Path | Contents |
| --- | --- |
| `Handouts/` | In-class handouts. Keep any answer key in a separate file. |
| `Homework/` | Homework assignments and their solutions. |
| `Labs/` | Lab materials and their solutions, in separate files. |
| `Quizzes/` | Quizzes and their answer keys. |
| `Exams/` | Midterm and final exams, and their answer keys. |
| `exercises/` | The question bank, with answers: one `<topic>/_exr-<slug>.qmd` fragment per question. See `exercises/README.md`. |
| `Surveys/` | Course surveys, as source text for forms built elsewhere. Response exports are student records and stay out. |
| `reports/` | Instructor-only reports, such as the simulated-student clarity tests under `reports/student-test/`. |
| `tools/` | Scripts the Quarto project and CI use: student-copy check, student-test report check, modification-time setter, math-macro expander, comment dropper, Pages guard. |
| `_extensions/` | Quarto extensions: `coatless-quarto/assign` (hides `.sol` answer divs in the student copy), `d-morrison/code-language-labels`, and the lab's `Morrison-Lab/callouty-theorem` (callouts and their shared palette), `Morrison-Lab/div-anchors` (hover anchors) and `Morrison-Lab/answer-space` (room to write in the student PDF). |
| `latex-macros/` | The lab's shared math macros ([`Morrison-Lab/macros`](https://github.com/Morrison-Lab/macros)), as a git submodule; `_macros.qmd` loads them. |
| `renv/` | The R environment bootstrap. `renv.lock` is created by the first `renv::snapshot()`. |
| `.github/` | Workflow callers for the lab's reusable workflows in [`Morrison-Lab/gha`](https://github.com/Morrison-Lab/gha), plus Dependabot and zizmor configuration. |
| `.claude/settings.json` | Denies Claude Code the `canvas-cli` commands that read student data. |

Each of the first five folders holds one subdirectory per offering, named `<year>-<term>-<instructor>`.
Past offerings go to the archive repository, not here.

## Student records

Never commit student records: rosters, grades, submissions, gradebook or survey response exports, Canvas exports.
They are FERPA education records, and the repository's secret and student-copy checks do not catch them.

## What the CI checks

| Workflow | Checks |
| --- | --- |
| `check-student-copy.yml` | Renders every assessment twice and fails if the student copy shows a `.sol` answer. |
| `check-student-test-report.yml` | Warns when a PR changes an assessment but adds no student-test report, or changes an exam but adds no TA-pilot report. |
| `check-new-line-breaks.yml`, `check-typos.yml`, `check-ai-tells.yml`, `check-junk-files.yml`, `check-secrets.yml`, `lint-workflows.yml` | The lab's standard prose, spelling, junk-file, secret and workflow checks. |
| `claude-review.yml`, `claude-bot.yml` | Automated PR review and the `@claude` agent. |

## The student-copy check passes on an empty repository

`check-student-copy.yml` passes with a note while there is no `.qmd` file under
`Homework/`, `Quizzes/`, `Exams/` or `exercises/`.
Once one exists, the check needs at least one assessment source,
at least one `.sol` answer div,
and at least one `exercises/<topic>/_exr-*.qmd` question.
List the first assignment in `_quarto.yml`.
`setup-renv` runs only once `renv.lock` exists,
so run `renv::snapshot()` before the first assessment with R chunks.
