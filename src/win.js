// How each fighter enjoys a win: [seconds, clip] in order, the last one stays. x = what happens around them, up = climbs a stone post after the last round.
export const WINS = {
  ravana: { k: [[1.7, 'cross2'], [9, 'laugh']], x: 'heads' }, mahasona: { k: [[1.8, 'chest'], [1.1, 'roar'], [9, 'chest']], x: 'grave' }, surya: { k: [[1.6, 'aimup'], [9, 'sky']], x: 'gold' },
  vidula: { k: [[1.3, 'sky'], [9, 'flex']], x: 'bolt' }, hima: { k: [[1.5, 'wide'], [9, 'cross2']], x: 'ice' }, tharu: { k: [[1.4, 'raise'], [9, 'wide']], x: 'sun' },
  gini: { k: [[1.0, 'whirl'], [1.5, 'wide'], [1.0, 'whirl'], [9, 'joy']], x: 'fire' }, naga: { k: [[1.6, 'beckon'], [9, 'crane']], x: 'venom' }, gurulu: { k: [[1.0, 'whirl'], [9, 'wide']], x: 'feather', up: 1 }, yanthra: { k: [[2.0, 'stomp'], [9, 'chest']], x: 'iron' },
  ulama: { k: [[1.1, 'roar'], [9, 'laugh']], x: 'sound' }, vega: { k: [[3, 'joy'], [9, 'sky']], x: 'wind', up: 1 }, sinha: { k: [[1.5, 'flex'], [1.1, 'roar'], [9, 'flex']], x: 'gold', up: 1 }, grahana: { k: [[1.6, 'wide'], [9, 'hoverS']], x: 'void' },
  malli: { k: [[1.4, 'sky'], [9, 'flex']], x: 'dust', up: 1 }, kavi: { k: [[1.0, 'whirl'], [2.6, 'bow'], [9, 'sky']], x: 'sword' }, neon: { k: [[1.5, 'dustoff'], [9, 'point']], x: 'leaf' }, angam: { k: [[1.8, 'crane'], [1.5, 'ayu'], [2.6, 'bow'], [9, 'cross2']], x: 'dust' },
  mohini: { k: [[9, 'cradle']], x: 'night' }, kalu: { k: [[2.6, 'bow'], [9, 'beckon']], x: 'night' }, thera: { k: [[1.5, 'ayu'], [1.6, 'stomp'], [9, 'cross2']], x: 'iron' }, sona: { k: [[1.8, 'chest'], [9, 'sky']], x: 'leaf' },
  khanja: { k: [[1.0, 'whirl'], [3, 'joy'], [9, 'flex']], x: 'dust', up: 1 }, labhiya: { k: [[1.5, 'dustoff'], [1.6, 'flex'], [9, 'sky']], x: 'water' }, kinduri: { k: [[1.7, 'dance'], [9, 'wide']], x: 'moon', up: 1 },
  gopalu: { k: [[1.6, 'beckon'], [9, 'sky']], x: 'gold' }, sura: { k: [[2.2, 'dustoff'], [9, 'cross2']], x: 'dust' },
  basic: { k: [[2.2, 'laugh'], [9, 'dance']], x: 'dust' }, shape: { k: [[1.6, 'dustoff'], [1.6, 'point'], [9, 'flex']], x: 'gold' }, thadi: { k: [[1.8, 'chest'], [9, 'joy']], x: 'iron' },
  sedas: { k: [[2.0, 'point'], [9, 'wave']], x: 'gold' }, kukka: { k: [[1.6, 'dustoff'], [9, 'cross2']], x: 'dust' }, dinel: { k: [[1.6, 'roar'], [1.8, 'chest'], [9, 'wide']], x: 'sound' }, gindari: { k: [[1.0, 'whirl'], [9, 'beckon']], x: 'fire' }, andare: { k: [[2.4, 'laugh'], [9, 'dance']], x: 'dust' }, party: { k: [[4, 'dance'], [1.2, 'whirl'], [9, 'dance']], x: 'gold' },
};
export const winPose = (id, t) => { const K = WINS[id]?.k || [[9, 'sky']]; for (let i = 0; i < K.length; i++) { if (t < K[i][0] || i === K.length - 1) return [K[i][1], t]; t -= K[i][0]; } };
