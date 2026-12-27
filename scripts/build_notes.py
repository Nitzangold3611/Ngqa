"""Compile hand-written speaker notes into site/notes/<course>.json (presenter mode, v3.28).

notes_src/<course>/<deck>.json = {"<slide number, 1-based>": "note", ...}
Checks every slide number against the deck in site/courses/<course>/decks.json and reports slides left without a note.
usage: build_notes.py <course> [--show <deck>]   (--show prints the deck's slide texts, to write notes from)
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
c = sys.argv[1]
decks = json.load(open(ROOT / 'site/courses' / c / 'decks.json', encoding='utf-8'))
if '--show' in sys.argv:
    did = sys.argv[sys.argv.index('--show') + 1]
    d = next(x for x in decks if x['id'] == did)
    lim = int(sys.argv[sys.argv.index('--len') + 1]) if '--len' in sys.argv else 420
    for i, s in enumerate(d['slides'], 1):
        print(f"{i} | {s.get('title','')} | {s.get('text','')[:lim]}")
    sys.exit()
src = ROOT / 'notes_src' / c
out, rep = {}, []
for d in decks:
    f = src / f"{d['id']}.json"
    if not f.exists(): continue
    m = json.load(open(f, encoding='utf-8')); n = len(d['slides'])
    bad = [k for k in m if not k.isdigit() or not 1 <= int(k) <= n]
    if bad: sys.exit(f"{d['id']}: slide numbers out of range {bad} (deck has {n})")
    out[d['id']] = [m.get(str(i), '').strip() for i in range(1, n + 1)]
    miss = [i for i in range(1, n + 1) if not m.get(str(i), '').strip()]
    rep.append(f"{d['id']}: {n - len(miss)}/{n}" + (f" (missing {miss})" if miss else ''))
(ROOT / 'site/notes').mkdir(exist_ok=True)
json.dump({'course': c, 'decks': out}, open(ROOT / 'site/notes' / f'{c}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(c, '|', ' · '.join(rep))
