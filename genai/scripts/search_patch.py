#!/usr/bin/env python3
"""Replace the slide entries of chosen GenAI chapters in search.json with text from freshly built decks.
usage: search_patch.py OUTDIR SITE_GENAI N [N ...]"""
import json, re, subprocess, sys, glob
sys.path.insert(0, '/home/claude/ngqa/scripts')
G, SITE = sys.argv[1], sys.argv[2]
NS = [int(n) for n in sys.argv[3:]]
SKILL = glob.glob('/root/.claude/skills/synced/*/pptx')[0]
DROP = re.compile(r'^(\d+\s*/\s*\d+|☰?\s*תוכן עניינים|כל הזכויות שמורות.*|לתרגיל .*←|לפתיחת התרגיל.*)$')


def clean(block):
    out = []
    for l in block.split('### Notes:')[0].splitlines():
        l = re.sub(r'[\u200e\u200f\u202a-\u202e]', '', l).strip()
        if not l or l.startswith('![') or re.match(r'^\|?\s*-{3}', l):
            continue
        l = re.sub(r'^#+\s*', '', l)
        if l.startswith('|'):
            l = ' '.join(c.strip() for c in l.strip('|').split('|') if c.strip())
        l = re.sub(r'\*\*|__', '', l).strip()
        if l and not DROP.match(l):
            out.append(l)
    return out


p = f'{SITE}/search.json'
d = json.load(open(p))
for n in NS:
    txt = subprocess.run(['python3', SKILL + '/scripts/slide_text.py', f'{G}/g{n}.pptx'], capture_output=True, text=True).stdout
    parts = re.split(r'<!-- Slide number: (\d+) -->', txt)[1:]
    new = []
    for a, b in zip(parts[0::2], parts[1::2]):
        ls = clean(b)
        if ls:
            new.append({'c': n, 's': int(a), 't': ls[0][:120], 'x': ' · '.join(ls)})
    old = [s for s in d['slides'] if s['c'] == n]
    i = d['slides'].index(old[0])
    d['slides'] = d['slides'][:i] + new + [s for s in d['slides'][i:] if s['c'] != n]
    print(f'ch{n}: {len(old)} -> {len(new)} search entries')
json.dump(d, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
