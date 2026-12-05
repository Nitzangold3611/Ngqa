"""CTFL 4.0 practice-question bank deck (deck 11): 366 questions from testyourself_translated_ctfl_40_questions.xlsx,
sorted by learning objective, each with a question slide and an answer slide that explains every option.
Explanations and syllabus-based corrections are in w01..w09.py (FIX = changes to the question, WHYFIX = replaced explanations).
Writes /home/claude/cfx/spec/ch11.jsonl and fixes.json (list of corrected questions)."""
import json, re, os, sys
D = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(f'{D}/qs.json'))
X, FIX, WHYFIX = [], {}, {}
def x(t, *w): X.append((t, list(w)))
for i in range(1, 10):
    exec(open(f'{D}/w0{i}.py').read())
assert len(X) == len(S) == 366, (len(X), len(S))
L5 = 'ABCDE'
fixed = []
for n, q in enumerate(S, 1):
    f = FIX.get(n, {})
    for k, v in f.get('opts', {}).items(): q['opts'][k] = v
    if 'q_replace' in f:
        a, b = f['q_replace']; assert a in q['q'], (n, a); q['q'] = q['q'].replace(a, b)
    if 'ans' in f: q['ans'] = f['ans']
    if f: fixed.append(n)
    q['opts'] = [re.sub(r'^(\d+)\.0$', r'\1', o) for o in q['opts']]
    t, w = X[n - 1]
    for k, v in WHYFIX.get(n, {}).items(): w[k] = v
    ans = [L5.index(c.strip()) for c in q['ans'].split(',')]
    assert len(w) == len(q['opts']), (n, len(w), len(q['opts']))
    ok = [i for i, s in enumerate(w) if s.startswith('נכון')]
    assert ok == ans, (n, ok, ans)
    q['title'], q['why'], q['ansi'] = t, w, ans

ROM = r'(?:i|ii|iii|iv|v|1|2|3|4|5)'
def split_stem(text):
    if not re.search(r'(?:^|[\s:?.;])(i|1)\.\s', text) and re.search(r'\si\s', text) and re.search(r';\s*ii\s', text):
        text = re.sub(r'(^|[\s:;])(i|ii|iii|iv|v)\s(?=\S)', lambda m: m.group(1) + m.group(2) + '. ', text)
    m = re.search(r'(?:^|[\s:?.;])(i|1)\.\s', text)
    if not m or not re.search(r'\s(ii|2)\.\s', text): return text, None
    head = text[:m.start() + (0 if text[m.start()] not in ' :?.;' else 1)].strip()
    body = text[m.start():].strip(' :;')
    items = [s.strip(' ;') for s in re.split(r'[\s;]+(?=' + ROM + r'\.\s)', body) if s.strip(' ;')]
    tail = ''
    mt = re.search(r'[.?]\s+((?:אילו|איזו|איזה|מה|כמה)[^.]*\?)\s*$', items[-1])
    if mt: tail = mt.group(1); items[-1] = items[-1][:mt.start() + 1].strip()
    q = (head + (' ' + tail if tail else '')).strip()
    return q, items

_M = re.compile(r'[A-Za-z\d(][\w\s.,+\-−×*/=^()$%:<>≤≥€]*?[=×<>≤≥][\w\s.,+\-−×*/=^()$%:<>≤≥€]*[\w)$%]', re.A)
def mw(t):
    return _M.sub(lambda m: '‎' + m.group(0).rstrip().replace(' ', '‎ ‎') + '‎' + (' ' if m.group(0).endswith(' ') else ''), t)
rl = lambda t: ('‏' + t) if t[:1].isascii() and t[:1].isalnum() else t
CH = {1: 'יסודות הבדיקות', 2: 'בדיקות לאורך מחזור החיים', 3: 'בדיקות סטטיות', 4: 'ניתוח ועיצוב בדיקות', 5: 'ניהול פעילויות הבדיקה', 6: 'כלי בדיקה'}
out = [{"L": "cover", "tag": "CTFL 4.0 · Practice Questions", "t": "366 שאלות תרגול",
        "en": "ISTQB® Certified Tester Foundation Level v4.0 — Practice Question Bank", "objh": "איך לעבוד עם המצגת",
        "obj": ["366 שאלות לפי סדר הסילבוס — כל ששת הפרקים", "לכל שאלה שקף שאלה ואחריו שקף תשובה",
                "בשקף התשובה מוסבר מדוע כל אפשרות נכונה או שגויה", "חלק מהשאלות דורשות בחירת שתי תשובות",
                "ליד כל שאלה: סעיף הסילבוס ורמת K"], "k": ""}]
for n, q in enumerate(S, 1):
    multi = len(q['ansi']) == 2
    qt, stem = split_stem(q['q'])
    base = {"L": "mcq", "k": f"שאלה {n} · סעיף {q['lo']} · {q['k']}", "t": f"שאלה {n} — {q['title']}",
            "q": rl(mw(qt)), "opts": [rl(mw(o)) for o in q['opts']], "pick": 'בחרו שתי תשובות' if multi else 'בחרו תשובה אחת',
            "chap": int(q['lo'].split('.')[0])}
    if stem: base['stem'] = ['  ' + mw(s) for s in stem]
    out.append(dict(base))
    a = dict(base); a['ans'] = q['ansi']; a['why'] = [mw(w) for w in q['why']]; a['exp'] = q['why'][q['ansi'][0]].split(' — ', 1)[1]
    a['t'] = f"שאלה {n} — תשובה"; out.append(a)
out.append({"L": "summary", "k": "366 שאלות תרגול · סיכום", "t": "כל הכבוד — סיימתם!", "sub": "לפני המבחן", "items": [
    {"h": "קראו בעיון", "x": "שימו לב ל\"אינו\", \"הטוב ביותר\" ו\"בחרו שתי תשובות\""},
    {"h": "חלוקת זמן", "x": "40 שאלות ב-60 דקות — דלגו על שאלה קשה וחזרו אליה"},
    {"h": "טכניקות", "x": "מחלקות שקילות, ערכי גבול, טבלאות החלטה ומעברי מצבים"},
    {"h": "מונחים", "x": "טעות, פגם וכשל; בדיקות אישור תיקון מול רגרסיה"},
    {"h": "חישובים", "x": "הערכת שלוש נקודות: E = (a + 4m + b) / 6"},
    {"h": "ציון עובר", "x": "65% — לפחות 26 תשובות נכונות"}]})
for j, s in enumerate(out, 1): s['i'] = j
os.makedirs('/home/claude/cfx/spec', exist_ok=True)
open('/home/claude/cfx/spec/ch11.jsonl', 'w').write('\n'.join(json.dumps(s, ensure_ascii=False) for s in out) + '\n')
json.dump(fixed, open(f'{D}/fixes.json', 'w'))
print(len(out), 'slides; corrected questions:', fixed)
