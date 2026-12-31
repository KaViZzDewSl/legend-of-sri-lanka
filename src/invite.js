// Bring a friend: a link of your own. When somebody new opens the game through it and picks a name, you get two heroes, up to five friends.
// The server keeps two random codes and nothing else: which link, and which device came through it.
import { STORY, has } from './campaign.js';
export const EACH = 2, MOST = 5, LIVE = /\.pages\.dev$/.test(location.hostname) || location.port === '8788';
const rnd = n => Array.from(crypto.getRandomValues(new Uint8Array(n)), x => 'abcdefghjkmnpqrstuvwxyz23456789'[x % 31]).join('');
const post = (p, o) => fetch('/api/' + p, { method: 'POST', body: JSON.stringify(o), headers: { 'content-type': 'application/json' } }).then(r => r.json()).catch(() => null);
export const myCode = (S, save) => { if (!S.inv) { S.inv = rnd(9); save(); } return S.inv; };
export const link = (S, save) => `${location.origin}/?i=${myCode(S, save)}`;
export const nextTwo = S => STORY.flatMap(m => m.u).filter(id => !has(S, id) && id !== 'ravana').slice(0, EACH); // in the order of the story; Ravana has to be fought for
// came through a friend's link: remembered until there is a name, then told to the server once
export function came() { const c = (new URLSearchParams(location.search).get('i') || '').toLowerCase(); if (/^[a-z0-9]{9}$/.test(c)) { try { if (!localStorage.rbj) localStorage.rbi = c; } catch { } const u = new URL(location.href); u.searchParams.delete('i'); history.replaceState(null, '', u); } }
export async function tell(mine) { let c, d; try { c = localStorage.rbi; if (!c || localStorage.rbj || !LIVE) return; if (mine.includes(c)) { delete localStorage.rbi; return; } d = localStorage.rbd ||= rnd(16); } catch { return; } const r = await post('join', { code: c, id: d }); if (r?.ok) try { localStorage.rbj = 1; delete localStorage.rbi; } catch { } }
let asked = 0;
export async function friends(S, soon) { if (!S.inv || !S.sent || !LIVE || (S.invn || 0) >= MOST || !soon && Date.now() - asked < 15000) return null; asked = Date.now(); const r = await post('friends', { code: S.inv }); return r?.ok ? Math.min(MOST, r.n) : null; }
const ic = p => `<svg viewBox="0 0 24 24"><path d="${p}"/></svg>`;
export const GIFTIC = ic('M4 11h16v9H4zM2.500 7h19v4h-19zM12 7v13M12 7C8 7 6 5.500 7 3.800 8.200 2 11.500 3.500 12 7zM12 7c4 0 6-1.500 5-3.200C15.800 2 12.500 3.500 12 7z');
export const inviteHTML = ({ t, l, S, two, face, nm, top }) => `<div class="qz inv"><div class="stg-bg" style="background-image:url(art/scene.webp)"></div>${top}<section><h1>${t('inv_h')}</h1><p>${t('inv_p')}</p>${two.length ? `<div class="inv-f">${two.map(id => `<figure><img src="${face(id)}" alt=""><figcaption>${nm(id)}</figcaption></figure>`).join('')}</div>` : ''}<div class="inv-b"><button class="go" data-a="inv" data-i="wa">${t('inv_wa')}</button>${navigator.share ? `<button data-a="inv" data-i="more">${t('inv_more')}</button>` : ''}<button data-a="inv" data-i="copy">${t('inv_copy')}</button></div><p class="inv-n"><span>${t('inv_n')}</span>${Array.from({ length: MOST }, (_, i) => `<i class="${i < (S.invn || 0) ? 'on' : ''}"></i>`).join('')}<b>${S.invn || 0} / ${MOST}</b></p></section></div>`;
