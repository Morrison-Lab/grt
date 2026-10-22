#!/usr/bin/env bash
# Offline cases for tools/pages_guard.sh. CI runs this before any render.
set -uo pipefail

guard="$(dirname "$0")/pages_guard.sh"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
failures=0

# expect <name> <exit> <stdout-needle> <status> <json> <action>
# An empty needle asserts stdout is empty.
expect() {
  local name=$1 want_exit=$2 needle=$3 status=$4 json=$5 action=$6
  printf '%s' "$json" > "$tmp/r.json"
  local out rc
  out=$(bash "$guard" "$status" "$tmp/r.json" "$action" 2> "$tmp/err")
  rc=$?
  if [ "$rc" -ne "$want_exit" ]; then
    echo "FAIL $name: exit $rc, wanted $want_exit ($(cat "$tmp/err"))"
    failures=$((failures + 1))
  elif [ -z "$needle" ] && [ -n "$out" ]; then
    echo "FAIL $name: wanted no output, got: $out"
    failures=$((failures + 1))
  elif [ -n "$needle" ] && ! grep -qxF "$needle" <<< "$out"; then
    echo "FAIL $name: output lacks '$needle': $out"
    failures=$((failures + 1))
  else
    echo "ok   $name"
  fi
}

private='{"public": false, "html_url": "https://abc123.pages.github.io/"}'
public='{"public": true, "html_url": "https://morrison-lab.github.io/example-repo/"}'
unset_vis='{"html_url": "https://morrison-lab.github.io/example-repo/"}'

expect "private site deploys" 0 "deploy=true" 200 "$private" deploy
expect "private site base url has no scheme or slash" 0 "base-url=abc123.pages.github.io" 200 "$private" deploy
expect "project-path url keeps its path" 0 "base-url=morrison-lab.github.io/example-repo" 200 '{"public": false, "html_url": "https://morrison-lab.github.io/example-repo/"}' deploy
expect "public site refuses a deploy" 1 "" 200 "$public" deploy
expect "missing visibility refuses a deploy" 1 "" 200 "$unset_vis" deploy
expect "string \"false\" is not false" 1 "" 200 '{"public": "false", "html_url": "https://x.pages.github.io/"}' deploy
expect "pages off skips without failing" 0 "deploy=false" 404 '{"message": "Not Found"}' deploy
expect "unreadable settings refuse" 1 "" 403 '{"message": "Resource not accessible"}' deploy
expect "public site still removes a preview" 0 "deploy=true" 200 "$public" remove
expect "pages off skips a removal" 0 "deploy=false" 404 '{"message": "Not Found"}' remove
expect "no site url refuses" 1 "" 200 '{"public": false}' deploy
expect "unknown action refuses" 2 "" 200 "$private" publish

if [ "$failures" -ne 0 ]; then
  echo "$failures case(s) failed"
  exit 1
fi
echo "all cases passed"
