"""Speaker notes of CT-GenAI for the presenter mode (v3.27).

The lecturer's notes live in the private-course decks (drive: CT-GenAI/מצגות לקורסים פרטיים), whose slides are
pictures and whose order differs a little from the site decks. Each private slide is matched to a site slide by
comparing its notes (+ any slide text) with the site slide text, in order (monotonic alignment), plus the manual
fixes below for slides that moved. Site slide 2 of every deck is the generated table of contents (no note).

usage: genai_notes.py <folder with the private decks>   -> site/notes/genai.json
"""
import json, re, sys
from pathlib import Path
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(sys.argv[1])
FILES = {'ch1': 'GenAI פרק מס 1.pptx', 'ch2': 'GenAI פרק מס 2 - עדכון סילבוס.pptx', 'ch3': 'GenAI פרק מס 3 - עדכון סילבוס.pptx',
         'ch4': 'GenAI פרק מס 4.pptx', 'ch5': 'פרק מס 5 GenAI.pptx'}
# private slide index -> site slide index (0-based), checked by hand (2026-12-27)
FIX = {'ch2': {32: 43}, 'ch4': {21: 22, 22: 23}}

tok = lambda t: set(w for w in re.findall(r'[\w\u0590-\u05FF\-]{3,}', t.lower()) if not w.isdigit())
STOP = tok('את של על עם זה זו הוא היא אנחנו כאן לא גם כל אם או כי מה איך יותר שלא אבל רק כמו לבין בין אותו אותה כדי היום הבא נראה עכשיו שאנחנו שימו לב')

def sim(p, s):
    a = (tok(p['text']) | tok(p['note'])) - STOP; b = tok(s['text']) - STOP
    return len(a & b) / min(len(b), 30) if a and b else 0

def align(ps, ss):
    n, m = len(ps), len(ss)
    M = [[sim(p, s) for s in ss] for p in ps]
    F = [[0.0] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            best = (F[i - 1][j], 'u')
            if F[i][j - 1] > best[0]: best = (F[i][j - 1], 'l')
            if j != 2 and F[i - 1][j - 1] + M[i - 1][j - 1] + 0.05 > best[0]: best = (F[i - 1][j - 1] + M[i - 1][j - 1] + 0.05, 'd')
            F[i][j], B[i][j] = best
    i, j, pairs = n, m, {}
    while i > 0 and j > 0:
        b = B[i][j]
        if b == 'd': pairs[i - 1] = j - 1; i -= 1; j -= 1
        elif b == 'u': i -= 1
        else: j -= 1
    return pairs

site = {d['id']: d for d in json.load(open(ROOT / 'site/courses/genai/decks.json', encoding='utf-8'))}
out = {}
for did, f in FILES.items():
    ps = []
    for s in Presentation(SRC / f).slides:
        t = ' '.join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame)
        n = s.notes_slide.notes_text_frame.text.strip() if s.has_notes_slide and s.notes_slide.notes_text_frame else ''
        ps.append({'text': re.sub(r'\s+', ' ', t), 'note': re.sub(r'\r\n?|\v', '\n', n)})
    ss = site[did]['slides']
    pairs = align(ps, ss)
    for a, b in FIX.get(did, {}).items():
        for x in [x for x, y in pairs.items() if y == b]: del pairs[x]
        pairs[a] = b
    notes = [''] * len(ss)
    for a, b in pairs.items(): notes[b] = ps[a]['note']
    out[did] = notes
    print(f'{did}: {sum(1 for x in notes if x)}/{len(ss)} site slides with notes ({len(ps)} private slides)')
(ROOT / 'site/notes').mkdir(exist_ok=True)
json.dump({'course': 'genai', 'decks': out}, open(ROOT / 'site/notes/genai.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
