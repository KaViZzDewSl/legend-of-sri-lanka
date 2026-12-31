// The small server behind the game (Cloudflare Pages, _worker.js): film parts for Safari, play counts, feedback, admin.
// It runs only for the paths in _routes.json. Data is in D1 (env.DB). The admin password is the Pages secret ADMIN_KEY.
const J = (o, s = 200, h = {}) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff', ...h } });
const now = () => Date.now() / 1000 | 0, DAY = 86400, LK = 19800, day0 = t => Math.floor((t + LK) / DAY) * DAY - LK; // days start at midnight in Sri Lanka
const LIVE = 200, KEEP = 90 * DAY, enc = new TextEncoder(), hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
const pick = (v, list, d = 'other') => list.includes(v) ? v : d, text = (v, n) => typeof v === 'string' ? v.replace(/[\u0000-\u0009\u000b-\u001f\u007f\u202a-\u202e\u2066-\u2069]/g, ' ').trim().slice(0, n) : '';
const DEV = ['iPhone', 'iPad', 'Android', 'Windows', 'Mac', 'Linux'], SCR = ['menu', 'story', 'cpu', 'champ', 'online', 'train', 'tut'];
const hmac = async (key, s) => hex(await crypto.subtle.sign('HMAC', await crypto.subtle.importKey('raw', enc.encode(key), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']), enc.encode(s)));
const same = (a, b) => { if (a.length !== b.length) return false; let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return !d; };

async function film(q, env) {
  const r = await env.ASSETS.fetch(new Request(q.url)), h = new Headers(r.headers); h.set('accept-ranges', 'bytes');
  const m = /^bytes=(\d*)-(\d*)$/.exec(q.headers.get('range') || '');
  if (r.status !== 200 || !m || (!m[1] && !m[2])) return new Response(q.method === 'HEAD' ? null : r.body, { status: r.status, headers: h });
  const b = await r.arrayBuffer(), n = b.byteLength, a = m[1] ? +m[1] : Math.max(0, n - m[2]), z = m[1] && m[2] ? Math.min(+m[2], n - 1) : n - 1;
  if (a > z || a >= n) return new Response(null, { status: 416, headers: { 'content-range': 'bytes */' + n } });
  h.set('content-range', `bytes ${a}-${z}/${n}`); h.set('content-length', String(z - a + 1)); return new Response(q.method === 'HEAD' ? null : b.slice(a, z + 1), { status: 206, headers: h });
}

// how often one address did a thing. The address itself is never stored, only a code that changes every day
async function often(q, env, what, span) {
  const { v } = await env.DB.prepare("SELECT v FROM meta WHERE k='salt'").first(), t = now();
  const k = what + ':' + (await hmac(v, day0(t) + (q.headers.get('cf-connecting-ip') || ''))).slice(0, 24);
  const c = await env.DB.prepare('SELECT count(*) n FROM hits WHERE k=? AND at>?').bind(k, t - span).first();
  return { n: c.n, add: () => env.DB.batch([env.DB.prepare('INSERT INTO hits VALUES (?,?)').bind(k, t), env.DB.prepare('DELETE FROM hits WHERE at<?').bind(t - DAY)]) };
}

async function beat(q, env, b) {
  if (!/^[a-z0-9]{12,24}$/.test(b.id || '')) return J({ ok: 0 }, 400);
  const t = now(), f = Math.min(9, Math.max(0, b.f | 0)), n = Math.min(f, Math.max(0, b.n | 0)), end = b.end ? 1 : 0;
  const s = [env.DB.prepare(`INSERT INTO play VALUES (?1,?2,?2,1,?4,?5,?6,?7,?8,?9,?10,?3) ON CONFLICT(id) DO UPDATE SET seen=?2,gone=?3,beats=beats+1,fights=fights+?4,nets=nets+?5,scr=?6`)
    .bind(b.id, t, end, f, n, pick(b.scr, SCR, 'menu'), pick(b.dev, DEV), pick(b.lang, ['en', 'si'], 'en'), pick(q.cf?.country, [q.cf?.country].filter(c => /^[A-Z]{2}$/.test(c || '')), '??'), /^\d{1,15}$/.test(b.ver) ? String(b.ver) : '')];
  if (Math.random() < .003) s.push(env.DB.prepare('DELETE FROM play WHERE seen<?').bind(t - KEEP));
  await env.DB.batch(s); return J({ ok: 1 });
}
async function oops(q, env, b) {
  const msg = text(b.msg, 300).replace(/\?[^\s)]*/g, ''); if (!msg) return J({ ok: 0 }, 400);
  const h = await often(q, env, 'err', 3600); if (h.n >= 10) return J({ ok: 0 }, 429);
  const c = await env.DB.prepare('SELECT count(*) n FROM err').first(), sig = (await hmac('err', msg)).slice(0, 16), t = now(); await h.add();
  if (c.n > 300) await env.DB.prepare('DELETE FROM err WHERE sig IN (SELECT sig FROM err ORDER BY last LIMIT 50)').run();
  await env.DB.prepare('INSERT INTO err VALUES (?1,?2,1,?3,?3,?4,?5) ON CONFLICT(sig) DO UPDATE SET n=n+1,last=?3,ver=?4,dev=?5').bind(sig, msg, t, /^\d{1,15}$/.test(b.ver) ? String(b.ver) : '', pick(b.dev, DEV)).run(); return J({ ok: 1 });
}
async function feedback(q, env, b) {
  if (b.web) return J({ ok: 1 }); // a field people cannot see: only programs fill it in
  const body = text(b.body, 1000), stars = Math.min(5, Math.max(0, b.stars | 0)); if (body.length < 3) return J({ ok: 0, why: 'short' }, 400);
  const h = await often(q, env, 'fb', 3600), t = now(); if (h.n >= 5) return J({ ok: 0, why: 'many' }, 429);
  const c = await env.DB.prepare('SELECT count(*) n FROM feedback WHERE at>?').bind(t - DAY).first(); if (c.n >= 500) return J({ ok: 0, why: 'many' }, 429);
  await h.add(); await env.DB.prepare('INSERT INTO feedback (at,kind,stars,body,name,lang,dev,cc) VALUES (?,?,?,?,?,?,?,?)').bind(t, pick(b.kind, ['good', 'bug', 'idea'], 'good'), stars, body, text(b.name, 40), pick(b.lang, ['en', 'si'], 'en'), pick(b.dev, DEV), /^[A-Z]{2}$/.test(q.cf?.country || '') ? q.cf.country : '??').run(); return J({ ok: 1 });
}

// a friend came through somebody's link: one line per device, the device is a random code made in its browser
const CODE = /^[a-z0-9]{9}$/;
async function join(q, env, b) {
  if (!CODE.test(b.code || '') || !/^[a-z0-9]{16}$/.test(b.id || '')) return J({ ok: 0 }, 400);
  const h = await often(q, env, 'join', DAY); if (h.n >= 12) return J({ ok: 0, why: 'many' }, 429);
  await h.add(); await env.DB.prepare('INSERT OR IGNORE INTO joins VALUES (?,?,?)').bind(b.id, b.code, now()).run(); return J({ ok: 1 });
}
async function friends(env, b) { if (!CODE.test(b.code || '')) return J({ ok: 0 }, 400); const r = await env.DB.prepare('SELECT count(*) n FROM joins WHERE code=?').bind(b.code).first(); return J({ ok: 1, n: r.n }); }

// ---- admin ----
const COOKIE = '__Host-lsl', LONG = 7 * DAY;
async function inside(q, env) { const m = new RegExp(COOKIE + '=(\\d+)\\.([0-9a-f]{64})').exec(q.headers.get('cookie') || ''); return !!m && +m[1] > now() && same(m[2], await hmac(env.ADMIN_KEY, 'admin ' + m[1])); }
async function login(q, env, b) {
  const h = await often(q, env, 'login', 900); if (h.n >= 8) return J({ ok: 0, why: 'many' }, 429);
  if (typeof b.key !== 'string' || !same(await hmac('login', b.key), await hmac('login', env.ADMIN_KEY))) { await h.add(); return J({ ok: 0, why: 'wrong' }, 401); }
  const e = now() + LONG; return J({ ok: 1 }, 200, { 'set-cookie': `${COOKIE}=${e}.${await hmac(env.ADMIN_KEY, 'admin ' + e)}; Path=/; Max-Age=${LONG}; HttpOnly; Secure; SameSite=Strict` });
}
async function stats(q, env) {
  const D = env.DB, t = now(), d = day0(t), from = d - 13 * DAY, a = (s, ...p) => D.prepare(s).bind(...p), t0 = Date.now();
  await D.prepare('SELECT 1').first(); const db = Date.now() - t0;
  const r = await D.batch([
    a('SELECT scr,dev,count(*) n FROM play WHERE seen>? AND gone=0 GROUP BY scr,dev', t - LIVE),
    a('SELECT (first+19800)/86400 d,count(*) opens,sum(fights) fights,sum(nets) nets,avg(seen-first) av FROM play WHERE first>=? GROUP BY d', from),
    a('SELECT first,seen FROM play WHERE seen>=? LIMIT 20000', d),
    a('SELECT dev k,count(*) n FROM play WHERE first>=? GROUP BY dev ORDER BY n DESC', from),
    a('SELECT cc k,count(*) n FROM play WHERE first>=? GROUP BY cc ORDER BY n DESC LIMIT 12', from),
    a('SELECT ver k,count(*) n FROM play WHERE seen>? GROUP BY ver ORDER BY n DESC LIMIT 4', t - DAY),
    a('SELECT count(*) n,sum(done=0) fresh,avg(nullif(stars,0)) stars,sum(stars>0) rated FROM feedback'),
    a('SELECT * FROM feedback ORDER BY done,at DESC LIMIT 100'),
    a('SELECT * FROM err ORDER BY last DESC LIMIT 30'),
    a('SELECT coalesce(sum(beats),0) n FROM play WHERE seen>=?', Math.floor(t / DAY) * DAY),
    a('DELETE FROM play WHERE seen<?', t - KEEP)]);
  const R = r.map(x => x.results), E = R[2].flatMap(x => [[Math.max(d, x.first), 1], [x.seen + 1, -1]]).sort((x, y) => x[0] - y[0] || x[1] - y[1]), hours = Array(24).fill(0); let c = 0, i = 0, peak = 0;
  for (let h = 0; h < 24 && d + h * 3600 <= t; h++) { hours[h] = c; while (i < E.length && E[i][0] < d + (h + 1) * 3600) { c += E[i++][1]; hours[h] = Math.max(hours[h], c); } peak = Math.max(peak, hours[h]); }
  const days = Array.from({ length: 14 }, (_, k) => { const n = (from + LK) / DAY + k, x = R[1].find(y => y.d === n); return { d: n, opens: x?.opens || 0, fights: x?.fights || 0, nets: x?.nets || 0, av: Math.round(x?.av || 0) }; });
  return J({ t, day: d, live: R[0], days, hours, peak, dev: R[3], cc: R[4], ver: R[5], fb: R[6][0], list: R[7], err: R[8], used: R[9][0].n, size: r[8].meta?.size_after || 0, db, colo: q.cf?.colo || '' });
}

export default { async fetch(q, env) {
  const u = new URL(q.url), p = u.pathname; if (!p.startsWith('/api/')) return film(q, env);
  const rm = /^\/api\/room\/([0-9a-f]{24})$/.exec(p); if (rm) { // two phones that cannot reach each other meet here (server/relay)
    if (q.headers.get('upgrade') !== 'websocket' || q.headers.get('origin') !== u.origin) return J({ ok: 0 }, 403); if (!env.ROOM) return J({ ok: 0 }, 503);
    return env.ROOM.get(env.ROOM.idFromName(rm[1])).fetch(q); }
  if (q.method !== 'POST') return J({ ok: 0 }, 405); if (q.headers.get('origin') !== u.origin) return J({ ok: 0 }, 403); // only our own pages may ask
  if (+(q.headers.get('content-length') || 0) > 6000) return J({ ok: 0 }, 413);
  let b; try { const s = await q.text(); if (s.length > 6000) return J({ ok: 0 }, 413); b = JSON.parse(s || '{}'); if (!b || typeof b !== 'object') throw 0; } catch { return J({ ok: 0 }, 400); }
  try {
    if (!env.DB) return J({ ok: 0, why: 'db' }, 503);
    if (p === '/api/beat') return await beat(q, env, b); if (p === '/api/feedback') return await feedback(q, env, b); if (p === '/api/error') return await oops(q, env, b); if (p === '/api/join') return await join(q, env, b); if (p === '/api/friends') return await friends(env, b);
    if (!p.startsWith('/api/admin/')) return J({ ok: 0 }, 404);
    if (!env.ADMIN_KEY || env.ADMIN_KEY.length < 12) return J({ ok: 0, why: env.ADMIN_KEY ? 'shortkey' : 'nokey' }, 503);
    if (p === '/api/admin/login') return await login(q, env, b);
    if (p === '/api/admin/logout') return J({ ok: 1 }, 200, { 'set-cookie': `${COOKIE}=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Strict` });
    if (!await inside(q, env)) return J({ ok: 0, why: 'login' }, 401);
    if (p === '/api/admin/stats') return await stats(q, env);
    if (p === '/api/admin/done') { await env.DB.prepare('UPDATE feedback SET done=? WHERE id=?').bind(b.done ? 1 : 0, b.id | 0).run(); return J({ ok: 1 }); }
    if (p === '/api/admin/delete') { await env.DB.prepare('DELETE FROM feedback WHERE id=?').bind(b.id | 0).run(); return J({ ok: 1 }); }
    if (p === '/api/admin/clear-errors') { await env.DB.prepare('DELETE FROM err').run(); return J({ ok: 1 }); }
    return J({ ok: 0 }, 404);
  } catch (e) { console.log(p, e.message); return J({ ok: 0, why: 'server' }, 500); }
} };
