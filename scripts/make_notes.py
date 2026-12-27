"""Speaker notes for the presenter mode (/present/) — v3.27.

usage: make_notes.py <course> [deck.pptx ...]
  default decks: /home/claude/<course>/out/ch<N>.pptx (N = 1, 2, …)
writes site/notes/<course>.json  {"course", "decks": {"ch1": ["note of slide 1", …], …}}
The file is served to admins only (see _redirects: /notes/* Role=admin, everyone else 404).
Slide k of a deck in decks.json is slide k+1 of its .pptx, so the counts must match.
"""
import glob, json, re, sys
from pathlib import Path
from pptx import Presentation

ROOT = Path(__file__).resolve().parent.parent
course = sys.argv[1]
paths = sys.argv[2:] or sorted(glob.glob(f'/home/claude/{course}/out/ch*.pptx'), key=lambda p: int(re.search(r'ch(\d+)', p).group(1)))
decks = {d['id']: d for d in json.load(open(ROOT / 'site/courses' / course / 'decks.json', encoding='utf-8'))}
out, total, with_notes = {}, 0, 0
for p in paths:
    did = 'ch' + re.search(r'ch(\d+)', Path(p).name).group(1)
    pres = Presentation(p)
    notes = []
    for s in pres.slides:
        t = s.notes_slide.notes_text_frame.text.strip() if s.has_notes_slide and s.notes_slide.notes_text_frame else ''
        notes.append(re.sub(r'\r\n?|\v', '\n', t))
    n_site = len(decks[did]['slides']) if did in decks else None
    if n_site != len(notes):
        sys.exit(f'{did}: {len(notes)} slides in {p} but {n_site} on the site — rebuild the course first')
    out[did] = notes
    total += len(notes); with_notes += sum(1 for x in notes if x)
(ROOT / 'site/notes').mkdir(exist_ok=True)
json.dump({'course': course, 'decks': out}, open(ROOT / 'site/notes' / f'{course}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(f'{course}: {len(out)} decks, {with_notes}/{total} slides with notes')
