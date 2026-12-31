// Menus on a TV: the phone turns into a remote for the screen that is up. The TV tells what can be pressed (list), the phone draws the same things as its own buttons.
const short = (s, n) => (s = String(s || '').replace(/\s+/g, ' ').trim()).length > n ? s.slice(0, n - 1) + '…' : s;
const words = e => { const l = e.getAttribute('aria-label'); if (l) return short(l, 44); const c = e.cloneNode(true); c.querySelectorAll('svg,style,small,.cost,kbd').forEach(q => q.remove()); return short(c.textContent, 44) || short(e.textContent, 44); };
let els = [], ver = 0, was = '';
// [kind, words, value, lit, picture]: kind 0 button, 1 setting with a value, 2 a face to pick, 3 back
export function list(root, on) {
  const L = [], I = []; if (on) for (const e of root.querySelectorAll('button:not(:disabled):not([tabindex="-1"]),[tabindex="0"]')) {
    if (I.length >= 72) break; if (e.closest('[inert]') || !e.offsetWidth) continue; const own = e.dataset.row, up = e.parentElement.closest('[data-row]'); if (up) continue;
    const a = e.dataset.a, lit = e.matches('.on,.at,.sel,[aria-pressed=true],[aria-selected=true]') ? 1 : 0; if (a === 'fs' || own === 'full') continue;
    if (own) { const v = e.querySelector('.ctl b,output,.ctl'); I.push([1, short(e.querySelector('label')?.textContent || e.getAttribute('aria-label'), 44), short(e.querySelector('input')?.value ?? v?.textContent, 24), 0]); }
    else if (a === 'g') { const m = e.querySelector('img')?.getAttribute('src') || ''; I.push([2, words(e), '', lit | (e.classList.contains('shut') ? 2 : 0), /^[\w./-]+\.(webp|png|jpg)$/.test(m) ? m : '']); }
    else if (e.matches('.back,[data-a=resume].x')) { continue; } else I.push([0, words(e), '', lit]);
    L.push(e); }
  const k = JSON.stringify(I) + L.length; if (k !== was) { was = k; ver = (ver + 1) % 1e6; } els = L; const f = L.indexOf(document.activeElement); return { v: ver, f, i: I };
}
export const at = (v, n) => v === ver ? els[n] : null;
// ---- the phone
export const pick = d => { const u = d && typeof d === 'object' ? d : {}; return { v: +u.v || 0, f: Number.isInteger(u.f) ? u.f : -1, i: (Array.isArray(u.i) ? u.i : []).slice(0, 72).map(q => Array.isArray(q) ? [+q[0] || 0, String(q[1] || '').slice(0, 60), String(q[2] || '').slice(0, 30), q[3] & 3, typeof q[4] === 'string' && /^[\w./-]+\.(webp|png|jpg)$/.test(q[4]) && !q[4].includes('..') ? q[4] : ''] : [0, '', '', 0, '']) }; };
export function draw(box, u) {
  if (box.v !== u.v) { box.v = u.v; const faces = u.i.filter(q => q[0] === 2).length > 5; box.className = 'rmt' + (faces ? ' fc' : u.i.some(q => q[0] === 1) ? ' sv' : ''); box.replaceChildren(...u.i.map((q, n) => { const b = document.createElement(q[0] === 1 ? 'div' : 'button'); b.dataset.n = n; b.className = 'rk' + q[0] + (q[3] & 1 ? ' lit' : '') + (q[3] & 2 ? ' shut' : ''); if (q[0] === 1) { const l = document.createElement('span'), v = document.createElement('b'); l.textContent = q[1]; v.textContent = q[2]; const s = (t, d) => { const e = document.createElement('button'); e.textContent = t; e.dataset.d = d; e.setAttribute('aria-label', q[1] + ' ' + t); return e; }; b.append(l, s('−', -1), v, s('+', 1)); } else if (q[4]) { const m = document.createElement('img'), t = document.createElement('i'); m.src = q[4]; m.alt = ''; t.textContent = q[1]; b.append(m, t); } else b.textContent = q[1]; return b; })); }
  if (box.f !== u.f || box.fv !== u.v) { box.f = u.f; box.fv = u.v; for (const c of box.children) c.classList.toggle('at', +c.dataset.n === u.f); if (!box.hot) box.children[u.f]?.scrollIntoView({ block: 'nearest' }); }
}
