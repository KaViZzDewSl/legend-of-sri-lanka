// Tells our own server that somebody is playing: a random code made new each time the game opens, never the name.
const V = typeof RB_BUILD === 'undefined' ? 0 : RB_BUILD, on = /\.pages\.dev$/.test(location.hostname) || location.port === '8788';
const A = navigator.userAgent, dev = /iPhone/.test(A) ? 'iPhone' : /iPad/.test(A) || /Mac/.test(A) && navigator.maxTouchPoints > 1 ? 'iPad' : /Android/.test(A) ? 'Android' : /Windows/.test(A) ? 'Windows' : /Mac/.test(A) ? 'Mac' : /Linux/.test(A) ? 'Linux' : 'other';
const id = Array.from(crypto.getRandomValues(new Uint8Array(16)), x => (x % 36).toString(36)).join(''); let f = 0, n = 0, last = 0, bad = 0, left = 0, G, S;
const post = (p, o) => fetch('/api/' + p, { method: 'POST', body: JSON.stringify(o), headers: { 'content-type': 'application/json' }, keepalive: true }).catch(() => {});
const beat = end => { if (!on || navigator.globalPrivacyControl || (end ? left : document.hidden)) return; left = end ? 1 : 0; last = Date.now(); const m = document.body.dataset.mode, k = G.net ? 'online' : m === 'fight' ? G.last?.kind : 'menu'; post('beat', { id, f, n, scr: k, dev, lang: S.lang, ver: String(V), ...(end ? { end: 1 } : {}) }); f = n = 0; };
export const fought = o => { if (o.kind === 'demo') return; f++; if (G?.net) n++; if (G && Date.now() - last > 5000) beat(); };
export function live(g, s) {
  G = g; S = s; if (!on) return; beat(); setInterval(() => Date.now() - last > 80000 && beat(), 10000); addEventListener('pagehide', () => beat(1));
  document.addEventListener('visibilitychange', () => { if (document.hidden) beat(1); else beat(); });
}
const oops = m => { if (on && bad++ < 3) post('error', { msg: String(m).slice(0, 300), ver: String(V), dev }); };
addEventListener('error', e => { if (e.message) oops(`${e.message} @${(e.filename || '').split('/').pop()}:${e.lineno}:${e.colno}`); }); addEventListener('unhandledrejection', e => oops('promise: ' + (e.reason?.message || e.reason)));
