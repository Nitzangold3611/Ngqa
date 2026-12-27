// Live classroom games (v3.22): quiz (Kahoot-style), hunt (find the AI's errors), race (solve with an AI tool).
// A Functions-v2 function: only v2 functions get the uncached Blobs URL, so reads here are strongly consistent
// (Lambda-style functions read an edge copy that can lag up to a minute — far too slow for a live game).
// One room = Blobs keys  live-<room> (state, written by the host only), live-<room>-r (roster),
// live-<room>-p-<pid> (one player's answers, written only by that player). No key has two concurrent writers
// except the roster, which joins re-check and repair.
// Players poll GET /api/live/state/<ROOM> (CDN-cached ~1 s, so a class costs about one call per second);
// everything else is POST /api/live {op, ...}.
// A game left open is closed after 3 hours (phase 'end', final boards saved, auto: true): on the next request to the
// room, and by the hourly sweep in live-sweep.mjs, which walks the index of open rooms (live-index).
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import SETS from './live_sets.json' with { type: 'json' };

export const config = { path: ['/api/live', '/api/live/state/:room'] };

const STORE = 'site:ngqa-live';
function blobCtx() {
  if (process.env.BLOBS_DIR) return { dir: process.env.BLOBS_DIR };
  const raw = globalThis.netlifyBlobsContext || process.env.NETLIFY_BLOBS_CONTEXT;
  if (!raw) throw new Error('אחסון הנתונים (Netlify Blobs) לא זמין');
  const d = JSON.parse(Buffer.from(raw, 'base64').toString('utf8'));
  return { url: d.uncachedEdgeURL || d.edgeURL, token: d.token, site: d.siteID };
}
function store() {
  const c = blobCtx();
  const call = async (method, key, body) => {
    const u = `${c.url.replace(/\/$/, '')}/${c.site}/${STORE}/${key}`;
    for (let i = 0; i < 4; i++) {
      const r = await fetch(u, { method, headers: { authorization: 'Bearer ' + c.token }, body });
      if (r.status === 429 || r.status >= 500) { await new Promise(s => setTimeout(s, 150 * 2 ** i)); continue; }
      return r;
    }
    throw new Error('האחסון לא זמין כרגע, נסו שוב');
  };
  return {
    async get(key) {
      if (c.dir) { try { return JSON.parse(fs.readFileSync(path.join(c.dir, key + '.json'), 'utf8')); } catch (e) { return null; } }
      const r = await call('GET', key);
      if (r.status === 404) return null;
      if (!r.ok) throw new Error('קריאה מהאחסון נכשלה (' + r.status + ')');
      const t = await r.text(); try { return t ? JSON.parse(t) : null; } catch (e) { return null; }
    },
    async set(key, v) {
      const s = JSON.stringify(v);
      if (c.dir) { fs.mkdirSync(c.dir, { recursive: true }); fs.writeFileSync(path.join(c.dir, key + '.json'), s); return; }
      const r = await call('PUT', key, s);
      if (!r.ok) throw new Error('שמירה באחסון נכשלה (' + r.status + ')');
    }
  };
}

const H = { 'Content-Type': 'application/json; charset=utf-8' };
const out = (code, body, extra) => new Response(JSON.stringify(body), { status: code, headers: { ...H, 'Cache-Control': 'no-store', ...(extra || {}) } });
const ALPHA = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
const rnd = n => Array.from(crypto.randomBytes(n), b => ALPHA[b % ALPHA.length]).join('');
const tok = () => crypto.randomBytes(18).toString('base64url');
const okRoom = r => typeof r === 'string' && /^[A-Z0-9]{5}$/.test(r);
const okPid = p => typeof p === 'string' && /^[a-z0-9]{8}$/.test(p);
const clean = (s, n) => String(s || '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, n);
const K = room => 'live-' + String(room).toLowerCase();
const TTL = 8 * 3600 * 1000;
const OPEN_MAX = 3 * 3600 * 1000;   // games not closed by the host are closed automatically after this
const IDX = 'live-index';
const TYPES = ['h', 'r', 'b'];
const now = () => Date.now();

function publicItem(game, it) {
  if (game === 'quiz') return { q: it.q, opts: it.opts, lo: it.lo };
  if (game === 'hunt') return { t: it.t, task: it.task, ctx: it.ctx, lines: it.lines, flow: !!it.flow };
  return { t: it.t, text: it.text, data: it.data || '', hint: it.hint };
}
function solution(game, it) {
  if (game === 'quiz') return { ans: it.ans, why: it.why };
  if (game === 'hunt') return { err: it.err };
  return { accept: it.accept[0], why: it.why };
}
const norm = s => String(s || '').trim().toLowerCase().replace(/[\s$₪"'׳״]/g, '').replace(/,/g, '.').replace(/\.$/, '');
function raceOk(it, text) {
  const t = norm(text);
  if (!t) return false;
  if (typeof it.num === 'number') { const v = parseFloat(t); return !isNaN(v) && Math.abs(v - it.num) <= (it.tol || 0); }
  return it.accept.map(norm).includes(t);
}
function huntScore(it, flags) {
  let s = 0, found = 0, typed = 0, wrong = 0;
  for (const [ln, ty] of Object.entries(flags || {})) {
    const e = it.err[ln];
    if (e) { s += 100; found++; if (ty === e.type) { s += 50; typed++; } } else { s -= 50; wrong++; }
  }
  return { pts: Math.max(0, s), found, typed, wrong };
}

function pubState(st) {
  const set = SETS[st.game], it = st.i >= 0 ? set.items[st.i] : null;
  const p = { room: st.room, game: st.game, title: set.title, mode: st.mode, teams: st.teams, phase: st.phase, i: st.i, total: set.items.length,
    openedAt: st.openedAt || 0, limit: st.limit || set.limit, now: now(), v: st.v, players: st.count || 0 };
  if (st.next) p.next = st.next;
  if (st.auto) p.auto = true;
  if (it && st.phase !== 'lobby') p.item = publicItem(st.game, it);
  if (st.phase === 'reveal' || st.phase === 'end') { p.sol = it ? solution(st.game, it) : null; p.stats = st.stats || null; p.board = st.board || []; p.tboard = st.tboard || []; }
  return p;
}

async function roster(S, room) { return (await S.get(K(room) + '-r')) || { p: {} }; }
async function loadPlayers(S, room) {
  const r = await roster(S, room);
  const ids = Object.keys(r.p);
  const docs = await Promise.all(ids.map(id => S.get(K(room) + '-p-' + id).catch(() => null)));
  return ids.map((id, k) => docs[k] && { id, ...docs[k] }).filter(Boolean);
}
function boards(st, players) {
  const board = players.map(p => ({ name: p.name, team: p.team || '', score: p.score || 0 })).sort((a, b) => b.score - a.score);
  let tboard = [];
  if (st.teams && st.teams.length) {
    tboard = st.teams.map(t => { const m = board.filter(b => b.team === t); return { team: t, n: m.length, score: m.length ? Math.round(m.reduce((a, b) => a + b.score, 0) / m.length) : 0 }; })
      .filter(t => t.n).sort((a, b) => b.score - a.score);
  }
  return { board: board.slice(0, 50), tboard };
}
function stats(st, players) {
  const it = SETS[st.game].items[st.i], i = String(st.i);
  const got = players.map(p => (p.ans || {})[i]).filter(Boolean);
  if (st.game === 'quiz') { const c = [0, 0, 0, 0]; got.forEach(a => { if (a.c >= 0 && a.c < 4) c[a.c]++; }); return { n: got.length, of: players.length, counts: c }; }
  if (st.game === 'hunt') {
    const per = {}; got.forEach(a => Object.keys(a.flags || {}).forEach(l => { per[l] = (per[l] || 0) + 1; }));
    return { n: got.length, of: players.length, per };
  }
  const solved = got.filter(a => a.ok).sort((a, b) => a.t - b.t);
  const byId = Object.fromEntries(players.map(p => [p.id, p]));
  return { n: got.length, of: players.length, solved: solved.length, first: solved.slice(0, 5).map(a => { const p = players.find(x => (x.ans || {})[i] === a); return p ? (p.team ? `${p.name} (${p.team})` : p.name) : ''; }), tries: got.reduce((s, a) => s + (a.tries || 0), 0) };
}

// index of open rooms {r: {ROOM: created}} — lets the sweep find games nobody closed
async function index(S, room, created) {
  const ix = (await S.get(IDX)) || { r: {} };
  if (created) ix.r[room] = created; else if (room in ix.r) delete ix.r[room]; else return;
  await S.set(IDX, ix);
}
// close a game that was left open too long: save the final boards like a manual "end"
async function closeIfStale(S, st) {
  if (!st || st.phase === 'end' || now() - st.created <= OPEN_MAX) return st;
  const players = await loadPlayers(S, st.room);
  if (st.i >= 0) st.stats = stats(st, players);
  Object.assign(st, boards(st, players));
  Object.assign(st, { count: players.length, phase: 'end', auto: true, closedAt: now(), v: (st.v || 0) + 1 });
  await S.set(K(st.room), st);
  await index(S, st.room, 0).catch(() => {});
  return st;
}
export async function sweep() {
  const S = store(), ix = (await S.get(IDX)) || { r: {} };
  let closed = 0, dropped = 0;
  for (const room of Object.keys(ix.r)) {
    const st = await S.get(K(room)).catch(() => null);
    if (!st || st.phase === 'end') { await index(S, room, 0); dropped++; continue; }
    if (now() - st.created > OPEN_MAX) { await closeIfStale(S, st); closed++; }
  }
  return { open: Object.keys(ix.r).length - closed - dropped, closed, dropped };
}

export default async (req, context) => {
  let S;
  try { S = store(); } catch (e) { return out(500, { error: e.message }); }
  try {
    if (req.method === 'GET') {
      const room = String((context && context.params && context.params.room) || new URL(req.url).pathname.split('/').pop() || '').toUpperCase();
      if (!okRoom(room)) return out(400, { error: 'קוד חדר לא תקין' });
      const st = await S.get(K(room));
      if (!st || now() - st.created > TTL) return out(404, { error: 'החדר לא נמצא או שפג תוקפו' });
      await closeIfStale(S, st);
      return out(200, pubState(st), { 'Cache-Control': 'public, max-age=0, must-revalidate', 'Netlify-CDN-Cache-Control': 'public, max-age=1, stale-while-revalidate=1' });
    }
    if (req.method !== 'POST') return out(405, { error: 'method' });
    let b; try { b = JSON.parse((await req.text()) || '{}'); } catch (e) { return out(400, { error: 'bad json' }); }
    const op = b.op;

    if (op === 'create') {
      const game = b.game;
      if (!SETS[game]) return out(400, { error: 'משחק לא מוכר' });
      const teams = (Array.isArray(b.teams) ? b.teams : []).map(t => clean(t, 24)).filter(Boolean).slice(0, 12);
      let room;
      for (let k = 0; k < 5; k++) { room = rnd(5); if (!(await S.get(K(room)))) break; }
      const st = { room, game, mode: b.mode === 'team' ? 'team' : 'solo', teams, phase: 'lobby', i: -1, created: now(), host: tok(), v: 1, count: 0,
        limit: Math.min(1800, Math.max(10, parseInt(b.limit, 10) || SETS[game].limit)) };
      await S.set(K(room), st);
      await S.set(K(room) + '-r', { p: {} });
      await index(S, room, st.created);
      // "new game" from an open room: point the old room at the new one, so players still on it move over by themselves
      const prev = String(b.prev || '').toUpperCase();
      if (okRoom(prev) && prev !== room) {
        const ps = await S.get(K(prev));
        if (ps && ps.host === b.prevHost) { ps.next = room; ps.phase = 'end'; ps.v = (ps.v || 0) + 1; await S.set(K(prev), ps); await index(S, prev, 0); }
      }
      return out(200, { room, host: st.host });
    }

    const room = String(b.room || '').toUpperCase();
    if (!okRoom(room)) return out(400, { error: 'קוד חדר לא תקין' });
    const st = await S.get(K(room));
    if (!st || now() - st.created > TTL) return out(404, { error: 'החדר לא נמצא או שפג תוקפו' });
    await closeIfStale(S, st);
    const set = SETS[st.game];

    if (op === 'join') {
      const name = clean(b.name, 20);
      if (!name) return out(400, { error: 'צריך כינוי' });
      let team = clean(b.team, 24);
      if (st.teams.length && !st.teams.includes(team)) return out(400, { error: 'בחרו קבוצה' });
      if (!st.teams.length) team = '';
      if (st.phase === 'end') return out(409, { error: 'המשחק הסתיים' });
      const pid = crypto.randomBytes(6).toString('hex').slice(0, 8).replace(/[^a-z0-9]/g, '0');
      const t = tok();
      await S.set(K(room) + '-p-' + pid, { name, team, t, score: 0, ans: {} });
      for (let k = 0; k < 4; k++) {          // roster: read-add-write, then verify (joins can race)
        const r = await roster(S, room);
        const n = Object.keys(r.p).length;
        if (n >= 150) return out(409, { error: 'החדר מלא' });
        r.p[pid] = { name, team };
        await S.set(K(room) + '-r', r);
        await new Promise(s => setTimeout(s, 150 + Math.random() * 250));
        const chk = await roster(S, room);
        if (chk.p[pid]) break;
      }
      return out(200, { pid, t, name, team });
    }

    if (op === 'me' || op === 'answer') {
      if (!okPid(b.pid)) return out(400, { error: 'שחקן לא תקין' });
      const key = K(room) + '-p-' + b.pid, me = await S.get(key);
      if (!me || me.t !== b.t) return out(403, { error: 'צריך להצטרף מחדש' });
      if (op === 'me') {
        const r = await roster(S, room);                     // self-repair a lost roster entry
        if (!r.p[b.pid]) { r.p[b.pid] = { name: me.name, team: me.team }; await S.set(K(room) + '-r', r); }
        return out(200, { name: me.name, team: me.team, score: me.score, ans: me.ans });
      }
      // answer
      const i = parseInt(b.i, 10);
      if (st.phase !== 'open' || i !== st.i) return out(409, { error: 'הזמן לשאלה הזאת נגמר' });
      const it = set.items[i], el = now() - st.openedAt, lim = (st.limit || set.limit) * 1000;
      if (el > lim + 1500) return out(409, { error: 'הזמן נגמר' });
      me.ans = me.ans || {};
      const prev = me.ans[i];
      let res;
      if (st.game === 'quiz') {
        if (prev) return out(409, { error: 'כבר עניתם' });
        const c = parseInt(b.c, 10);
        if (!(c >= 0 && c < it.opts.length)) return out(400, { error: 'בחירה לא תקינה' });
        const ok = c === it.ans, pts = ok ? Math.round(500 + 500 * Math.max(0, 1 - el / lim)) : 0;
        me.ans[i] = { c, ok, pts, t: el };
        res = { got: true };
      } else if (st.game === 'hunt') {
        const flags = {};
        for (const [ln, ty] of Object.entries(b.flags || {})) {
          const n = parseInt(ln, 10);
          if (n >= 0 && n < it.lines.length && TYPES.includes(ty)) flags[n] = ty;
        }
        const sc = huntScore(it, flags);
        me.ans[i] = { flags, pts: sc.pts, t: el, sc };
        res = { got: true, n: Object.keys(flags).length };
      } else {
        if (prev && prev.ok) return out(409, { error: 'כבר פתרתם' });
        const tries = (prev ? prev.tries : 0) + 1, ok = raceOk(it, b.text);
        const pts = ok ? Math.max(0, Math.round(500 + 500 * Math.max(0, 1 - el / lim)) - 150 * (tries - 1)) : 0;
        me.ans[i] = { ok, pts, t: el, tries, last: clean(b.text, 40) };
        res = { ok, tries, pts };
      }
      me.score = Object.values(me.ans).reduce((s, a) => s + (a.pts || 0), 0);
      await S.set(key, me);
      return out(200, { ...res, score: me.score });
    }

    // ---- host
    if (b.host !== st.host) return out(403, { error: 'רק המנחה יכול לבצע פעולה זו' });
    if (op === 'host') {
      const players = await loadPlayers(S, room);
      const p = pubState(st);
      p.count = players.length;
      p.roster = players.map(x => ({ name: x.name, team: x.team }));
      if (st.i >= 0) { p.sol = solution(st.game, set.items[st.i]); p.live = stats(st, players); }
      return out(200, p);
    }
    // full results for the host: every player's answer to every item that was played (statistics + Excel export)
    if (op === 'report') {
      const players = await loadPlayers(S, room);
      const played = new Set(st.opened || []);
      players.forEach(p => Object.keys(p.ans || {}).forEach(k => played.add(+k)));
      if (st.i >= 0) played.add(st.i);
      const items = [...played].filter(i => i >= 0 && i < set.items.length).sort((a, b) => a - b).map(i => {
        const it = set.items[i];
        if (st.game === 'quiz') return { i, label: it.q, key: 'אבגד'[it.ans], opts: it.opts.length };
        if (st.game === 'hunt') return { i, label: it.t, nerr: Object.keys(it.err).length };
        return { i, label: it.t, key: it.accept[0] };
      });
      const rows = players.map(p => {
        const ans = {};
        for (const { i } of items) {
          const a = (p.ans || {})[i]; if (!a) continue;
          if (st.game === 'quiz') ans[i] = { c: a.c, ok: !!a.ok, pts: a.pts || 0, t: a.t };
          else if (st.game === 'hunt') ans[i] = { found: a.sc ? a.sc.found : 0, typed: a.sc ? a.sc.typed : 0, wrong: a.sc ? a.sc.wrong : 0, pts: a.pts || 0 };
          else ans[i] = { ok: !!a.ok, tries: a.tries || 0, last: a.last || '', pts: a.pts || 0 };
        }
        return { name: p.name, team: p.team || '', score: p.score || 0, ans };
      }).sort((a, b) => b.score - a.score);
      return out(200, { game: st.game, title: set.title, room, created: st.created, items, players: rows });
    }
    if (op === 'act') {
      const a = b.a;
      if (a === 'open') {
        const i = b.i == null ? st.i + 1 : parseInt(b.i, 10);
        if (!(i >= 0 && i < set.items.length)) return out(400, { error: 'אין עוד פריטים' });
        Object.assign(st, { phase: 'open', i, openedAt: now(), stats: null, board: null, tboard: null });
        st.opened = [...new Set([...(st.opened || []), i])];
        if (b.limit) st.limit = Math.min(1800, Math.max(10, parseInt(b.limit, 10)));
      } else if (a === 'extend') {
        if (st.phase !== 'open') return out(409, { error: 'אין שאלה פתוחה' });
        st.limit = (st.limit || set.limit) + Math.min(600, Math.max(10, parseInt(b.sec, 10) || 60));
      } else if (a === 'reveal' || a === 'end') {
        const players = await loadPlayers(S, room);
        if (st.i >= 0) st.stats = stats(st, players);
        Object.assign(st, boards(st, players));
        st.count = players.length;
        st.phase = a === 'end' ? 'end' : 'reveal';
        if (a === 'end') await index(S, room, 0);
      } else if (a === 'lobby') {
        st.count = Object.keys((await roster(S, room)).p).length;
      } else return out(400, { error: 'פעולה לא מוכרת' });
      st.v = (st.v || 0) + 1;
      await S.set(K(room), st);
      return out(200, { ok: true, phase: st.phase, i: st.i });
    }
    return out(400, { error: 'פעולה לא מוכרת' });
  } catch (e) {
    return out(500, { error: e.message || 'שגיאה' });
  }
};
