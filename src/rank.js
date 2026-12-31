// How well a fight went. Counted from the events of the fight, for the side that is playing.
export const fresh = () => ({ hits: 0, best: 0, dealt: 0, taken: 0, parry: 0, dodge: 0 });
export function count(t, e, me) {
  if (e.k === 'hit' || e.k === 'cinehit') { const d = e.dmg || 0; if (e.w === me) t.taken += d; else { t.hits++; t.dealt += d; t.best = Math.max(t.best, e.combo || 0); } }
  else if (e.k === 'parry' && e.w === me) t.parry++; else if (e.k === 'evade' && e.w === me) t.dodge++;
}
export function score(t, hp, left, lvl) {
  const n = Math.round((t.dealt * 22 + t.best * 220 + t.parry * 260 + t.dodge * 120 + hp * 4000 + Math.max(0, left) * 22) * (1 + lvl * .12) / 10) * 10;
  const g = hp * 45 + Math.min(20, t.best * 2.6) + Math.min(15, (t.parry + t.dodge) * 4) + Math.min(20, Math.max(0, left) * .3) + lvl * 4; return { n, r: g > 72 ? 'S' : g > 52 ? 'A' : g > 32 ? 'B' : 'C' };
}
