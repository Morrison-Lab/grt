# Canvas

This course's Canvas site. How to reach the Canvas API in general --- with a personal token, an admin
developer key, or the logged-in browser session, and how to install and guard `canvas-cli` --- is in
[`canvas/README.md` in `Morrison-Lab/teaching-tools`](https://github.com/Morrison-Lab/teaching-tools/blob/main/canvas/README.md).
This file holds only what is specific to
this institution and course.

## Institution

- Host: <https://CANVAS_HOST>
- Personal-token setup, once a token is available:
  `canvas auth token set <name> --url https://CANVAS_HOST` (stores it in the macOS keychain).

## The course

- COURSE_NAME: course ID `COURSE_ID`, so the API root is `https://CANVAS_HOST/api/v1/courses/COURSE_ID`.
  Fill in the ID and the date you checked it against `/api/v1/courses?enrollment_type=teacher`.

## Rules

- Confirm before any write to the live course: students see a change the moment it lands.
- Never pull FERPA-protected data from Canvas at all: no rosters, enrollments listing students,
  submissions, grades, quiz responses, analytics, or messages. The rule forbids reading them, not only
  committing them, so do not call the endpoints that return them. Work only with course content
  (pages, modules, assignments, announcements, files, calendar), and never pass a flag or parameter
  that adds student data (`--include students`) or scopes a request to one student (`--student-id`,
  `--user-id`).
- `.claude/settings.json` denies Claude Code the `canvas-cli` commands that read student data, and
  starting `canvas mcp`. Do not register that server with an MCP host (`canvas mcp claude enable`).
  The file is a backstop, not the rule: each entry matches a command only when it starts with that
  literal prefix, so a global flag placed before the subcommand is not caught, nor is the
  browser-session route, `canvas api`, or another agent.

## Syncing homework assignments

[`canvas.yml`](canvas.yml) and the `canvas:` key in each homework's front matter
drive [`canvas/sync_assignments.py`](https://github.com/Morrison-Lab/teaching-tools/blob/main/canvas/sync_assignments.py)
in `Morrison-Lab/teaching-tools`.
It creates or updates each homework's Canvas assignment and uploads the files listed under `attachments:`.

It runs on the instructor's Mac only. The token lives in the keychain as item `canvas-token`,
never in GitHub or a cloud environment.

1. Download the `student-copy` artifact of the latest green `check-student-copy` run on `main` into
   `_output/assign/` (`gh run download <run-id> -R <owner>/<repo> -n student-copy -D _output/assign`).
2. Dry run, which writes nothing:
   `uv run ../teaching-tools/canvas/sync_assignments.py canvas.yml`
3. Only after the instructor approves that dry run's output, add `--apply`.
