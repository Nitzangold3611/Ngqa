#!/usr/bin/env python3
"""Colour contrast for WCAG 2.1 AA (Israeli standard IS 5568) across every page of the site (v3.19).

1. Buttons and badges on the brand orange (#F38911) get navy text instead of white
   (white on orange is 2.5:1; navy on orange is 7:1) — the orange itself stays.
2. --teal-d, the teal used for text and small buttons, becomes #0b7c76 in light mode (5:1 on white);
   dark mode keeps #0E9F97.
3. --orange-t: an orange that is readable as text on light backgrounds (#a75d08), for the few
   places that write orange text on white (set per selector in FIX below).
Idempotent.  usage: a11y_colors.py [root ...]   (default: site/ and ness/site/)
"""
import re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
MARK = '/*a11y-c*/'
NAVY = '#121133'
ORANGE_BG = re.compile(r'background(?:-color)?:\s*(?:var\(--orange\)|#f38911(?![0-9a-f]))', re.I)
WHITE = re.compile(r'(?<![-\w])color:\s*(?:#fff\b|#ffffff\b|white\b)', re.I)
HAS_COLOR = re.compile(r'(?<![-\w])color:', re.I)
RULE = re.compile(r'([^{}]+)\{([^{}]*)\}')


# orange text on a light background -> --orange-t (found by the axe audit; dark bars keep the bright orange)
ORANGE_TEXT = ['.tocp .n', '.kp b', '.clues li b', '.cell.rev input', '.exttl .lab', '.exc .lab', '.how b', '.exam::before']
GREY = re.compile(r'(?<![-\w])color:\s*#83839c', re.I)

def fix_css(css):
    def rule(m):
        sel, body = m.group(1), m.group(2)
        if ORANGE_BG.search(body):
            if WHITE.search(body):
                body = WHITE.sub('color:' + NAVY, body)
            elif not HAS_COLOR.search(body):
                body = body.rstrip(';') + ';color:' + NAVY
        if sel.strip() in ORANGE_TEXT:
            body = re.sub(r'(?<![-\w])color:\s*var\(--orange\)', 'color:var(--orange-t)', body)
        body = GREY.sub('color:light-dark(#6d6d89,#83839c)', body)
        if sel.strip() == '.tabs button[aria-selected=true] small':   # text on the orange selected tab
            body = WHITE.sub('color:' + NAVY, body)
        if sel.strip() == '.ver':
            body = re.sub(r';?opacity:\s*\.75', '', body)
        if WHITE.search(body) and re.search(r'background:\s*var\(--teal-d\)', body):
            body = re.sub(r'background:\s*var\(--teal-d\)', 'background:#0b7c76', body)
        return sel + '{' + body + '}'
    return RULE.sub(rule, css)

CUR = ''
def fix_html(t):
    out, pos, changed = [], 0, False
    for m in re.finditer(r'(<style[^>]*>)(.*?)(</style>)', t, re.S):
        css = m.group(2)
        new = fix_css(css)
        new = new.replace('--mute:#64748b', '--mute:#56657b')
        if '.hero p{color:#c9cbf0' in new and '.hero code{color' not in new:
            new = new.replace('.hero p{color:#c9cbf0', '.hero code{color:var(--ink)}.hero p a{color:var(--teal)}.hero p{color:#c9cbf0', 1)
        new = re.sub(r'--teal-d:\s*#0E9F97', '--teal-d:light-dark(#0b7c76,#0E9F97)', new, flags=re.I)
        if '--orange:' in new and '--orange-t' not in new:
            new = re.sub(r'(--orange:\s*#F38911;?)', r'\1--orange-t:light-dark(#a75d08,#F38911);', new, count=1, flags=re.I)
        if new != css:
            changed = True
        out.append(t[pos:m.start(2)]); out.append(new); pos = m.end(2)
    out.append(t[pos:])
    t2 = ''.join(out)
    # inline style attributes: white text on orange
    t3 = re.sub(r'style="([^"]*)"', lambda m: 'style="' + (WHITE.sub('color:' + NAVY, m.group(1)) if ORANGE_BG.search(m.group(1)) else m.group(1)) + '"', t2)
    if t3 != t2:
        changed = True
    # link to the accessibility statement in every NGQA footer
    if 'href="/accessibility/"' not in t3 and '<footer>כל הזכויות שמורות ל-NGQA' in t3 and '/accessibility/index.html' not in str(CUR):
        t4 = re.sub(r'(<footer>כל הזכויות שמורות ל-NGQA[^<]*)', r'\1 · <a href="/accessibility/">הצהרת נגישות</a>', t3, count=1)
        if t4 != t3:
            t3, changed = t4, True
    if changed and MARK not in t3:
        t3 = t3.replace('</style>', MARK + '</style>', 1)
    return t3, changed

def main():
    global CUR
    roots = [pathlib.Path(a) for a in sys.argv[1:]] or [ROOT / 'site']
    n = 0
    for r in roots:
        for p in sorted(r.rglob('*.html')):
            CUR = p
            t = p.read_text(encoding='utf-8')
            t2, ch = fix_html(t)
            if ch:
                p.write_text(t2, encoding='utf-8'); n += 1
    print('updated', n, 'pages')


if __name__ == '__main__':
    main()
