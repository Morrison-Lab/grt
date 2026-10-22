"""Set each tracked source file's modification time to its last commit time.

Quarto's `date: last-modified` reads a file's modification time, and a fresh
checkout (every CI render) stamps every file with the checkout time, so
without this each page would claim it changed on the day the site was built.
Run as a Quarto `pre-render` script. Files with uncommitted changes keep
their own time, so a local render still shows today's date for them.

A document's content mostly lives in the `exercises/` fragments it includes,
so a second pass raises each document's time to the newest time among the
document and every tracked `.qmd` file it includes, directly or through other
includes. A file outside the repository's own history (the `latex-macros`
submodule, say) has no commit date here, only its checkout time, so it is
skipped rather than allowed to date every page the day the site was built.
"""

import os
import re
import subprocess
import sys

WARNED = set()
INCLUDE = re.compile(r"\{\{<\s*include\s+[\"']?([^\s\"']+)[\"']?\s*>\}\}")


def git(*args):
    return subprocess.run(
        ["git", *args], capture_output=True, text=True, check=True
    ).stdout


def warn(message):
    print(f"set-mtimes-from-git: {message}", file=sys.stderr)


def unshallow():
    if git("rev-parse", "--is-shallow-repository").strip() != "true":
        return
    try:
        git("fetch", "--quiet", "--unshallow")
    except subprocess.CalledProcessError as err:
        warn(
            "shallow clone and `git fetch --unshallow` failed, so dates are "
            f"the newest fetched commit's: {err.stderr.strip()}"
        )


def last_commit_times():
    times = {}
    stamp = None
    log = git("log", "--format=%x00%ct", "--name-only", "--no-renames", "HEAD")
    for line in log.splitlines():
        if line.startswith("\0"):
            stamp = int(line[1:])
        elif line and line not in times:
            times[line] = stamp
    return times


def included_files(path, document_dir, seen, tracked):
    """Tracked files that `path` includes, recursively, as repo-relative paths.

    Quarto resolves a relative include against the document being rendered, and
    a leading slash against the project root. An include that is not a tracked
    file is skipped, with a warning when it does not exist at all.
    """
    with open(path, encoding="utf-8") as source:
        targets = INCLUDE.findall(source.read())
    found = []
    for target in targets:
        base = "." if target.startswith("/") else document_dir
        resolved = os.path.normpath(os.path.join(base, target.lstrip("/")))
        if resolved in seen:
            continue
        if resolved not in tracked:
            if not os.path.exists(resolved) and resolved not in WARNED:
                WARNED.add(resolved)
                warn(f"{path} includes {resolved}, which does not exist")
            continue
        seen.add(resolved)
        found.append(resolved)
        found.extend(included_files(resolved, document_dir, seen, tracked))
    return found


def raise_to_includes(tracked):
    """Raise each document's time to the newest of it and its includes."""
    raised = 0
    tracked = set(tracked)
    own = {path: os.stat(path).st_mtime for path in tracked if os.path.exists(path)}
    for path in own:
        document_dir = os.path.dirname(path) or "."
        newest = max(
            [own[path]]
            + [
                own[inc]
                for inc in included_files(path, document_dir, {path}, set(own))
            ]
        )
        if newest > own[path]:
            os.utime(path, (newest, newest))
            raised += 1
    return raised


def main():
    try:
        git("rev-parse", "--git-dir")
    except (subprocess.CalledProcessError, FileNotFoundError):
        warn("not a git checkout; leaving modification times alone")
        return
    root = git("rev-parse", "--show-toplevel").strip()
    os.chdir(root)
    unshallow()
    dirty = {
        line[3:]
        for line in git("status", "--porcelain", "--no-renames").splitlines()
    }
    times = last_commit_times()
    tracked = git("ls-files", "*.qmd").splitlines()
    set_count = 0
    for path in tracked:
        if path in dirty or path not in times or not os.path.exists(path):
            continue
        os.utime(path, (times[path], times[path]))
        set_count += 1
    raised = raise_to_includes(tracked)
    print(
        f"set-mtimes-from-git: set {set_count} of {len(tracked)} .qmd file(s); "
        f"raised {raised} to the newest of their includes"
    )


if __name__ == "__main__":
    main()
