# TA pilot of each exam

The simulated student test (`reports/student-test/`) finds unclear wording, but it cannot tell whether a real person finishes the exam in the time allowed.
So before each midterm and the final is released, one TA takes it as a student would, and records what happened here.
The item-writing guidelines that [Haladyna, Downing, and Rodriguez (2002)](https://doi.org/10.1207/S15324818AME1503_5) review are about writing single items.
A timed pilot checks the whole exam.

`check-student-test-report.yml` warns when a PR changes a file under `Exams/` and adds nothing to this folder.
If a pilot already covers the change, name that report in the PR description instead.

## How to run a pilot

1. Render the student copy of the exam with `quarto render`, which uses the default `assign` profile.
   Print it.
2. Give the TA the printed exam and the exam's note sheet, and nothing else.
3. Time the TA under the exam's own limit.
   The TA writes the clock time at the start of each question.
4. The TA writes down every question they would have asked a proctor, word for word.
5. Grade the attempt against the answer key (`quarto render --profile solution`).
6. Copy the template below into `reports/ta-pilot/<date>-<exam>/README.md` and fill it in.
7. Fix the wording the pilot found before the exam is released, and record each fix in the same report.

A TA who took an earlier draft of the same exam should not pilot it again, since they have seen the questions.

## Template

```markdown
# TA pilot: <exam> (<date>)

- Exam source: `Exams/<offering>/<exam>.qmd` at commit <sha>
- Time limit: <minutes> minutes; TA finished in <minutes> minutes
- Note sheet: <name of the note sheet used>

| Question | Minutes | Score | Questions the TA would have asked |
| --- | --- | --- | --- |
| 1 | | | |

## Changes made after the pilot

- <question>: <what changed and why>
```

Record no student data here.
A pilot report holds only the TA's own attempt, with the TA's consent, and never names a student.
