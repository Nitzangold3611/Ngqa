#!/usr/bin/env python3
"""Add speaker notes from the spec ('n' field) to a built deck.
The builder inserts a table-of-contents slide right after the cover, so spec k>0 is slide k+1.
usage: addnotes.py spec.jsonl deck.pptx"""
import json, sys
from pptx import Presentation
from pptx.enum.text import PP_ALIGN

spec = [json.loads(l) for l in open(sys.argv[1], encoding='utf-8') if l.strip()]
prs = Presentation(sys.argv[2])
slides = list(prs.slides)
assert len(slides) == len(spec) + 1, (len(slides), len(spec))
TOC_NOTE = 'שקף תוכן העניינים: אפשר ללחוץ על כל נושא כדי לקפוץ אליו, ומכל שקף אפשר לחזור לכאן בכפתור "תוכן עניינים".'
for k, sl in enumerate(slides):
    if k == 1:
        txt = TOC_NOTE
    else:
        sp = spec[0 if k == 0 else k - 1]
        txt = sp.get('n', '')
    if not txt:
        continue
    tf = sl.notes_slide.notes_text_frame
    tf.text = txt
    for p in tf.paragraphs:
        p._p.get_or_add_pPr().set('rtl', '1')
        p.alignment = PP_ALIGN.RIGHT
prs.save(sys.argv[2])
missing = [i + 1 for i, s in enumerate(spec) if not s.get('n')]
print('notes added; spec items without notes:', missing)
