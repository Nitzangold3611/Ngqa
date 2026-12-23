/* NGQA admin — import students from a CSV file (v3.16).
   One row per student: email, name, phone, until (end date), and one column per course with the access level
   ("חומרים" = slides and materials, "מלא" = + recorded lessons, empty = no access).
   New students get an invitation e-mail; existing students can get their access updated. */
(() => {
  const $ = id => document.getElementById(id);
  const NAMES = { ctfl: 'CTFL 4.0', genai: 'CT-GenAI', sql: 'SQL', ste: 'CT-STE', ai: 'CT-AI', mat: 'CT-MAT', jobs: 'מחפשי עבודה', agents: 'AI Agents' };
  const CS = Object.keys(NAMES);
  const esc = t => String(t ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const toast = (t, bad) => window.boToast && window.boToast(t, bad);
  const api = (m, b) => window.boApi(m, b);
  const rec = () => (window.boRec ? window.boRec() : ['genai']);

  /* ---------- header and value aliases ---------- */
  const norm = s => String(s || '').trim().toLowerCase().replace(/["'״׳]/g, '').replace(/[\s_\-.]+/g, '');
  const HEAD = { email: ['email', 'mail', 'דואל', 'מייל', 'אימייל', 'דואר', 'כתובתמייל'], name: ['name', 'fullname', 'שם', 'שםמלא'], phone: ['phone', 'mobile', 'טלפון', 'נייד', 'פלאפון'],
    until: ['until', 'expires', 'enddate', 'תוקף', 'תוקףעד', 'בתוקףעד', 'עדתאריך', 'תאריךסיום', 'סיום'] };
  for (const c of CS) HEAD[c] = [c, norm(NAMES[c])];
  HEAD.ctfl.push('ctfl40', 'יסודות'); HEAD.genai.push('ctgenai', 'gen'); HEAD.ste.push('ctste', 'סייבר'); HEAD.ai.push('ctai'); HEAD.mat.push('ctmat', 'מובייל'); HEAD.jobs.push('סדנה', 'מחפשיעבודה'); HEAD.agents.push('aiagents', 'סוכנים');
  const LV = { materials: ['חומרים', 'מצגות', 'מצגותוחומרים', 'materials', 'm', 'slides', '1', 'כן', 'yes', 'v', 'x', '✓'], full: ['מלא', 'full', 'f', 'הקלטות', 'כולל הקלטות', 'כוללהקלטות', 'recordings', '2'] };
  function level(v) { const n = norm(v); if (!n) return 'none'; for (const [k, a] of Object.entries(LV)) if (a.map(norm).includes(n)) return k; return null; }
  function date(v) {
    const s = String(v || '').trim(); if (!s) return '';
    let m = s.match(/^(\d{4})-(\d{1,2})-(\d{1,2})$/); if (m) return `${m[1]}-${m[2].padStart(2, '0')}-${m[3].padStart(2, '0')}`;
    m = s.match(/^(\d{1,2})[./-](\d{1,2})[./-](\d{2,4})$/); if (m) { const y = m[3].length === 2 ? '20' + m[3] : m[3]; return `${y}-${m[2].padStart(2, '0')}-${m[1].padStart(2, '0')}`; }
    return null;
  }
  const okDate = d => { if (!d) return true; const t = Date.parse(d + 'T00:00:00Z'); return !isNaN(t) && new Date(t).toISOString().slice(0, 10) === d; };

  /* ---------- CSV parsing (comma / semicolon / tab, quotes, UTF-8 or Windows-1255 from Excel) ---------- */
  function decode(buf) {
    try { return new TextDecoder('utf-8', { fatal: true }).decode(buf).replace(/^﻿/, ''); }
    catch (e) { return new TextDecoder('windows-1255').decode(buf); }
  }
  function parse(text) {
    const first = text.split(/\r?\n/)[0] || '';
    const d = [',', ';', '\t'].sort((a, b) => first.split(b).length - first.split(a).length)[0];
    const rows = []; let row = [], f = '', q = false;
    for (let i = 0; i < text.length; i++) {
      const c = text[i];
      if (q) { if (c === '"') { if (text[i + 1] === '"') { f += '"'; i++; } else q = false; } else f += c; }
      else if (c === '"') q = true;
      else if (c === d) { row.push(f); f = ''; }
      else if (c === '\n' || c === '\r') { if (c === '\r' && text[i + 1] === '\n') i++; row.push(f); rows.push(row); row = []; f = ''; }
      else f += c;
    }
    if (f !== '' || row.length) { row.push(f); rows.push(row); }
    return rows.filter(r => r.some(x => String(x).trim()));
  }

  /* ---------- rows → plan ---------- */
  let plan = [];
  function build(rows) {
    if (rows.length < 2) return { error: 'הקובץ ריק או שיש בו רק שורת כותרות.' };
    const head = rows[0].map(norm), col = {};
    for (const [k, al] of Object.entries(HEAD)) { const i = head.findIndex(h => al.map(norm).includes(h)); if (i >= 0) col[k] = i; }
    if (col.email == null) return { error: 'לא נמצאה עמודת מייל. בשורה הראשונה צריכה להיות עמודה בשם email (או "מייל").' };
    const cs = CS.filter(c => col[c] != null);
    if (!cs.length) return { error: 'לא נמצאה אף עמודה של קורס. שמות העמודות: ' + CS.join(', ') };
    const users = window.boUsers ? window.boUsers() : [], seen = new Set(), recs = rec();
    const out = rows.slice(1).map((r, k) => {
      const g = n => col[n] != null ? String(r[col[n]] || '').trim() : '';
      const p = { line: k + 2, email: g('email').toLowerCase(), name: g('name'), phone: g('phone'), until: date(g('until')), acc: {}, errs: [], warn: [] };
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(p.email)) p.errs.push('מייל לא תקין');
      else if (seen.has(p.email)) p.errs.push('המייל מופיע יותר מפעם אחת בקובץ'); else seen.add(p.email);
      if (p.until === null || !okDate(p.until)) { p.errs.push('תאריך תוקף לא תקין'); p.until = ''; }
      else if (p.until && p.until <= new Date().toISOString().slice(0, 10)) p.warn.push('תאריך התוקף כבר עבר');
      if (p.phone && !/^\+?[\d\s()-]{9,16}$/.test(p.phone)) p.errs.push('טלפון לא תקין');
      for (const c of cs) {
        const lv = level(g(c));
        if (lv === null) p.errs.push(`${NAMES[c]}: ערך לא מוכר "${g(c)}"`);
        else if (lv === 'full' && !recs.includes(c)) p.errs.push(`${NAMES[c]}: אין בקורס שיעורים מוקלטים — אפשר רק "חומרים"`);
        else if (lv !== 'none') p.acc[c] = lv;
      }
      const ex = users.find(u => (u.email || '').toLowerCase() === p.email);
      p.user = ex || null;
      if (ex && ex.roles.includes('admin')) p.errs.push('זה חשבון מנהל — לא משנים אותו מכאן');
      if (!p.errs.length && !Object.keys(p.acc).length && !ex) p.warn.push('לא סומן אף קורס — יוזמן בלי גישה');
      p.status = p.errs.length ? 'err' : ex ? 'upd' : 'new';
      return p;
    });
    return { rows: out, cs };
  }

  /* ---------- dialog ---------- */
  const CSS = `#impD{width:min(980px,96vw);max-height:92vh}#impD .drop{border:2px dashed var(--line);border-radius:14px;padding:22px;text-align:center;cursor:pointer;color:var(--mute)}
#impD .drop.on,#impD .drop:hover{border-color:var(--teal);color:var(--ink)}#impD .drop b{display:block;color:var(--ink);font-size:16px;margin-bottom:4px}
#impD .help{font-size:13.5px;color:var(--mute);background:var(--soft);border-radius:12px;padding:10px 14px;margin:0 0 12px;line-height:1.6}#impD .help code{direction:ltr;unicode-bidi:embed}
#impD .sum{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}#impD .sum span{border-radius:999px;padding:3px 12px;font-size:13.5px;font-weight:700;background:var(--soft)}
#impD .sum .sn{background:#d9f5e8;color:#11643f}#impD .sum .su{background:#e0f2fe;color:#075985}#impD .sum .se{background:#fde2e1;color:#9b1c1c}
#impD .tw{max-height:46vh;overflow:auto;border:1px solid var(--line);border-radius:12px}#impD table{width:100%;border-collapse:collapse;font-size:13.5px}
#impD th{position:sticky;top:0;background:var(--card);text-align:start;font-size:12.5px;color:var(--mute);padding:7px 8px;border-bottom:1px solid var(--line)}
#impD td{padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}#impD td.e{direction:ltr;text-align:left}
#impD .ch{display:inline-block;font-size:12px;font-weight:700;border-radius:999px;padding:1px 8px;margin:1px;background:var(--soft)}#impD .ch.f{background:#ede9fe;color:#5b21b6}
#impD .st{font-size:12.5px;font-weight:700;white-space:nowrap}#impD .st.new{color:#11643f}#impD .st.upd{color:#075985}#impD .st.err{color:#9b1c1c}#impD .st.done{color:#11643f}
#impD .why{font-size:12.5px;color:#9b1c1c}#impD .wr{font-size:12.5px;color:#92400e}#impD .bar{height:8px;border-radius:99px;background:var(--soft);overflow:hidden;margin:10px 0}#impD .bar i{display:block;height:100%;width:0;background:var(--teal);transition:width .2s}
#impD .opts{display:flex;gap:18px;flex-wrap:wrap;margin:6px 0 4px}`;
  function dlg() {
    let d = $('impD'); if (d) return d;
    const st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
    d = document.createElement('dialog'); d.id = 'impD'; document.body.appendChild(d); return d;
  }
  function template() {
    const recs = rec();
    const head = ['email', 'name', 'phone', 'until', ...CS];
    const ex = [['dana@example.com', 'דנה כהן', '0501234567', '31/12/2027', ...CS.map(c => c === 'ctfl' ? 'חומרים' : c === 'genai' && recs.includes('genai') ? 'מלא' : '')],
      ['yossi@example.com', 'יוסי לוי', '', '', ...CS.map(c => c === 'genai' ? 'חומרים' : c === 'sql' ? 'חומרים' : '')]];
    const csv = '﻿' + [head, ...ex].map(r => r.map(x => /[",\n]/.test(x) ? `"${x.replace(/"/g, '""')}"` : x).join(',')).join('\r\n');
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' })); a.download = 'NGQA-students-template.csv'; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  }
  function open() {
    const d = dlg(), recs = rec();
    d.innerHTML = `<h3>ייבוא תלמידים מקובץ CSV</h3><p>שורה לכל תלמיד. תלמידים חדשים יקבלו מייל הזמנה, ולתלמידים קיימים אפשר לעדכן את הגישה.</p>
      <div class="help"><b>מבנה הקובץ:</b> בשורה הראשונה — שמות העמודות: <code>email</code> (חובה), <code>name</code>, <code>phone</code>, <code>until</code> (תוקף, למשל 31/12/2027 — ריק = ללא הגבלה), ועמודה לכל קורס:
        <code>${CS.join('</code>, <code>')}</code> — מספיק לכלול רק את הקורסים הרלוונטיים.<br>בעמודת קורס כותבים <b>חומרים</b> (מצגות וחומרים)${recs.length ? `, <b>מלא</b> (כולל שיעורים מוקלטים — רק ב-${recs.map(c => NAMES[c]).join(', ')})` : ''}, או משאירים ריק.
        אפשר לשמור מ-Excel כ-CSV. <a href="#" id="impT">הורדת קובץ לדוגמה</a></div>
      <div class="drop" id="impZ" tabindex="0"><b>בחירת קובץ CSV</b>או גרירה לכאן</div><input type="file" id="impF" accept=".csv,text/csv,text/plain" hidden>
      <div id="impR"></div><div class="acts" style="margin-top:12px"><button class="btn ghost" type="button" id="impX">סגירה</button></div>`;
    $('impT').onclick = e => { e.preventDefault(); template(); };
    const z = $('impZ'), f = $('impF');
    z.onclick = () => f.click(); z.onkeydown = e => { if (e.key === 'Enter') f.click(); };
    z.ondragover = e => { e.preventDefault(); z.classList.add('on'); }; z.ondragleave = () => z.classList.remove('on');
    z.ondrop = e => { e.preventDefault(); z.classList.remove('on'); if (e.dataTransfer.files[0]) read(e.dataTransfer.files[0]); };
    f.onchange = () => { if (f.files[0]) read(f.files[0]); };
    $('impX').onclick = () => d.close();
    d.showModal();
  }
  async function read(file) {
    if (file.size > 2e6) { $('impR').innerHTML = '<p class="why">הקובץ גדול מדי (עד 2MB).</p>'; return; }
    const r = build(parse(decode(await file.arrayBuffer())));
    if (r.error) { $('impR').innerHTML = `<p class="why" style="margin-top:12px">${esc(r.error)}</p>`; return; }
    plan = r.rows; preview(file.name, r.cs);
  }
  function chips(p) { return Object.entries(p.acc).map(([c, lv]) => `<span class="ch ${lv === 'full' ? 'f' : ''}">${NAMES[c]}${lv === 'full' ? ' · מלא' : ''}</span>`).join('') || '<span class="mut" style="font-size:12.5px">—</span>'; }
  const ST = { new: 'חדש — יוזמן', upd: 'קיים — עדכון גישה', err: 'שגיאה', skip: 'דילוג', done: '✓ בוצע', fail: '✗ נכשל' };
  function preview(name, cs) {
    const n = plan.filter(p => p.status === 'new').length, u = plan.filter(p => p.status === 'upd').length, e = plan.filter(p => p.status === 'err').length;
    $('impR').innerHTML = `<div class="sum"><span>${esc(name)} · ${plan.length} שורות</span><span class="sn">${n} חדשים</span><span class="su">${u} קיימים</span>${e ? `<span class="se">${e} עם שגיאות — לא ייובאו</span>` : ''}</div>
      ${u ? `<div class="opts"><label class="opt"><input type="checkbox" id="impU" checked> לעדכן את הגישה של תלמידים קיימים לפי הקובץ</label><label class="opt"><input type="checkbox" id="impC"> לסגור לתלמידים קיימים קורסים שהשאירו ריקים בקובץ</label></div><p style="margin:0 0 8px;font-size:12.5px">בלי הסימון השני, תא ריק לא משנה כלום אצל תלמיד קיים — רק פותחים או משנים רמה ותוקף לקורסים שמולאו.</p>` : ''}
      <div class="tw"><table><thead><tr><th>שורה</th><th>מייל</th><th>שם</th><th>קורסים</th><th>תוקף</th><th>מצב</th></tr></thead><tbody>${plan.map((p, i) => `<tr id="ir${i}">
        <td>${p.line}</td><td class="e">${esc(p.email)}</td><td>${esc(p.name || (p.user && p.user.name) || '')}</td><td>${chips(p)}</td><td>${p.until ? p.until.split('-').reverse().join('/') : 'ללא הגבלה'}</td>
        <td><span class="st ${p.status}">${ST[p.status]}</span>${p.errs.map(x => `<div class="why">${esc(x)}</div>`).join('')}${p.warn.map(x => `<div class="wr">${esc(x)}</div>`).join('')}</td></tr>`).join('')}</tbody></table></div>
      <div class="bar" id="impB2" hidden><i></i></div>
      <div class="acts" style="margin-top:12px"><button class="btn pri" type="button" id="impGo" ${n + u ? '' : 'disabled'}>ייבוא ${n + u} תלמידים</button></div>`;
    plan.cs = cs;
    $('impGo').onclick = run;
  }
  async function run() {
    const upd = !$('impU') || $('impU').checked, close = !!($('impC') && $('impC').checked), todo = plan.filter(p => p.status === 'new' || (p.status === 'upd' && upd));
    const nNew = todo.filter(p => p.status === 'new').length;
    if (!todo.length) return;
    if (!confirm(`לייבא ${todo.length} תלמידים?${nNew ? `\n${nNew} תלמידים חדשים יקבלו מייל הזמנה.` : ''}`)) return;
    const go = $('impGo'); go.disabled = true; $('impX').disabled = true; const bar = $('impB2'); bar.hidden = false;
    let ok = 0, bad = 0, k = 0;
    for (const p of plan) if (p.status === 'upd' && !upd) p.status = 'skip';
    for (const p of todo) {
      const i = plan.indexOf(p), cell = document.querySelector(`#ir${i} .st`);
      cell.textContent = 'מעבד…';
      try {
        if (p.status === 'new') {
          const roles = []; for (const [c, lv] of Object.entries(p.acc)) { roles.push(c); if (lv === 'full') roles.push(c + '-rec'); }
          await api('POST', { action: 'invite', email: p.email, name: p.name, phone: p.phone, roles, until: p.until });
        } else {
          for (const c of plan.cs) {
            if (!p.acc[c] && !close) continue;
            const lv = p.acc[c] || 'none', cur = p.user.roles.includes(c + '-rec') ? 'full' : p.user.roles.includes(c) ? 'materials' : 'none';
            const a = (p.user.access && p.user.access[c]) || {};
            if (lv === cur && (lv === 'none' || (a.m || '') === p.until)) continue;
            await api('POST', { action: 'access', id: p.user.id, course: c, level: lv, m: lv === 'none' ? '' : p.until, r: lv === 'full' ? p.until : '', note: a.note || 'ייבוא מקובץ' });
          }
        }
        p.status = 'done'; ok++; cell.className = 'st done'; cell.textContent = ST.done;
      } catch (x) { p.status = 'fail'; bad++; cell.className = 'st err'; cell.textContent = ST.fail; cell.insertAdjacentHTML('afterend', `<div class="why">${esc(x.message)}</div>`); }
      k++; bar.firstElementChild.style.width = Math.round(100 * k / todo.length) + '%';
      await new Promise(r => setTimeout(r, 250));
    }
    $('impX').disabled = false;
    go.textContent = bad ? `הסתיים: ${ok} הצליחו, ${bad} נכשלו` : `הסתיים: ${ok} תלמידים יובאו`;
    toast(bad ? `הייבוא הסתיים עם ${bad} שגיאות` : `${ok} תלמידים יובאו`, !!bad);
    try { await window.boReload(); } catch (e) {}
  }
  document.addEventListener('click', e => { if (e.target.closest && e.target.closest('#impB')) open(); });
  window.boImport = { parse, build, level, date, decode };
})();
