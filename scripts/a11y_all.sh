#!/bin/sh
# Accessibility pass (v3.19) — run after any page generator (escape.py, quiz.py, puzzles.py, add_aux.py, build_course.py ...),
# then rebuild the private-course site:  sh scripts/a11y_all.sh && python3 ness/build.py
set -e
cd "$(dirname "$0")/.."
python3 scripts/a11y_viewer.py
python3 scripts/a11y_puzzles.py
python3 scripts/a11y_colors.py
