# Exercises

The question bank for the course's assessments. Each file is one
question, `<topic>/_exr-<slug>.qmd`: a `::: {#exr-<slug>}` div holding the
question, followed by a `::: {.sol}` div holding its answer.

The leading underscore keeps a fragment out of the project's render list.
Homework and exam documents include the fragments they use, so a question can
move from a homework to an exam without its answer drifting apart from it.

Each fragment starts with front matter naming the assign filter by path. A
fragment rendered on its own, say from an editor's Render button, is outside
the project, so without that front matter it would render with its answer
showing. With it, the answer stays hidden unless `--profile solution` is
given. Start every new fragment with this block;
`tools/check_student_copy.py` fails on one that lacks it:

```yaml
---
# Rendering this file on its own, outside the project, still runs the
# assign filter, so the answer stays hidden unless --profile solution is given.
filters:
  - ../../_extensions/coatless-quarto/assign/assign.lua
---
```

Write math with the lab's shared macros (`\E{}`, `\Var{}`, `\vx`, `\vbeta`,
`\Prf{}` and the rest, from the `latex-macros` submodule) wherever one names the
concept. A fragment that uses them also names the filter that expands them when
the fragment is rendered on its own, below the assign filter:

```yaml
  # Expands the shared math macros; an including document loads them itself.
  - ../../tools/expand-math-macros.lua
```

The document that includes the fragment must include `_macros.qmd` before
its first math (`CLAUDE.md`, "Structure").

When a question is swapped out of an assessment, keep its fragment in its topic
folder instead of deleting it, and leave nothing including it. A fragment
nothing includes is an outtake.

Everything here is answer material. Never copy a fragment into the notes
repository while it is a graded item.
