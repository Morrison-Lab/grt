# Branch rulesets

Each JSON file here is a GitHub branch ruleset.
Apply them to a new repo (after creating it from the template) with:

```sh
.github/scripts/apply-rulesets.sh                 # current repo
.github/scripts/apply-rulesets.sh owner/repo      # explicit target
```

The script is idempotent:
re-running it updates a ruleset in place when one with the same `name` already exists, rather than creating a duplicate.
A ruleset named `protect-default-branch` (the shared base ruleset) counts as the same one.
Updating it in place renames it to the example's `name`.

Requirements:

- `gh` CLI authenticated as a repo admin (org or user).
  Branch rulesets require admin scope to create.
- `jq` available on PATH.

## What's enforced (`main.json`)

`main.json` is a copy of the shared [`base.json`](https://github.com/Morrison-Lab/ai-config/blob/main/examples/branch-rulesets/base.json) from `Morrison-Lab/ai-config`, with its `name` set to `main` instead of `protect-default-branch`.
It applies to the default branch:

- **Required PR before merging**: no direct pushes to the default branch.
- **No force-pushes, no branch deletion**, for everyone including admins (no bypass actors).
- **No mandatory approval** (`required_approving_review_count: 0`), so merges by an owner's merge word still work.
- **No required status checks** and no Copilot review rule.
  Add a `required_status_checks` rule by hand only after reading the exact check-run names from a merged PR's Checks API.

## Editing the ruleset

Edit `main.json` here, then run `apply-rulesets.sh` to push the change to the live repo.
Or edit in the GitHub UI (Settings, Rules, Rulesets) and re-export:

```sh
gh api repos/OWNER/REPO/rulesets --jq '[.[] | {name, id}]'   # find the ruleset ID
gh api repos/OWNER/REPO/rulesets/RULESET_ID \
  | jq 'del(.id, .node_id, .source, .source_type, .created_at, .updated_at, ._links, .current_user_can_bypass)' \
  > .github/rulesets/main.json
```
