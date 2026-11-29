/* SmartTasks v1.0 — test environment for the CT-GenAI final project (runs in the browser, data in localStorage). */
(() => {
  const $ = s => document.querySelector(s), app = $('#app'), top = $('#top');
  const esc = t => String(t ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const PRI = ['Low', 'Medium', 'High', 'Critical'], STATUS = ['Open', 'In Progress', 'Completed'];
  const ST_HE = { 'Open': 'פתוחה', 'In Progress': 'בביצוע', 'Completed': 'הושלמה' };
  const LOCK_MIN = 15;
  let KEY = 'smarttasks.v1', db, me = null;

  /* ---------- storage ---------- */
  const today = () => { const d = new Date(); d.setHours(0, 0, 0, 0); return d; };
  const iso = d => new Date(d.getTime() - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10);
  const addDays = n => { const d = today(); d.setDate(d.getDate() + n); return iso(d); };
  const dmy = s => s ? s.split('-').reverse().join('/') : '';
  const daysTo = s => Math.round((new Date(s + 'T00:00:00') - today()) / 864e5);
  const uid = () => Math.random().toString(36).slice(2, 10);
  async function hash(p) { const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('st|' + p)); return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join(''); }
  const save = () => localStorage.setItem(KEY, JSON.stringify(db));
  async function seed() {
    const u = async (name, email, pass, role) => ({ id: uid(), name, email, pass: await hash(pass), role, at: Date.now() });
    const sarah = await u('Sarah Cohen', 'sarah@smarttasks.test', 'Manager123', 'manager');
    const john = await u('John Smith', 'john@smarttasks.test', 'Member123', 'user');
    const david = await u('David Levi', 'david@smarttasks.test', 'Member123', 'user');
    const t = (title, desc, due, priority, status, owner, assignee, tags) => ({ id: uid(), title, desc, due, priority, status, owner: owner.id, assignee: assignee ? assignee.id : '', tags, at: Date.now() });
    db = { users: [sarah, john, david], teams: { [sarah.id]: { members: [john.id, david.id], pending: [] } },
      tasks: [t('הכנת דוח רבעוני', 'סיכום נתוני מכירות לרבעון האחרון', addDays(5), 'High', 'Open', sarah, john, ['דוחות']),
        t('תיקון באג בדף התשלום', 'לקוחות מדווחים על שגיאה בשלב התשלום', addDays(0), 'Critical', 'In Progress', sarah, david, ['באג', 'תשלום']),
        t('עדכון מסמך דרישות', 'הוספת דרישות לא פונקציונליות', addDays(1), 'Medium', 'Open', sarah, null, ['תיעוד']),
        t('פגישת צוות שבועית', 'הכנת סדר יום', addDays(-2), 'Low', 'Completed', sarah, null, ['צוות']),
        t('סקירת קוד למודול ההתחברות', 'בדיקת אבטחה של טופס ההתחברות', addDays(3), 'High', 'Open', john, null, ['אבטחה', 'קוד'])],
      notes: [], fails: {}, session: '' };
    save();
  }
  async function load() { try { db = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) { db = null; } if (!db || !db.users || !db.teams) await seed(); me = db.users.find(x => x.id === db.session) || null; }
  const user = id => db.users.find(x => x.id === id);
  const isMgr = () => me && me.role === 'manager';
  const myTeam = () => (db.teams[me.id] = db.teams[me.id] || { members: [], pending: [] });
  const notify = (to, text) => { if (to) { db.notes.push({ id: uid(), to, text, at: Date.now(), read: false }); } };

  /* ---------- validation ---------- */
  const emailOk = e => /^[^\s@]+@[^\s@]+$/.test(e);
  const findByEmail = e => db.users.find(x => x.email === e);

  /* ---------- layout ---------- */
  function chrome(active) {
    if (!me) { top.hidden = true; return; }
    const unread = db.notes.filter(n => n.to === me.id && !n.read).length;
    top.hidden = false;
    top.innerHTML = `<a class="logo" href="#dashboard">SmartTasks</a><nav><a href="#dashboard" class="${active === 'd' ? 'on' : ''}">המשימות שלי</a><a href="#task/new" class="${active === 'n' ? 'on' : ''}">משימה חדשה</a>${isMgr() ? `<a href="#team" class="${active === 't' ? 'on' : ''}">ניהול צוות</a>` : ''}</nav>
      <div class="who"><a class="bell" href="#notifications" title="התראות" aria-label="התראות">🔔${unread ? `<b>${unread}</b>` : ''}</a><span class="hide-m">${esc(me.name)} · ${isMgr() ? 'מנהל צוות' : 'משתמש'}</span><button class="btn g sm" id="out">יציאה</button></div>`;
    $('#out').onclick = () => { db.session = ''; save(); me = null; location.hash = 'login'; };
  }
  const msg = (cls, t) => t ? `<div class="${cls}" role="${cls === 'err' ? 'alert' : 'status'}">${t}</div>` : '';

  /* ---------- auth screens ---------- */
  function login(m) {
    chrome();
    app.innerHTML = `<div class="card auth"><h1>כניסה ל-SmartTasks</h1><p class="s">ניהול משימות אישיות וצוותיות</p>${m || ''}
      <form id="f" novalidate><label>דוא״ל<input name="email" type="email" autocomplete="username" dir="ltr"></label>
      <label>סיסמה<input name="pass" type="password" autocomplete="current-password" dir="ltr"></label>
      <div class="row"><button class="btn" type="submit">כניסה</button><span class="sp"></span><a href="#forgot">שכחתי סיסמה</a></div></form>
      <p style="margin:16px 0 0">אין לך חשבון? <a href="#register">יצירת חשבון</a></p>
      <div class="demo"><b>משתמשי הדגמה</b> — לחיצה על שורה ממלאת את הפרטים בטופס
      <table class="dt"><thead><tr><th>משתמש</th><th>שם משתמש (דוא״ל)</th><th>סיסמה</th></tr></thead><tbody>
      ${[['Sarah Cohen', 'מנהלת צוות', 'sarah@smarttasks.test', 'Manager123'], ['John Smith', 'חבר צוות', 'john@smarttasks.test', 'Member123'], ['David Levi', 'חבר צוות', 'david@smarttasks.test', 'Member123']]
        .map(([n, r, e, pw]) => `<tr data-e="${e}" data-p="${pw}" tabindex="0"><td>${n}<div class="mut" style="font-size:12px">${r}</div></td><td dir="ltr">${e}</td><td dir="ltr">${pw}</td></tr>`).join('')}</tbody></table></div></div>`;
    document.querySelectorAll('.dt tr[data-e]').forEach(tr => { tr.onclick = () => { $('#f').email.value = tr.dataset.e; $('#f').pass.value = tr.dataset.p; $('#f').pass.focus(); }; tr.onkeydown = e => { if (e.key === 'Enter') tr.click(); }; });
    $('#f').onsubmit = async e => {
      e.preventDefault(); const f = e.target, email = f.email.value.trim(), pass = f.pass.value;
      if (!email || !pass) return login(msg('err', 'יש להזין דוא״ל וסיסמה.'));
      const u = findByEmail(email);
      if (!u) return login(msg('err', 'לא קיים משתמש עם כתובת הדוא״ל הזו.'));
      const fl = db.fails[u.id] || { n: 0, until: 0 };
      if (fl.until > Date.now()) return login(msg('err', `החשבון נעול. נסו שוב בעוד ${Math.ceil((fl.until - Date.now()) / 6e4)} דקות.`));
      if (await hash(pass) !== u.pass) {
        fl.n = (fl.until && fl.until <= Date.now()) ? 1 : fl.n + 1; fl.until = 0;
        if (fl.n >= 4) { fl.until = Date.now() + LOCK_MIN * 6e4; fl.n = 0; db.fails[u.id] = fl; save(); return login(msg('err', `בוצעו יותר מדי ניסיונות כושלים. החשבון ננעל ל-${LOCK_MIN} דקות.`)); }
        db.fails[u.id] = fl; save(); return login(msg('err', 'הסיסמה שגויה.'));
      }
      delete db.fails[u.id]; db.session = u.id; me = u; dueSoon(); save(); location.hash = 'dashboard';
    };
  }
  function register(m) {
    chrome();
    app.innerHTML = `<div class="card auth"><h1>יצירת חשבון</h1><p class="s">כל השדות הם שדות חובה</p>${m || ''}
      <form id="f" novalidate><label>שם מלא<input name="name" autocomplete="name"></label>
      <label>דוא״ל<input name="email" type="email" dir="ltr" autocomplete="email"></label>
      <label>סיסמה <span class="mut">לפחות 8 תווים</span><input name="pass" type="password" dir="ltr" autocomplete="new-password"></label>
      <label>סוג חשבון<select name="role"><option value="user">משתמש</option><option value="manager">מנהל צוות</option></select></label>
      <div class="row"><button class="btn" type="submit">יצירת חשבון</button><span class="sp"></span><a href="#login">כבר יש לי חשבון</a></div></form></div>`;
    $('#f').onsubmit = async e => {
      e.preventDefault(); const f = e.target, name = f.name.value.trim(), email = f.email.value.trim(), pass = f.pass.value;
      const errs = [];
      if (!name) errs.push('יש להזין שם מלא.');
      if (!email) errs.push('יש להזין כתובת דוא״ל.'); else if (!emailOk(email)) errs.push('כתובת הדוא״ל אינה תקינה.'); else if (findByEmail(email)) errs.push('כתובת הדוא״ל כבר רשומה במערכת.');
      if (pass.length < 7) errs.push('הסיסמה חייבת להכיל לפחות 8 תווים.');
      if (errs.length) return register(msg('err', errs.join('<br>')));
      const u = { id: uid(), name, email, pass: await hash(pass), role: f.role.value, at: Date.now() };
      db.users.push(u);
      for (const tm of Object.values(db.teams)) { const p = tm.pending.indexOf(email); if (p >= 0) { tm.pending.splice(p, 1); tm.members.push(u.id); notify(u.id, 'הצטרפת לצוות בעקבות הזמנה.'); } }
      db.session = u.id; me = u; save(); location.hash = 'dashboard';
    };
  }
  function forgot(m) {
    chrome();
    app.innerHTML = `<div class="card auth"><h1>שכחתי סיסמה</h1><p class="s">נשלח קישור לאיפוס הסיסמה לכתובת הדוא״ל</p>${m || ''}
      <form id="f" novalidate><label>דוא״ל<input name="email" type="email" dir="ltr"></label><div class="row"><button class="btn" type="submit">שליחת קישור</button><span class="sp"></span><a href="#login">חזרה לכניסה</a></div></form></div>`;
    $('#f').onsubmit = e => { e.preventDefault(); forgot(msg('ok', 'אם הכתובת רשומה במערכת, נשלח אליה קישור לאיפוס הסיסמה. (בסביבת הבדיקות לא נשלח דוא״ל בפועל.)')); };
  }

  /* ---------- tasks ---------- */
  const visible = () => db.tasks.filter(t => isMgr() ? (t.owner === me.id || myTeam().members.includes(t.owner) || myTeam().members.includes(t.assignee)) : (t.owner === me.id || t.assignee === me.id));
  const canEdit = t => t.owner === me.id;
  function dueSoon() {
    for (const t of db.tasks) {
      const who = t.assignee || t.owner, d = daysTo(t.due);
      if (t.status !== 'Completed' && d >= 0 && d <= 1 && !db.notes.some(n => n.to === who && n.task === t.id && n.kind === 'due')) { notify(who, `תאריך היעד של "${t.title}" קרוב (${dmy(t.due)}).`); db.notes[db.notes.length - 1].task = t.id; db.notes[db.notes.length - 1].kind = 'due'; }
    }
  }
  let F = { q: '', status: '', pri: '', until: '' };
  function dashboard() {
    chrome('d');
    app.innerHTML = `<div class="grid"><div class="card"><div class="row"><h2 style="margin:0;font-size:22px">המשימות שלי</h2><span class="sp"></span><a class="btn" href="#task/new" style="text-decoration:none">＋ יצירת משימה</a></div>
      <div class="tools"><input id="q" placeholder="חיפוש לפי כותרת, תיאור או תגית" value="${esc(F.q)}">
      <select id="fs" aria-label="סינון לפי סטטוס"><option value="">כל הסטטוסים</option>${STATUS.map(s => `<option value="${s}" ${F.status === s ? 'selected' : ''}>${ST_HE[s]}</option>`).join('')}</select>
      <select id="fp" aria-label="סינון לפי עדיפות"><option value="">כל העדיפויות</option><option value="Low">Low</option><option value="Medium">Medium</option><option value="High">High</option><option value="critical">Critical</option></select>
      <label style="margin:0;font-weight:500;font-size:13px;display:flex;gap:6px;align-items:center">עד תאריך<input id="fd" type="date" value="${F.until}" style="padding:7px"></label></div>
      <div id="tbl"></div></div><aside class="card ai" id="ai"></aside></div>`;
    $('#fp').value = F.pri;
    const go = () => { F = { q: $('#q').value, status: $('#fs').value, pri: $('#fp').value, until: $('#fd').value }; table(); };
    $('#q').oninput = go; $('#fs').onchange = go; $('#fp').onchange = go; $('#fd').onchange = go;
    table(); summary();
  }
  function table() {
    const q = F.q.trim().toLowerCase();
    let ts = visible().filter(t => !q || t.title.toLowerCase().includes(q) || (t.tags || []).some(g => g.toLowerCase().includes(q)));
    if (F.status) ts = ts.filter(t => t.status === F.status);
    if (F.pri) ts = ts.filter(t => t.priority === F.pri);
    if (F.until) ts = ts.filter(t => t.due < F.until);
    ts.sort((a, b) => a.due.localeCompare(b.due));
    $('#tbl').innerHTML = ts.length ? `<table><thead><tr><th>משימה</th><th>עדיפות</th><th>סטטוס</th><th>תאריך יעד</th><th class="hide-m">אחראי</th><th></th></tr></thead><tbody>${ts.map(t => `<tr>
      <td>${canEdit(t) ? `<a href="#task/${t.id}">${esc(t.title)}</a>` : esc(t.title)}${(t.tags || []).length ? `<div class="mut">${t.tags.map(esc).join(' · ')}</div>` : ''}</td>
      <td><span class="pr ${t.priority}">${t.priority}</span></td>
      <td><select data-st="${t.id}" aria-label="סטטוס">${STATUS.map(s => `<option value="${s}" ${t.status === s ? 'selected' : ''}>${ST_HE[s]}</option>`).join('')}</select></td>
      <td>${dmy(t.due)}${t.status !== 'Completed' && daysTo(t.due) < 0 ? ' <span style="color:var(--red);font-size:13px">באיחור</span>' : ''}</td>
      <td class="hide-m">${esc((user(t.assignee) || user(t.owner) || {}).name || '')}</td>
      <td>${canEdit(t) ? `<button class="btn r sm" data-del="${t.id}">מחיקה</button>` : ''}</td></tr>`).join('')}</tbody></table>` : '<div class="empty">לא נמצאו משימות.</div>';
    document.querySelectorAll('[data-st]').forEach(s => s.onchange = () => { const t = db.tasks.find(x => x.id === s.dataset.st); t.status = s.value; save(); summary(); });
    document.querySelectorAll('[data-del]').forEach(b => b.onclick = () => { const t = db.tasks.find(x => x.id === b.dataset.del); if (confirm(`למחוק את המשימה "${t.title}"?`)) { db.tasks = db.tasks.filter(x => x !== t); save(); table(); summary(); } });
  }
  function summary() {
    const ts = visible();
    const crit = ts.filter(t => t.priority === 'Critical' && t.status !== 'Completed').length;
    const open = ts.length;
    const soon = ts.filter(t => t.status !== 'Completed' && daysTo(t.due) > 0 && daysTo(t.due) <= 2).length;
    $('#ai').innerHTML = `<h3>✨ AI Summary</h3><p class="mut" style="margin:-6px 0 8px">סיכום אוטומטי של המשימות הפתוחות</p>
      <div class="n"><span>משימות קריטיות</span><b>${crit}</b></div><div class="n"><span>משימות פתוחות</span><b>${open}</b></div><div class="n" style="border:0"><span>תאריך יעד קרוב (יומיים)</span><b>${soon}</b></div>
      <p class="mut" style="margin:10px 0 0">${crit ? `כדאי להתחיל מ-${crit} המשימות הקריטיות.` : 'אין משימות קריטיות פתוחות.'}</p>`;
  }
  function aiPriority(title, desc, due) {
    const t = (title + ' ' + desc).toLowerCase(), d = due ? daysTo(due) : 99;
    let p = 'Low';
    if (/באג|תקלה|שגיאה|bug|error|fix|תיקון/.test(t)) p = 'High';
    else if (/לקוח|דוח|customer|report|deadline|הגשה/.test(t)) p = 'Medium';
    if (/דחוף|קריטי|ייצור|קריסה|urgent|critical|production|security|אבטחה/.test(t)) p = 'Critical';
    if (d <= 1 && p !== 'Critical') p = PRI[Math.min(3, PRI.indexOf(p) + 1)];
    return p;
  }
  function form(id, m) {
    const t = id === 'new' ? { title: '', desc: '', due: '', priority: 'Medium', tags: [], assignee: '' } : db.tasks.find(x => x.id === id);
    if (!t) { location.hash = 'dashboard'; return; }
    if (id !== 'new' && !canEdit(t)) return dashboard();
    chrome(id === 'new' ? 'n' : '');
    const people = isMgr() ? db.users.filter(u => u.id !== me.id) : [];
    let sug = '';
    app.innerHTML = `<div class="card" style="max-width:720px;margin:auto"><h2 style="margin:0 0 14px;font-size:22px">${id === 'new' ? 'יצירת משימה' : 'עריכת משימה'}</h2>${m || ''}
      <form id="f" novalidate><label>כותרת<input name="title" value="${esc(t.title)}"></label>
      <label>תיאור <span class="mut">לא חובה</span><textarea name="desc" rows="3">${esc(t.desc)}</textarea></label>
      <div class="f2"><label>תאריך יעד<input name="due" type="date" value="${t.due}"></label>
      <label>עדיפות<select name="priority">${PRI.map(p => `<option ${t.priority === p ? 'selected' : ''}>${p}</option>`).join('')}</select></label></div>
      <div class="row" style="margin:-4px 0 12px"><button type="button" class="btn g sm" id="sg">✨ Suggest Priority with AI</button></div><div id="sgb"></div>
      <label>תגיות <span class="mut">מופרדות בפסיק</span><input name="tags" value="${esc((t.tags || []).join(', '))}"></label>
      ${isMgr() ? `<label>הקצאה לחבר צוות<select name="assignee"><option value="">ללא הקצאה</option>${people.map(u => `<option value="${u.id}" ${t.assignee === u.id ? 'selected' : ''}>${esc(u.name)}</option>`).join('')}</select></label>` : ''}
      <div class="row"><button class="btn" type="submit">שמירה</button><a class="btn g" href="#dashboard" style="text-decoration:none">ביטול</a><span class="sp"></span>${id !== 'new' ? '<button type="button" class="btn r" id="del">מחיקת משימה</button>' : ''}</div></form></div>`;
    const f = $('#f');
    $('#sg').onclick = () => {
      sug = aiPriority(f.title.value, f.desc.value, f.due.value);
      $('#sgb').innerHTML = `<div class="sug"><span>Suggested Priority: <b>${sug.toUpperCase()}</b></span><span class="sp"></span><button type="button" class="btn sm" id="acc">קבלת ההמלצה</button><button type="button" class="btn g sm" id="rej">דחייה</button></div>`;
      $('#acc').onclick = () => { f.priority.value = sug; $('#sgb').innerHTML = `<p class="mut" style="margin:-4px 0 12px">ההמלצה התקבלה: ${sug}</p>`; };
      $('#rej').onclick = () => { $('#sgb').innerHTML = '<p class="mut" style="margin:-4px 0 12px">ההמלצה נדחתה. אפשר לבחור עדיפות ידנית.</p>'; };
    };
    if ($('#del')) $('#del').onclick = () => { db.tasks = db.tasks.filter(x => x !== t); save(); location.hash = 'dashboard'; };
    f.onsubmit = e => {
      e.preventDefault();
      const errs = [];
      if (!f.title.value) errs.push('כותרת היא שדה חובה.');
      if (!f.due.value) errs.push('תאריך יעד הוא שדה חובה.');
      if (errs.length) { const keep = { title: f.title.value, desc: f.desc.value, due: f.due.value, priority: f.priority.value }; form(id, msg('err', errs.join('<br>'))); Object.entries(keep).forEach(([k, v]) => { $('#f')[k].value = v; }); return; }
      const data = { title: f.title.value.trim(), desc: f.desc.value.trim(), priority: sug || f.priority.value, tags: f.tags.value.split(',').map(s => s.trim()).filter(Boolean) };
      const asg = f.assignee ? f.assignee.value : t.assignee;
      if (id === 'new') {
        const nt = { id: uid(), ...data, due: f.due.value, status: 'Open', owner: me.id, assignee: asg, at: Date.now() };
        db.tasks.push(nt); notify(me.id, `משימה חדשה נוצרה: "${nt.title}".`);
        if (asg && asg !== me.id) notify(asg, `${me.name} הקצה לך משימה: "${nt.title}".`);
      } else {
        const was = t.assignee; Object.assign(t, data); t.assignee = asg;
        if (asg && asg !== was) notify(asg, `${me.name} הקצה לך משימה: "${t.title}".`);
      }
      save(); location.hash = 'dashboard';
    };
  }

  /* ---------- team ---------- */
  function team(m) {
    if (!isMgr()) { chrome(); app.innerHTML = '<div class="card auth"><h1>אין הרשאה</h1><p class="s">ניהול צוות זמין למנהלי צוות בלבד.</p><a href="#dashboard">חזרה למשימות</a></div>'; return; }
    chrome('t');
    const tm = myTeam(), mem = tm.members.map(user).filter(Boolean);
    app.innerHTML = `<div class="grid"><div class="card"><h2 style="margin:0 0 12px;font-size:22px">חברי הצוות</h2>
      <ul class="l">${mem.length ? mem.map(u => `<li><b>${esc(u.name)}</b><span class="mut" dir="ltr">${esc(u.email)}</span></li>`).join('') : '<li class="mut">אין עדיין חברי צוות.</li>'}</ul>
      ${tm.pending.length ? `<h3 style="font-size:16px;margin:18px 0 6px">הזמנות שממתינות להרשמה</h3><ul class="l">${tm.pending.map(e => `<li class="mut" dir="ltr">${esc(e)}</li>`).join('')}</ul>` : ''}</div>
      <aside class="card"><h3 style="margin:0 0 10px">הזמנת משתמש</h3>${m || ''}<form id="f" novalidate><label>דוא״ל<input name="email" type="email" dir="ltr"></label><button class="btn" type="submit">שליחת הזמנה</button></form></aside></div>`;
    $('#f').onsubmit = e => {
      e.preventDefault(); const email = e.target.email.value.trim();
      if (!emailOk(email)) return team(msg('err', 'כתובת הדוא״ל אינה תקינה.'));
      const u = findByEmail(email);
      if (u && u.id === me.id) return team(msg('err', 'אי אפשר להזמין את עצמך.'));
      if (u) { tm.members.push(u.id); notify(u.id, `${me.name} הוסיף/ה אותך לצוות.`); save(); return team(msg('ok', `ההזמנה נשלחה ל-${esc(u.name)}, והמשתמש נוסף לצוות.`)); }
      if (!tm.pending.includes(email)) tm.pending.push(email);
      save(); team(msg('ok', 'ההזמנה נשלחה. המשתמש יצורף לצוות אחרי שיירשם.'));
    };
  }
  function notifications() {
    chrome();
    const ns = db.notes.filter(n => n.to === me.id).sort((a, b) => b.at - a.at);
    app.innerHTML = `<div class="card" style="max-width:720px;margin:auto"><h2 style="margin:0 0 12px;font-size:22px">התראות</h2><ul class="l">${ns.length ? ns.map(n => `<li class="${n.read ? '' : 'unread'}"><span>${esc(n.text)}</span><span class="sp"></span><span class="mut">${new Date(n.at).toLocaleString('he-IL', { dateStyle: 'short', timeStyle: 'short' })}</span></li>`).join('') : '<li class="mut">אין התראות.</li>'}</ul></div>`;
    ns.forEach(n => n.read = true); save();
  }

  /* ---------- router ---------- */
  function route() {
    const [r, a] = (location.hash.slice(1) || '').split('/');
    if (!me && !['login', 'register', 'forgot'].includes(r)) { if (r !== 'login') { location.hash = 'login'; return; } }
    if (me && ['login', 'register', ''].includes(r)) { location.hash = 'dashboard'; return; }
    window.scrollTo(0, 0);
    ({ login, register, forgot, dashboard, team, notifications, task: () => form(a || 'new') }[r] || (() => { location.hash = me ? 'dashboard' : 'login'; }))();
  }
  $('#reset').onclick = async () => { if (confirm('לאפס את כל נתוני סביבת הבדיקות (משתמשים, משימות והתראות) למצב ההתחלתי?')) { localStorage.removeItem(KEY); await load(); location.hash = 'login'; route(); } };
  (async () => {
    try { const A = window.NGQAAuth, i = A && A.info(await A.session()); if (i && i.email) KEY = 'smarttasks.v1.' + (await hash(i.email.toLowerCase())).slice(0, 12); } catch (e) {}
    await load(); addEventListener('hashchange', route); route();
  })();
})();
