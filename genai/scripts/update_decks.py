#!/usr/bin/env python3
"""Refresh chosen chapter decks in site/courses/genai from freshly built out/gN.pptx + out/rN/gN.pdf.
usage: update_decks.py OUTDIR SITE_GENAI VERSION N [N ...]
Keeps the exercise PDFs already on the site; only re-links them to the new slide numbers."""
import json, glob, os, re, sys, zipfile, subprocess, shutil
from PIL import Image

G, OUT, V = sys.argv[1], sys.argv[2], sys.argv[3]
NS = [int(n) for n in sys.argv[4:]]
S = glob.glob('/root/.claude/skills/synced/*/pptx')[0]
BACK = {'x': 86.12, 'y': 94.67, 'w': 11.62, 'h': 4.0}
PER = 6
decks = json.load(open(f'{OUT}/decks.json'))
for n in NS:
    deck = next(d for d in decks if d['id'] == f'ch{n}')
    pp = f'{G}/g{n}.pptx'
    z = zipfile.ZipFile(pp)
    site = json.load(open(f'{G}/g{n}.site.json'))
    pres = z.read('ppt/presentation.xml').decode()
    rels = z.read('ppt/_rels/presentation.xml.rels').decode()
    m = {re.search(r'Id="([^"]+)"', r).group(1): re.search(r'Target="([^"]+)"', r).group(1)
         for r in re.findall(r'<Relationship [^>]*>', rels)}
    order = [m[r] for r in re.findall(r'<p:sldId [^>]*r:id="([^"]+)"', pres)]
    out = subprocess.run(['python3', S + '/scripts/slide_text.py', pp], capture_output=True, text=True).stdout
    parts = re.split(r'<!-- Slide number: (\d+) -->', out)[1:]
    texts = {int(a): b.split('### Notes:')[0] for a, b in zip(parts[0::2], parts[1::2])}
    tmp = f'/tmp/hr{n}'
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    subprocess.run(['pdftoppm', '-jpeg', '-jpegopt', 'quality=92', '-scale-to-x', '1600', '-scale-to-y', '-1',
                    f'{G}/r{n}/g{n}.pdf', tmp + '/s'], check=True)
    fs = sorted(glob.glob(tmp + '/s-*.jpg'))
    assert len(fs) == len(order), (n, len(fs), len(order))
    exlinks = {}
    for eid, boxes in site.get('ex', {}).items():
        for b in boxes:
            exlinks.setdefault(b['slide'], []).append({'x': b['x'], 'y': b['y'], 'w': b['w'], 'h': b['h'], 'ex': eid})
    slides, ims = [], []
    for i, (f, target) in enumerate(zip(fs, order), 1):
        im = Image.open(f).convert('RGB')
        w = 1440
        h = round(im.height * w / im.width)
        ims.append(im.resize((w, h), Image.LANCZOS))
        lines = [l.strip('# |').strip() for l in texts.get(i, '').splitlines() if l.strip() and not l.strip().startswith('![')]
        lay = z.read(f'ppt/slides/_rels/{os.path.basename(target)}.rels').decode()
        links = []
        if i == 2:
            links += [dict(l) for l in site['toc_links']]
        if 'slideLayout2' in lay and i != 2:
            links.append(dict(BACK, slide=2))
        links += exlinks.get(i, [])
        s = {'title': (lines[0] if lines else '')[:120], 'text': ' '.join(lines)[:700]}
        if links:
            s['links'] = links
        slides.append(s)
    for f in glob.glob(f'{OUT}/sp/ch{n}_*.jpg'):
        os.remove(f)
    for g in range(0, len(ims), PER):
        c = Image.new('RGB', (w, h * PER), 'white')
        for k, im in enumerate(ims[g:g + PER]):
            c.paste(im, (0, k * h))
        name = f'sp/ch{n}_{g // PER:02d}.jpg'
        c.save(f'{OUT}/{name}', quality=80, optimize=True, progressive=True)
        for k in range(len(ims[g:g + PER])):
            slides[g + k]['img'] = f'{name}?v={V}'
            slides[g + k]['k'] = k
    ims[0].resize((960, round(960 * h / w)), Image.LANCZOS).save(f'{OUT}/img/ch{n}.jpg', quality=82)
    shutil.copy(f'{G}/r{n}/g{n}.pdf', f'{OUT}/pdf/NGQA-CT-GenAI-ch{n}.pdf')
    for e in deck['ex']:
        e['slides'] = sorted(b['slide'] for b in site.get('ex', {}).get(e['id'], []))
    deck['slides'] = slides
    deck['toc'] = site['toc']
    deck['cover'] = f'img/ch{n}.jpg?v={V}'
    print(f'ch{n}: {len(slides)} slides, exercises linked:',
          {e['id']: e['slides'] for e in deck['ex']})
json.dump(decks, open(f'{OUT}/decks.json', 'w'), ensure_ascii=False)
