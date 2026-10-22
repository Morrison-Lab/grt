# Student-agent clarity tests

A "student" agent attempts an assessment from its student-facing text alone; a separate grader compares the answers with the key.
It finds wording that a capable student could misread, and keys that are wrong.
Instructor-only: never copy anything here into the notes repository or another student-facing repository (the answers and keys are quoted).

## When to run it

Whenever a PR adds or changes a homework, exam, quiz or lab, or a question in `exercises/` that one of them includes (Ezra, 2026-10-12).
Re-test the changed items only; link the report folder in the PR description.

## Method

1. **Render the student copy unmodified.**
   `quarto render <item>.qmd --to gfm` with the default `assign` profile.
   Do not post-process it: the pilot's link-stripping regex deleted brackets inside inline math and produced a false finding.
   For a `solution` profile render, use `--profile solution`; that file is for the grader only.
2. **Isolate the student.**
   The student agent gets the rendered text, in a fresh scratch directory, plus any data file the item gives students.
   It gets no clone of this repository, no project files, no memory, and is told not to search for this course's solutions or read other files.
   A subagent's tools cannot be technically blocked, so state the rule in its prompt and ask it to report its tool use.
3. **Give the tools the item allows, no more.**
   - Homework: code execution, the internet and the course notes site.
   - Exam or quiz: exactly what its instructions allow.
     If it allows a note sheet, give the rendered note sheet.
     If it allows a calculator, say so; the student otherwise does arithmetic by hand, and the report must record that.
     If it allows nothing, give the paper only and no tools.
   - Record the tools each item allowed in the report.
4. **The student flags every doubt.**
   Where a question is ambiguous or seems to lack information, it states the reading it chose and carries on, and it ends with a "Confusions" list.
5. **A separate grader agent grades.**
   It sees the student copy, the student's answers and the key.
   It scores each part, and classifies every discrepancy and confusion as one of `STUDENT_ERROR`, `AMBIGUOUS_WORDING`, `MISSING_INFORMATION`, `SOLUTION_ERROR` or `ACCEPTABLE_ALTERNATIVE`, each with a suggested rewording or key fix.
   It also flags guessable questions, over-hinted ones, heavy arithmetic and time fit, and re-runs any computation it relies on.
6. **Write the report** in `reports/student-test/<date>-<topic>/`: a README with the table of items, scores and tools allowed, plus the grader reports and student answers.
7. **Never use** `Student_Work` folders, past exams you did not write, or any student record.
   Skip any item whose text is such material.
8. Check that a finding is real before acting on it; a grader can report an artifact of the test itself.

Fixing the wording in an assessment is a separate PR per item.
