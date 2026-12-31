// The nine things a fighter on the ground can be doing, what may follow what, and the three parts of every blow.
// The sim keeps its own finer names (`st`); this is the one place that says what they mean and which changes are legal.
export const STATE = { idle: 'Idle', walk: 'Walk', block: 'Block', atk: 'Attack', rush: 'HeavyAttack', airatk: 'HeavyAttack', pow: 'HeavyAttack', bq: 'HeavyAttack', dive: 'HeavyAttack', hit: 'HitStun', air: 'Knockdown', down: 'Knockdown', getup: 'GetUp' };
export const NEXT = { // from: allowed next. Everything else (throws, holds, supers, tags) is a paired scene and starts through its own door
  Idle: ['WalkForward', 'WalkBack', 'LightAttack', 'HeavyAttack', 'Block', 'HitStun', 'Knockdown'], WalkForward: ['Idle', 'WalkBack', 'LightAttack', 'HeavyAttack', 'Block', 'HitStun', 'Knockdown'], WalkBack: ['Idle', 'WalkForward', 'LightAttack', 'HeavyAttack', 'Block', 'HitStun', 'Knockdown'],
  LightAttack: ['Idle', 'LightAttack', 'HeavyAttack', 'HitStun', 'Knockdown'], HeavyAttack: ['Idle', 'LightAttack', 'HeavyAttack', 'HitStun', 'Knockdown'], Block: ['Idle', 'WalkForward', 'WalkBack', 'LightAttack', 'HeavyAttack', 'HitStun', 'Knockdown'],
  HitStun: ['Idle', 'HitStun', 'Knockdown'], Knockdown: ['Knockdown', 'GetUp'], GetUp: ['Idle', 'HitStun', 'Knockdown'] };
export const stateOf = (f, heavy) => { const s = STATE[f.st]; return s === 'Walk' ? (f.vf < -.05 ? 'WalkBack' : 'WalkForward') : s === 'Attack' ? (heavy ? 'HeavyAttack' : 'LightAttack') : s || 'Paired'; };
export const legal = (a, b) => a === b || a === 'Paired' || b === 'Paired' || NEXT[a].includes(b);
// a blow: it can only touch somebody in the active part, a few frames round the moment the clip lands
export const ACTIVE = [-.03, .11], phaseOf = (t, hit) => t < hit + ACTIVE[0] ? 'Startup' : t < hit + ACTIVE[1] ? 'Active' : 'Recovery';
// both bodies hold still on contact, in frames of 1/60 s: 33 ms light, 50 ms heavy, and never over 60 ms
export const STOP = { light: 2, heavy: 3, block: 2 };
export const hitStop = heavy => heavy ? STOP.heavy : STOP.light;
