"""Add the final-project deck (ch7, built with pbuild.py from genai/spec/ch7.jsonl) to site/courses/genai.
usage: add_project.py VERSION DATE"""
import json, glob, os, re, zipfile, subprocess, shutil, sys
from PIL import Image
V, DATE = sys.argv[1], sys.argv[2]
SRC = '/home/claude/genai/out'; OUT = '/home/claude/ngqa/site/courses/genai'
S = glob.glob('/root/.claude/skills/synced/*/pptx')[0]
BACK = {'x': 86.12, 'y': 94.67, 'w': 11.62, 'h': 4.0}
N = 6; n = 7
pp = f'{SRC}/g7.pptx'; z = zipfile.ZipFile(pp); site = json.load(open(f'{SRC}/g7.site.json'))
pres = z.read('ppt/presentation.xml').decode(); rels = z.read('ppt/_rels/presentation.xml.rels').decode()
m = {re.search(r'Id="([^"]+)"', r).group(1): re.search(r'Target="([^"]+)"', r).group(1) for r in re.findall(r'<Relationship [^>]*>', rels)}
order = [m[r] for r in re.findall(r'<p:sldId [^>]*r:id="([^"]+)"', pres)]
out = subprocess.run(['python3', S + '/scripts/slide_text.py', pp], capture_output=True, text=True).stdout
parts = re.split(r'<!-- Slide number: (\d+) -->', out)[1:]
texts = {int(a): b.split('### Notes:')[0] for a, b in zip(parts[0::2], parts[1::2])}
tmp = '/tmp/gxhr7'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
subprocess.run(['pdftoppm', '-jpeg', '-jpegopt', 'quality=92', '-scale-to-x', '1600', '-scale-to-y', '-1', f'{SRC}/r7/g7.pdf', tmp + '/s'], check=True)
fs = sorted(glob.glob(tmp + '/s-*.jpg')); assert len(fs) == len(order)
slides = []; ims = []
for i, (f, target) in enumerate(zip(fs, order), 1):
    im = Image.open(f).convert('RGB'); w = 1440; h = round(im.height * w / im.width); ims.append(im.resize((w, h), Image.LANCZOS))
    lines = [l.strip('# |').strip() for l in texts.get(i, '').splitlines() if l.strip() and not l.strip().startswith('![')]
    lay = z.read(f'ppt/slides/_rels/{os.path.basename(target)}.rels').decode()
    links = []
    if i == 2: links += [dict(l) for l in site['toc_links']]
    if 'slideLayout2' in lay and i != 2: links.append(dict(BACK, slide=2))
    s = {'title': (lines[0] if lines else '')[:120], 'text': ' '.join(lines)[:700]}
    if links: s['links'] = links
    slides.append(s)
for f in glob.glob(f'{OUT}/sp/ch7_*.jpg'): os.remove(f)
for g in range(0, len(ims), N):
    c = Image.new('RGB', (w, h * N), 'white')
    for k, im in enumerate(ims[g:g + N]): c.paste(im, (0, k * h))
    name = f'sp/ch7_{g // N:02d}.jpg'; c.save(f'{OUT}/{name}', quality=80, optimize=True, progressive=True)
    for k in range(len(ims[g:g + N])): slides[g + k]['img'] = name + '?v=' + V; slides[g + k]['k'] = k
ims[0].resize((960, round(960 * h / w)), Image.LANCZOS).save(f'{OUT}/img/ch7.jpg', quality=82)
shutil.copy(f'{SRC}/r7/g7.pdf', f'{OUT}/pdf/NGQA-CT-GenAI-ch7.pdf')
decks = [d for d in json.load(open(f'{OUT}/decks.json')) if d['num'] != 7]
decks.append({'id': 'ch7', 'num': 7, 'lab': 'פרויקט', 'title': 'הנחיות לפרויקט גמר', 'sub': 'Final Project · GenAI across the Testing Lifecycle',
              'cover': 'img/ch7.jpg?v=' + V, 'ratio': f'{w}/{h}', 'per': N, 'toc': site['toc'], 'ex': [], 'slides': slides})
json.dump(decks, open(f'{OUT}/decks.json', 'w'), ensure_ascii=False)
# index.html: 7 decks
p = f'{OUT}/index.html'; src = open(p, encoding='utf-8').read()
src = src.replace('const CHAPTERS=[1,2,3,4,5,6].map(n=>({num:n}));', 'const CHAPTERS=[1,2,3,4,5,6,7].map(n=>({num:n}));')
open(p, 'w', encoding='utf-8').write(src)
# search index: replace the project slides
sp = f'{OUT}/search.json'; sj = json.load(open(sp))
sj['slides'] = [x for x in sj['slides'] if x['c'] != 7] + [{'c': 7, 's': i, 't': s['title'], 'x': s['text']} for i, s in enumerate(slides, 1)]
json.dump(sj, open(sp, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(slides), 'project slides;', sum(len(d['slides']) for d in decks), 'total')
