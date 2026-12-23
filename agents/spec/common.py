"""Helpers shared by the session specs (AI Agents Professional)."""
import json

COURSE_TAG = 'AI AGENTS PROFESSIONAL'
DATE = 'דצמבר 2026'
SLIDES = []


def S(L, n='', **kw):
    """add a slide; n = speaker notes"""
    d = {'L': L, **kw}
    if n:
        d['n'] = n
    SLIDES.append(d)
    return d


def ex(k, t, **kw):
    """an in-deck exercise slide (no PDF link)"""
    return S('exercise', k=k, t=t, **kw)


def sources(session, rows, n=''):
    """closing slide with the sources of the session"""
    return S('table', k=f'{session} · מקורות', t='מקורות והרחבה',
             head=['מקור', 'מה לקחנו ממנו', 'קישור'], cw=[1.25, 1.35, 1.9], lines=2,
             rows=rows,
             n=n or 'שקף המקורות. כל הקישורים נבדקו בזמן הכנת המצגת. מומלץ לשלוח אותם לסטודנטים אחרי המפגש לקריאה עצמית.')


def dump():
    for i, s in enumerate(SLIDES, 1):
        s['i'] = i
        print(json.dumps(s, ensure_ascii=False))
