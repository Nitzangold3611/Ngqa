#!/bin/bash
# build one session deck: specs -> pptx (+ notes) -> pdf -> jpg previews
n=$1; cd /home/claude/agents
python3 spec/s$n.py > spec/s$n.jsonl || exit 1
python3 abuild.py $n spec/s$n.jsonl out/a$n.pptx || exit 1
python3 addnotes.py spec/s$n.jsonl out/a$n.pptx || exit 1
cd out && rm -rf r$n && mkdir r$n && timeout 600 python3 /root/.claude/skills/synced/*/pptx/scripts/office/soffice.py --headless --convert-to pdf --outdir r$n a$n.pptx >/dev/null 2>&1
pdftoppm -r 50 -jpeg r$n/a$n.pdf r$n/s 2>/dev/null; echo "rendered $(ls r$n/*.jpg | wc -l) slides"
