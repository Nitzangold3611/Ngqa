#!/usr/bin/env python3
"""Keyboard and screen-reader access for the crossword pages (v3.19).

- Clues can be reached with Tab and opened with Enter / Space (they were click-only).
- The grid is one Tab stop (roving tabindex): Tab enters the grid at the current cell,
  arrows move inside it, Tab again leaves it — instead of 100+ Tab stops.
- Each cell is announced as its clue and position ("3 מאוזן, אות 2 מתוך 7") instead of "תא 3,4".
Patches the generated pages and the generator (scripts/games/puzzles.py). Idempotent.
"""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
MARK = '/*a11y-pz*/'
R = [
    ('<li data-w="${w.d}${w.n}">', '<li data-w="${w.d}${w.n}" tabindex="0">'),
    ("""aria-label="תא ${k}\"""",
     """aria-label="${x.w.map(w=>w.n+(w.d==='A'?' מאוזן':' מאונך')+', אות '+(w.cells.findIndex(([rr,cc])=>rr===r&&cc===c)+1)+' מתוך '+w.len).join(' / ')}\""""),
    ("$('ca').innerHTML=li('A');$('cd').innerHTML=li('D');",
     "$('ca').innerHTML=li('A');$('cd').innerHTML=li('D');" + MARK +
     "document.querySelectorAll('.clues li').forEach(l=>{l.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();l.click()}}});"
     "const ins=[...g.querySelectorAll('.cell.on input')];ins.forEach((i,j)=>i.tabIndex=j?-1:0);"),
    ("inp.onfocus=()=>{", "inp.onfocus=()=>{ins.forEach(i=>i.tabIndex=-1);inp.tabIndex=0;"),
]

def patch(p):
    t = p.read_text(encoding='utf-8')
    if MARK in t:
        return 'already'
    for a, b in R:
        assert t.count(a) == 1, f'{p}: {a[:40]} x{t.count(a)}'
        t = t.replace(a, b)
    p.write_text(t, encoding='utf-8')
    return 'patched'

if __name__ == '__main__':
    files = sorted(ROOT.glob('site/courses/*/puzzles/index.html')) + [ROOT / 'scripts/games/puzzles.py']
    for f in files:
        print(f.relative_to(ROOT), patch(f))
