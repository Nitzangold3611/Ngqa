#!/usr/bin/env python3
"""Build the standalone CT-GenAI practice site (no login) for the private course with Ness.

Takes the live CT-GenAI course pages from site/courses/genai and writes ness/site/:
  index.html  home page in the course design: aux cards + the final-project deck (ch7) viewer
  book/ quiz/ escape/ puzzles/ project/  the same pages without the login guard
Run:  python3 ness/build.py
"""
import json, re, shutil, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / 'site' / 'courses' / 'genai'
OUT = ROOT / 'ness' / 'site'
VER, DATE = '1.11', '30.12.2026'
DECKS = ('ch1', 'ch2', 'ch3', 'ch4', 'ch5', 'ch6', 'ch7', 'ch8')   # v1.8: all course decks (no presenter mode / speaker notes)

GUARD = re.compile(r'<script src="/auth\.js"></script>\s*|<script>document\.documentElement\.style\.visibility=\'hidden\';NGQAAuth\.guard\([^<]*</script>\s*')
NOINDEX = '<meta name="robots" content="noindex, nofollow">\n'

def unguard(t):
    t, n = GUARD.subn('', t)
    assert 'NGQAAuth.guard' not in t, 'guard left'
    return t.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + NOINDEX, 1)

def cut(t, a, b, repl=''):
    i = t.index(a); j = t.index(b, i) + len(b)
    return t[:i] + repl + t[j:]

if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir(parents=True)

# ---- sub-pages, copied as is without the login guard ----
for d in ['book', 'quiz', 'escape', 'puzzles', 'project', 'live']:
    shutil.copytree(SRC / d, OUT / d)
for p in OUT.rglob('index.html'):
    p.write_text(unguard(p.read_text(encoding='utf-8')), encoding='utf-8')

# ---- shared files ----
for f in ['logo.png', 'favicon.png', 'apple-touch-icon.png', 'icon-192.png', 'icon-512.png']:
    shutil.copy(SRC / f, OUT / f)
(OUT / 'img').mkdir(); [shutil.copy(SRC / f'img/{c}.jpg', OUT / f'img/{c}.jpg') for c in DECKS]
(OUT / 'sp').mkdir()
for c in DECKS:
    for f in sorted(SRC.glob(f'sp/{c}_*.jpg')): shutil.copy(f, OUT / 'sp' / f.name)
(OUT / 'pdf').mkdir()
for f in ['NGQA-CT-GenAI-book.pdf', 'NGQA-CT-GenAI-escape-solutions.pdf'] + [f'NGQA-CT-GenAI-{c}.pdf' for c in DECKS]:
    shutil.copy(SRC / 'pdf' / f, OUT / 'pdf' / f)
decks = [d for d in json.loads((SRC / 'decks.json').read_text(encoding='utf-8')) if d['id'] in DECKS]
# v1.9: the hands-on exercise sheets (student worksheets, no solutions) with their slide buttons
(OUT / 'ex').mkdir()
for d in decks:
    for e in d['ex']:
        shutil.copytree(SRC / 'ex' / e['id'], OUT / 'ex' / e['id'])
        shutil.copy(SRC / 'ex' / f"{e['id']}.pdf", OUT / 'ex' / f"{e['id']}.pdf")
(OUT / 'decks.json').write_text(json.dumps(decks, ensure_ascii=False), encoding='utf-8')
shutil.copytree(ROOT / 'site' / 'accessibility', OUT / 'accessibility')   # the footer links to /accessibility/
(OUT / 'robots.txt').write_text('User-agent: *\nDisallow: /\n')
# live classroom games (v1.4): player page, QR code, and the game function with its own Blobs store
shutil.copytree(ROOT / 'site' / 'play', OUT / 'play')
(OUT / 'vendor').mkdir(); shutil.copy(ROOT / 'site/vendor/qrcode.min.js', OUT / 'vendor'); shutil.copy(ROOT / 'site/vendor/qrcode-LICENSE.md', OUT / 'vendor')
fn = OUT / 'netlify' / 'functions'; fn.mkdir(parents=True)
for f in ['live.mjs', 'live-sweep.mjs', 'live_sets.json']: shutil.copy(ROOT / 'site/netlify/functions' / f, fn / f)
(OUT / 'netlify.toml').write_text('[build]\n  publish = "."\n\n[functions]\n  directory = "netlify/functions"\n  node_bundler = "esbuild"\n')
(OUT / '_redirects').write_text('/netlify/*  /404.html  404!\n')   # never serve the function source (it holds the answers)
shutil.copy(ROOT / 'site/404.html', OUT / '404.html')

# ---- home page ----
t = (SRC / 'index.html').read_text(encoding='utf-8')
t = unguard(t)
t = t.replace('<script src="/search.js" defer></script>\n', '')
t = t.replace('<script src="/wa.js" defer></script>\n', '')
t = t.replace('<link rel="manifest" href="/manifest.webmanifest">\n', '')
t = re.sub(r'<title>[^<]*</title>', '<title>NGQA · CT-GenAI · חומרי תרגול ופרויקט גמר</title>', t)
t = re.sub(r'(<meta name="description" content=")[^"]*', r'\1ספר מסכם, שאלות חזרה, חדר בריחה, תשבץ ותשחץ ופרויקט גמר לקורס בינה מלאכותית יוצרת לבדיקות תוכנה (CT-GenAI) של NGQA.', t)
t = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\1NGQA · CT-GenAI – חומרי תרגול ופרויקט גמר', t)
t = re.sub(r'(<meta property="og:description" content=")[^"]*', r'\1ספר מסכם, שאלות חזרה, חדר בריחה, תשבץ ותשחץ ופרויקט גמר.', t)
t = t.replace('<meta property="og:image" content="img/ch1.jpg">', '<meta property="og:image" content="img/ch7.jpg">')
# hero
t = t.replace('        <a class="allc" href="/">→ כל הקורסים</a>\n', '')
t = re.sub(r'(<h1>בינה מלאכותית יוצרת בבדיקות תוכנה</h1>\s*<p>)[^<]*',
           r'\1כל חומרי הקורס במקום אחד: מצגות הקורס, ספר מסכם, שאלות חזרה לכל פרק, 100 שאלות תרגול, חדר בריחה, תשבץ ותשחץ — ופרויקט הגמר עם ההנחיות, מסמך האפיון וסביבת הבדיקות.', t)
# no course-info tab, no recordings card, no backoffice settings script
t = cut(t, '<!--info-->', '<!--/info-->')
t = re.sub(r'\s*<div class="ax" id="recCard" hidden>.*?</div></div></div>', '', t, flags=re.S)
t = cut(t, '    <script>/* v3.13 site settings', '})();</script>\n')
# aux heading + deck section heading, no search
t = t.replace('<h2 id="auxh">חומרי עזר</h2>', '<h2 id="auxh">חומרי הקורס</h2>')
t = re.sub(r'<div class="hsr"><h2>פרקי הקורס</h2>.*?</button></div>', '<div class="hsr"><h2>מצגות הקורס</h2></div>', t, flags=re.S)
t = re.sub(r'\s*<button class="btn" id="srchb".*?</button>', '', t, flags=re.S)
t = t.replace("$('srchb').onclick=openSearch;$('hsrch').onclick=openSearch;", '')
t = re.sub(r"document\.addEventListener\('keydown',e=>\{if\(window\.NGQASearch&&NGQASearch\.isOpen\(\)\)return;const t=e\.target;.*?\},true\);\n", '', t, flags=re.S)
# a single deck: grid shows only the project card, no exercises tab, "home" wording
t, k = re.subn(r'const CHAPTERS=\[[\d,]+\]\.map\(n=>\(\{num:n\}\)\);', 'const CHAPTERS=' + json.dumps([{'num': int(c[2:])} for c in DECKS]).replace('"num"', 'num').replace(' ', '') + ';', t)
assert k == 1, 'CHAPTERS'
t = t.replace('<small>סיימתם את כל הפרקים 🎉</small>חזרה לכל הפרקים', '<small>סיימתם את כל המצגות 🎉</small>חזרה לעמוד הראשי')
t = t.replace("lab:'חזרה לכל הפרקים'", "lab:'חזרה לעמוד הראשי'")
t = t.replace('aria-label="כל הפרקים"', 'aria-label="לעמוד הראשי"').replace('<span class="lb">כל הפרקים</span>', '<span class="lb">לעמוד הראשי</span>')
t = t.replace('</style>', '.grid:has(> .ch:only-child){grid-template-columns:minmax(0,560px)}\n</style>', 1)
# v1.10: Ness logo at the right (start) side of the hero
shutil.copy(ROOT / 'ness' / 'assets' / 'ness-logo.png', OUT / 'ness-logo.png')
t, k = re.subn(r'(<header class="hero">.*?<div class="in">\n)', r'\1      <img class="ness" src="ness-logo.png" alt="Ness" width="136" height="136">\n', t, count=1, flags=re.S)
assert k == 1, 'hero'
t = t.replace('</style>', '.hero .in{grid-template-columns:auto minmax(0,1fr) auto}.hero img.ness{width:clamp(84px,10vw,136px)}'
              '@media(max-width:600px){.hero .in{grid-template-columns:1fr 1fr;row-gap:18px}.hero .in>div{grid-column:1/-1}.hero img.ness{order:-2;width:84px;justify-self:start}.hero img:not(.ness){justify-self:end}}\n</style>', 1)
# footer
t = re.sub(r'(<span class="ver">גרסה <bdi dir="ltr">)v[\d.]+ · [\d.]+', rf'\1v{VER} · {DATE}', t)
for bad in ['/present/', 'notes/', '/auth.js', 'NGQAAuth.guard', 'recCard', 'id="cinfo"', 'srchb', 'hsrch', 'allc" href', 'wa.js']:
    assert bad not in t, bad
(OUT / 'index.html').write_text(t, encoding='utf-8')

print('ok', sum(1 for _ in OUT.rglob('*') if _.is_file()), 'files,',
      round(sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file()) / 1e6, 1), 'MB')
