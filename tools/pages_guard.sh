#!/usr/bin/env bash
# Decides whether CI may write to the GitHub Pages site, from the response to
# GET /repos/{owner}/{repo}/pages.
#
#   tools/pages_guard.sh <http-status> <response-file> <deploy|remove>
#
# Prints `deploy=true|false` and, when true, `base-url=<host/path>` on stdout,
# in the key=value form $GITHUB_OUTPUT takes. Exits 1 when the site must not
# be written to.
#
# The site carries the answer keys, and the student copy of exams that have
# not been given yet, so it may only ever be a private Pages site: one that
# only people with read access to this repository can open. A private
# repository does not make its Pages site private; that is a separate setting
# (Settings > Pages > Visibility), so it is checked here on every deploy
# rather than trusted.
#
#   404          Pages is not enabled. Nothing is deployed, and the run stays
#                green, so a PR is not held up before Pages is set up.
#   200, private Deploy.
#   200, public  Refuse, and fail the run, so the refusal is seen.
#   anything     Refuse: a response that cannot be read is not evidence that
#     else       the site is private.
#
# Removing a closed PR's preview only takes content away, so a public site
# does not block it.
set -euo pipefail

if [ "$#" -ne 3 ]; then
  echo "usage: $0 <http-status> <response-file> <deploy|remove>" >&2
  exit 2
fi
status=$1
response=$2
action=$3

case "$action" in
  deploy | remove) ;;
  *)
    echo "::error::Unknown action '$action'; expected deploy or remove." >&2
    exit 2
    ;;
esac

if [ "$status" = 404 ]; then
  echo "::warning::GitHub Pages is not enabled for this repository, so nothing was published. To enable it, see README.md, \"Previews and the published site\"." >&2
  echo "deploy=false"
  exit 0
fi

if [ "$status" != 200 ]; then
  echo "::error::Could not read this repository's Pages settings (HTTP $status), so nothing was published." >&2
  exit 1
fi

# `.public == false` rather than reading the value out: jq's `//` treats
# false as missing, and a string "false" prints the same as the boolean. Only
# the boolean false allows a deploy.
private=$(jq -r '.public == false' "$response")
public=$(jq -c '.public' "$response")
if [ "$action" = deploy ] && [ "$private" != true ]; then
  echo "::error::The GitHub Pages site is not private (public=$public). It would publish answer keys and unreleased exams to anyone, so nothing was published. Set Settings > Pages > Visibility to Private." >&2
  exit 1
fi

url=$(jq -r '.html_url // empty' "$response")
if [ -z "$url" ]; then
  echo "::error::The Pages settings name no site URL, so nothing was published." >&2
  exit 1
fi
base=${url#https://}
base=${base%/}
echo "deploy=true"
echo "base-url=$base"
