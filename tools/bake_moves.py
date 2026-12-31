# Motion capture -> dist/t/moves.bin. Strikes are cut around the moment of impact and time-warped to the game's timing; loops are closed.
import sys; sys.path.insert(0, 'tools')
import json, struct, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.spatial.transform import Rotation as Ro, Slerp
from bvh import load
SRC = ['Hips', 'Spine', 'Spine1', 'Neck1', 'Head'] + [s + b for s in ('Left', 'Right') for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase')]
FPS = 40; F = 'raw/mocap/%s.bvh'; LIM = dict(RH=('RightArm', 'RightHand'), LH=('LeftArm', 'LeftHand'), RF=('RightUpLeg', 'RightFoot'), LF=('LeftUpLeg', 'LeftFoot'))
Y = lambda a: Ro.from_rotvec(np.stack([a * 0, a, a * 0], -1))
def cut(m, ts, yaw, warpy=None):  # sample at source seconds ts, turned by yaw (array ok)
    ix = np.clip(np.asarray(ts) * 60, 0, m['n'] - 1.001); i0 = ix.astype(int); u = ix - i0; Q = np.zeros((len(ix), len(SRC), 4)); yr = Y(np.broadcast_to(yaw, len(ix)).copy())
    for j, b in enumerate(SRC):
        A = Ro.from_matrix(m['W'][b][i0]); B = Ro.from_matrix(m['W'][b][np.minimum(i0 + 1, m['n'] - 1)]); r = A * Ro.from_rotvec((A.inv() * B).as_rotvec() * u[:, None]); Q[:, j] = (yr * r).as_quat()
    H = m['P']['Hips']; P = H[i0] * (1 - u[:, None]) + H[np.minimum(i0 + 1, m['n'] - 1)] * u[:, None]
    for t in range(1, len(ix)): s = (Q[t] * Q[t - 1]).sum(-1) < 0; Q[t][s] *= -1
    return Q, P, yr
def face(m, i, b='Spine1'): d = m['W'][b][i] @ np.array([0, 0, 1.]); return np.arctan2(d[..., 0], d[..., 2])
def strike(a):
    id, lim, t, heavy = a; m = load(F % id); foot = lim[1] == 'F'; j = int(t * 60); P = m['P']; e = P[LIM[lim][1]][j] - P['Hips'][j]; yaw = -np.arctan2(e[0], e[2])
    pre, post = (.50, .60) if foot else (.36, .42) if heavy else (.30, .34); hit, d = (.34, .80) if foot else (.27, .64) if heavy else (.17, .42)
    g = np.arange(0, d + 1e-6, 1 / FPS); src = np.where(g < hit, t - pre * (1 - (g / hit)) ** .85 if 0 else t - pre * (1 - np.clip(g / hit, 0, 1)), t + (g - hit) * post / (d - hit))
    Q, p, yr = cut(m, src, yaw); h = p - P['Hips'][j]; h = yr.apply(h); h[:, [0, 2]] = np.clip(h[:, [0, 2]] * .5, -.22, .22); h[:, 2] += .08; h[:, 1] = p[:, 1]
    air = bool(min(P['LeftFoot'][j][1], P['RightFoot'][j][1]) - min(np.percentile(P['LeftFoot'][:, 1], 5), np.percentile(P['RightFoot'][:, 1], 5)) > .12)
    lo = max(0, j - 12); ey = P[LIM[lim][1]][:, 1]; rise = float(ey[j] - ey[lo:j + 1].min())
    return dict(k='s', d=round(float(d), 3), hit=hit, lim=lim, y=round(float(ey[j]), 2), r=round(float(np.hypot(e[0], e[2])), 2), rise=round(rise, 2), air=int(air)), Q, h
def loop(a):
    id, t0, t1, lo, hi, kind = a[:6]; stand, dance = 'S' in a[6:], 'D' in a[6:]; m = load(F % id); P = m['P']; n = m['n']
    if kind == 'idle' and not dance: lo, hi = max(lo, min(1.8, n / 60 * .5)), max(hi, 4.2)
    i0, i1 = int(t0 * 60), min(n - 2, int((t1 or 999) * 60)); H = P['Hips']
    J = ['LeftHand', 'RightHand', 'LeftFoot', 'RightFoot', 'Head', 'LeftArm', 'RightArm', 'LeftLeg', 'RightLeg']; fc = np.unwrap(face(m, slice(None), 'Head' if kind == 'idle' else 'Hips')); X = np.concatenate([(lambda r: np.stack([r[:, 0] * np.cos(-fc) + r[:, 2] * np.sin(-fc), r[:, 1], -r[:, 0] * np.sin(-fc) + r[:, 2] * np.cos(-fc)], 1))(P[b] - H * [1, 0, 1]) for b in J], 1); VX = np.gradient(X, axis=0) * 6
    sp = np.convolve(np.linalg.norm(np.gradient(H[:, [0, 2]], axis=0), axis=1) * 60, np.ones(30) / 30, 'same'); hv = np.convolve(np.linalg.norm(VX, axis=1), np.ones(20) / 20, 'same'); best = (1e9, i0, min(i1, i0 + int(lo * 60)))
    for i in range(i0, i1 - int(lo * 60), 2):
        js = np.arange(i + int(lo * 60), min(i1, i + int(hi * 60)) + 1, 2)
        if not len(js): continue
        c = np.linalg.norm(X[js] - X[i], axis=1) + .5 * np.linalg.norm(VX[js] - VX[i], axis=1) + .25 * np.abs(fc[js] - fc[i])
        if kind == 'idle': c = c + np.array([.35 * sp[i:q].mean() + .9 * hv[i:q].max() for q in js])
        if kind == 'idle' and not dance:  # a stance is a stance: no loop with a punch in it, and long enough not to look like a loop
            hz = X[:, [2, 5]]; q0 = js[-1] + 1; hi_, lo_ = np.maximum.accumulate(hz[i:q0]), np.minimum.accumulate(hz[i:q0]); tr = (hi_ - lo_).max(1)[js - i]; sv = np.maximum.accumulate(np.linalg.norm(np.gradient(X[i:q0, :6], axis=0), axis=1) * 60)[js - i]; fy = X[i:q0][:, [7, 10]]; fr = (np.maximum.accumulate(fy) - np.minimum.accumulate(fy)).max(1)[js - i]; c = c + 16 * np.maximum(0, fr - .09) + 14 * np.maximum(0, tr - .10) + .9 * np.maximum(0, sv - .9) - .22 * np.minimum(js - i, 200) / 60
        if kind == 'walk': dv = np.linalg.norm(H[js][:, [0, 2]] - H[i][[0, 2]], axis=1) / ((js - i) / 60); c = c + np.where(dv < .75, 9, 0)
        if kind == 'idle' and not dance:
            hm = lambda q: (P['LeftHand'][q, 1] + P['RightHand'][q, 1]) / 2 - H[q, 1]
            wide = np.linalg.norm(P['LeftHand'][i] - P['RightHand'][i]); ft = np.linalg.norm((P['LeftFoot'][i] - P['RightFoot'][i])[[0, 2]]); c = c + (4 if wide > .85 else 0) + 6 * max(0, .34 - ft) + (0 if stand else 2.5 * max(0, .32 - hm(i))) + np.array([max(0, .10 - hv[i:q].mean()) * 3 for q in js])
        q = int(np.argmin(c));
        if c[q] < best[0]: best = (float(c[q]), i, int(js[q]))
    c, a0, b0 = best; T = (b0 - a0) / 60; N = max(4, round(T * FPS)); src = a0 / 60 + np.arange(N) / N * T; v = H[b0] - H[a0]; head = np.arctan2(v[0], v[2]) if kind in ('walk',) else None
    yaw = -head if kind == 'walk' else -(head if head is not None else np.interp(src * 60, np.arange(n), fc).mean())
    if kind == 'idle': yaw = -np.interp(src * 60, np.arange(n), fc).mean()
    if kind in ('back', 'side'): yaw = -fc[a0:b0].mean()
    Q, p, yr = cut(m, src, yaw); W = min(N // 3, 10); Q2, p2, _ = cut(m, src[-W:] - T, yaw)
    lin = np.linspace(0, 1, N, endpoint=False)[:, None] * v; p = p - lin; p2 = p2 - (lin[-W:] - v)
    for w in range(W):
        u = (w + 1) / (W + 1); u = u * u * (3 - 2 * u); t = N - W + w; q2 = Q2[w] * np.where((Q2[w] * Q[t]).sum(-1, keepdims=True) < 0, -1, 1); Q[t] = Q[t] * (1 - u) + q2 * u; Q[t] /= np.linalg.norm(Q[t], axis=-1, keepdims=True); p[t] = p[t] * (1 - u) + p2[w] * u
    h = p - p.mean(0); h = yr.apply(h); h[:, [0, 2]] = np.clip(h[:, [0, 2]], -.12, .12); h[:, 1] = p[:, 1]
    return dict(k='l', d=round(T, 3), sp=round(float(np.hypot(v[0], v[2]) / T), 2), err=round(c, 2)), Q, h
def even(m, t0, t1, u):  # real get-ups take 5-7 s with waits in them: squeeze by how much the body moves, so no part of it whips
    P = m['P']; a, b = int(t0 * 60), min(m['n'] - 1, int(t1 * 60)); k = np.ones(13) / 13
    v = np.max([np.linalg.norm(np.gradient(np.stack([np.convolve(np.pad(P[n][a:b, c], 6, 'edge'), k, 'valid') for c in range(3)], 1), axis=0), axis=1) for n in ('Head', 'Hips')], axis=0) * 60
    c = np.cumsum(v + .02); c = (c - c[0]) / (c[-1] - c[0]); e = u + (u * u * (3 - 2 * u) - u) * .5; return t0 + np.interp(e, c, np.arange(b - a)) / 60
def once(a):  # get-ups and gestures: [id, t0, t1, length, mode]
    id, t0, t1, d, mode = a; m = load(F % id); t1 = t1 or m['n'] / 60 - .05; g = np.arange(0, d + 1e-6, 1 / FPS); src = t0 + g / d * (t1 - t0); P = m['P']; src = even(m, t0, t1, g / d) if mode == 'up' else src; i, j = int(t0 * 60), min(m['n'] - 1, int(t1 * 60)); fc = np.unwrap(face(m, slice(None), 'Hips'))
    if mode == 'up': b = P['Head'][i] - P['Hips'][i]; s = -(np.arctan2(b[0], b[2]) - np.pi); f = -face(m, j); f = s + (f - s + np.pi) % (2 * np.pi) - np.pi; u = np.clip((g / d - .25) / .6, 0, 1); yaw = s + (f - s) * u * u * (3 - 2 * u)
    else: yaw = -fc[i]
    Q, p, yr = cut(m, src, yaw); h = p - (P['Hips'][j] if mode == 'up' else P['Hips'][i]); h = Y(np.broadcast_to(yaw, len(g)).copy()).apply(h); h[:, [0, 2]] = np.clip(h[:, [0, 2]], -.9, .9); h[:, 1] = p[:, 1]
    return dict(k='o', d=round(float(d), 3)), Q, h
LOOPS5 = {'i.andare': ('139_02', 1, 0, 1.8, 4.2, 'idle', 'S'), 'i.sedas': ('14_01', 7, 0, 1.2, 3, 'idle'), 'i.kukka': ('14_02', 9, 0, 1.2, 3, 'idle'), 'i.dinel': ('15_13', 8, 0, 1.2, 3, 'idle'), 'i.gindari': ('14_03', 8, 0, 1.8, 4.2, 'idle'), 'i.party': ('14_02', 20, 0, 1.6, 4, 'idle')}
LOOPS = {  # one fighting stance each, taken from different performers and takes
 'i.ravana': ('144_07', 9, 0, 1.2, 4, 'idle'), 'i.mahasona': ('86_06', 0, 0, 1.8, 4.2, 'idle'), 'i.surya': ('14_03', 26, 0, 1.8, 4.2, 'idle'), 'i.vidula': ('14_01', 0, 0, 1.2, 3, 'idle'), 'i.hima': ('14_02', 0, 0, 1.2, 3, 'idle'), 'i.tharu': ('14_03', 0, 0, 1.2, 3, 'idle'),
 'i.gini': ('14_02', 12, 0, 1.8, 4.2, 'idle'), 'i.naga': ('12_04', 75, 0, 1.8, 4.2, 'idle'), 'i.gurulu': ('17_10', 0, 0, 1.8, 4.2, 'idle'), 'i.yanthra': ('13_17', 9, 0, 1.8, 4.2, 'idle'), 'i.ulama': ('55_23', 25, 0, 1.2, 4, 'idle'), 'i.vega': ('14_02', 30, 0, 1.8, 4.2, 'idle'), 'i.sinha': ('13_17', 0, 0, 1.2, 3, 'idle'), 'i.grahana': ('12_04', 0, 60, 1.5, 4, 'idle'), 'i.malli': ('15_13', 40, 0, 1.2, 4, 'idle'), 'i.kavi': ('15_13', 0, 40, 1, 3, 'idle'), 'i.neon': ('14_02', 36, 0, 1.8, 4.2, 'idle'), 'i.angam': ('12_04', 60, 110, 1.5, 4, 'idle'), 'i.mohini': ('12_04', 98, 0, 1.8, 4.2, 'idle', 'S'), 'i.kalu': ('13_17', 18, 0, 1.8, 4.2, 'idle'), 'i.thera': ('13_17', 14, 0, 1.8, 4.2, 'idle'), 'i.sona': ('15_13', 25, 0, 1.8, 4.2, 'idle'), 'i.khanja': ('14_03', 14, 0, 1.8, 4.2, 'idle'), 'i.labhiya': ('13_17', 4, 0, 1, 3, 'idle'), 'i.kinduri': ('14_01', 3, 0, 1.8, 4.2, 'idle'), 'i.gopalu': ('15_13', 62, 0, 1.8, 4.2, 'idle'), 'i.basic': ('14_01', 14, 0, 1.8, 4.2, 'idle'), 'i.shape': ('17_10', 4, 0, 1.8, 4.2, 'idle'), 'i.thadi': ('86_06', 32, 0, 1.8, 4.2, 'idle'), 'i.sura': ('139_02', 0, 0, 1.8, 4.2, 'idle', 'S'), 'i.stand': ('140_06', 0, 0, 2, 4, 'idle', 'S'), 'i.stand2': ('139_02', 0, 0, 1.5, 4, 'idle', 'S'),
 'walk': ('35_01', 0, 0, .8, 1.4, 'walk'), 'walkcool': ('142_04', 0, 0, .8, 1.6, 'walk'), 'walkjoy': ('142_09', 0, 0, .8, 1.6, 'walk'), 'walkproud': ('142_06', 0, 0, .8, 1.6, 'walk'), 'run': ('09_01', 0, 0, .55, .9, 'walk'), 'back': ('111_01', 0, 0, .8, 1.6, 'back'), 'sideL': ('141_32', 0, 0, .7, 1.8, 'side'), 'sideR': ('141_33', 0, 0, .7, 1.8, 'side'), 'dance': ('90_30', 2, 0, 1.5, 4, 'idle', 'D'), 'gorilla': ('120_02', 0, 0, .8, 3, 'walk')}
ONCE = {'up1': ('140_01', 0, 0, 1.15, 'up'), 'up2': ('140_08', 0, 0, 1.15, 'up'), 'up3': ('140_09', 0, 0, 1.15, 'up'), 'up4': ('139_18', 0, 0, 1.15, 'up'), 'up5': ('111_06', 0, 0, 1.3, 'up'), 'duck1': ('14_02', 4.30, 5.02, .42, 'g'), 'duck2': ('14_02', 28.12, 28.84, .42, 'g'), 'duck3': ('17_10', 5.72, 6.48, .42, 'g'), 'duck4': ('17_10', 11.80, 12.46, .42, 'g'), 'duck5': ('14_03', 18.55, 19.2, .42, 'g'), 'wave': ('143_25', 0, 0, 3.5, 'g'), 'bow': ('113_02', 0, 0, 2.6, 'g'), 'joy': ('142_09', 1, 4, 3, 'g')}
MIR = {'angam.H1', 'angam.H2', 'neon.H2'}
def pick():
    E = []
    for r in json.load(open('raw/scan.json')):
        for q in r[2]: E.append(q)
    J = lambda q: q[7] > .22
    kick = [q for q in E if q[1][1] == 'F' and not (q[0] in ('88_06', '87_01', '90_08', '90_12', '85_15', '90_01', '127_23'))]; hand = [q for q in E if q[1][1] == 'H' and q[4] > .95 and q[0] not in ('85_15', '87_03', '90_08', '90_16', '85_04', '90_05', '90_06', '90_07', '90_17', '143_25', '88_06')]
    G = lambda *f: [q for q in kick if q[0] in f]
    front, side, rnd, low, tkd, fly, soc = G('135_04', '135_01'), G('135_11'), G('135_07'), G('141_14', '143_24'), G('144_05', '144_09'), G('75_16', '90_05', '90_06', '90_07'), G('74_03', '74_04', '74_05', '74_06')
    # two signature kicks each: nobody shares one
    S = {'ravana': [side[0], front[0]], 'mahasona': [front[3 % len(front)], soc[0]], 'surya': [fly[0], side[1]], 'vidula': [rnd[0], side[2]], 'hima': [side[3], low[0]], 'tharu': [rnd[1], front[1]], 'gini': [fly[1], rnd[2]], 'naga': [tkd[0], low[1]], 'gurulu': [fly[2], tkd[1]], 'yanthra': [front[2], soc[1]], 'ulama': [tkd[2], low[2]], 'vega': [rnd[3], fly[3]], 'sinha': [soc[2], side[4]], 'grahana': [side[5], tkd[3]], 'malli': [low[3], soc[3]], 'kavi': [tkd[4], low[4 % len(low)]], 'neon': [side[6], (tkd + rnd)[-1]], 'angam': [(rnd + front)[4], tkd[1]]}
    W = {'ravana': ['14_01', '143_23'], 'mahasona': ['15_13'], 'surya': ['14_03'], 'vidula': ['14_01'], 'hima': ['14_02'], 'tharu': ['14_03'], 'gini': ['143_23', '80_10', '141_14'], 'naga': ['86_06', '141_14'], 'gurulu': ['15_13'], 'yanthra': ['13_17'], 'ulama': ['86_06', '141_14'], 'vega': ['13_18', '80_10'], 'sinha': ['13_17'], 'grahana': ['86_06', '17_10', '14_02'], 'malli': ['79_08', '14_02', '15_13'], 'kavi': ['80_10', '14_03', '15_13'], 'neon': ['17_10', '13_17'], 'angam': ['143_23', '141_14', '113_13', '14_02']}
    new = ['mohini', 'kalu', 'thera', 'sona', 'khanja', 'labhiya', 'kinduri', 'gopalu', 'sura']; took = {(q[0], q[1], q[2]) for v in S.values() for q in v}; pool = [q for q in kick if (q[0], q[1], q[2]) not in took]; pool.sort(key=lambda q: -q[3])
    spare = [S[f][0] for f in ('gurulu', 'gini', 'vega', 'naga', 'vidula', 'tharu', 'sinha', 'surya', 'ravana', 'hima', 'ulama', 'grahana')] + [S[f][1] for f in ('vidula', 'gini', 'gurulu', 'sinha', 'hima', 'surya')]
    for f in new:  # two kicks nobody else has, from two different takes when there are enough
        S[f] = []
        for h in ('H1', 'H2'):
            if pool: q = next((q for q in pool if not S[f] or q[0] != S[f][0][0]), pool[0]); pool.remove(q)
            else: q = spare.pop(0); MIR.add(f'{f}.{h}')  # the same leg movement turned round to the other side
            S[f].append(q)
    # the big men keep a foot on the ground: a heavy push kick and a shin kick, no cartwheels
    S['thera'] = [front[2], soc[0]]; S['sona'][0] = front[-1]; MIR.update({'thera.H1', 'thera.H2', 'sona.H1'})
    W2 = {'mohini': ['143_23', '54_12'], 'kalu': ['14_03', '80_10'], 'thera': ['13_17', '15_13'], 'sona': ['86_06', '15_13'], 'khanja': ['80_10', '14_01'], 'labhiya': ['14_02', '17_10'], 'kinduri': ['141_14', '113_13'], 'gopalu': ['86_06', '14_03'], 'sura': ['13_17', '14_02']}
    # the comedy three: turned-round kicks of others, and strikes from what is left
    tri = ['basic', 'shape', 'thadi']; W2.update({'basic': ['14_03', '17_10'], 'shape': ['143_23', '141_14'], 'thadi': ['13_17', '15_13']}); S.update({'basic': [soc[1], low[0]], 'shape': [rnd[0], tkd[0]], 'thadi': [front[0], soc[2]]}); MIR.update(f'{f}.{h}' for f in tri for h in ('H1', 'H2'))
    # five for the videos: other fighters' kicks turned round to the other side
    five = ['sedas', 'kukka', 'dinel', 'gindari', 'party']; W2.update({'sedas': ['14_03'], 'kukka': ['86_06'], 'dinel': ['15_13'], 'gindari': ['86_06'], 'party': ['14_03', '86_06']}); S.update({'sedas': [fly[0], rnd[3]], 'kukka': [side[0], tkd[1]], 'dinel': [front[2], soc[3 % len(soc)]], 'gindari': [fly[3], low[1]], 'party': [low[2], side[4]]}); MIR.update(f'{f}.{h}' for f in five for h in ('H1', 'H2'))
    six = ['andare']; W2['andare'] = ['86_06', '90_06']; S['andare'] = [front[1], low[0]]; MIR.update({'andare.H1', 'andare.H2'})
    used = set(); out = {}; lent = set()
    def take(f, key, slot=''):
        if all((q[0], q[1], q[2]) in used for q in hand):  # out of clean takes: another fighter's strike from the other hand
            o = [k for k in out if k.endswith(slot) and k.split('.')[0] not in new + tri + five + six and k not in lent][0]; lent.add(o); MIR.add(f + slot); return [*out[o][:3]]
        c = [q for w in W[f] for q in hand if q[0] == w and (q[0], q[1], q[2]) not in used] or [q for q in hand if (q[0], q[1], q[2]) not in used]; q = max(c, key=key); used.add((q[0], q[1], q[2])); return q
    ids = list(W)
    for ids in (list(W), new, tri, five, six):
        W.update(W2)
        for f in ids: out[f + '.H0'] = (*take(f, lambda q: q[3] + q[5] * 4, '.H0')[:3], 1)
        for n in range(3):
            for f in ids: out[f + f'.L{n}'] = (*take(f, lambda q: q[5] * 6 + q[3] * .4 + (3 if (q[1] == 'LH') == (n != 1) else 0), f'.L{n}')[:3], 0)
        for f in ids: out[f + '.H1'] = (*S[f][0][:3], 1); out[f + '.H2'] = (*S[f][1][:3], 1)
    return out
if __name__ == '__main__':
    st = pick(); jobs = [(strike, k, v) for k, v in st.items()] + [(loop, k, v) for k, v in {**LOOPS, **LOOPS5}.items()] + [(once, k, v) for k, v in ONCE.items()]; head = {}; blob = b''
    with ProcessPoolExecutor(10) as ex: R = [(k, v, ex.submit(f, v)) for f, k, v in jobs]; R = [(k, v, r.result()) for k, v, r in R]
    for k, v, (h, Q, p) in R:
        n = len(Q); h['n'] = n; h.update(dict(mir=1) if k in MIR else {}); h['o'] = len(blob); h['src'] = f'{v[0]}@{v[2] if h["k"] == "s" else v[1]}'; blob += np.round(Q * 32767).astype('<i2').tobytes() + np.round(p * 8000).astype('<i2').tobytes(); blob += b'\0' * (-len(blob) % 4); head[k] = h
        print(k, {a: b for a, b in h.items() if a not in ('o', 'k')})
    j = json.dumps(dict(fps=FPS, bones=SRC, clips=head), separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open('dist/t/moves.bin', 'wb').write(struct.pack('<I', len(j)) + j + blob); json.dump({k: {a: h[a] for a in h if a not in ('o', 'n')} for k, h in head.items()}, open('src/moves.json', 'w')); print(len(blob) // 1024, 'KB')
