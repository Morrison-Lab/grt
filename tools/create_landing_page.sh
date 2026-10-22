#!/bin/sh
# Writes the site's landing page, <site-dir>/index.html, linking to the two
# renders beside it: assign/ (the student copy) and solution/ (the answer
# key), and to the .qmd files students are given, in assign/student-qmd/.
# Ported from Morrison-Lab/epi204's .github/scripts/create-landing-page.sh,
# plus a noindex tag, since this site carries answer keys.
#
#   tools/create_landing_page.sh <site-dir>
set -eu

site=${1:?usage: $0 <site-dir>}
mkdir -p "$site"
cat > "$site/index.html" << 'HTMLEOF'
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="robots" content="noindex">
  <title>COURSE_CODE - Homework and exams</title>
  <style>
    body { font-family: sans-serif; max-width: 600px; margin: 6em auto; text-align: center; color: #333; }
    h1 { font-size: 2em; margin-bottom: 0.25em; }
    p { color: #666; margin-bottom: 2em; }
    .btn-group { display: flex; justify-content: center; gap: 1.5em; flex-wrap: wrap; }
    a.btn { display: inline-block; padding: 1em 2.5em; background: #0066cc; color: white;
            text-decoration: none; border-radius: 8px; font-size: 1.1em; font-weight: bold;
            transition: background 0.2s; }
    a.btn:hover { background: #0052a3; }
    a.btn.secondary { background: #6c757d; }
    a.btn.secondary:hover { background: #5a6268; }
  </style>
</head>
<body>
  <h1>COURSE_CODE &ndash; Homework and exams</h1>
  <p>For instructors only. Never give students this address.</p>
  <div class="btn-group">
    <a class="btn" href="assign/">Assignments</a>
    <a class="btn secondary" href="solution/">Solutions</a>
    <a class="btn secondary" href="assign/student-qmd/">Student .qmd files</a>
  </div>
</body>
</html>
HTMLEOF
touch "$site/.nojekyll"
