# Builds the realistic fighters: MakeHuman (CC0) base body + shape targets + fitted clothes/hair -> dist/p/<id>.bin
import json, os, sys, glob, struct, functools
import numpy as np
from specs import SPECS, CROWD
R = 'raw/mh/makehuman/data/'; A = 'raw/mh_assets/x/'; H = 'raw/mh_hair/x/'; OUT = 'dist/p/'; os.makedirs(OUT, exist_ok=True)

def load_obj(p):
    V, T, F, G, g = [], [], [], [], ''
    for l in open(p, encoding='utf8', errors='ignore'):
        if l[:2] == 'v ': V.append([float(x) for x in l.split()[1:4]])
        elif l[:3] == 'vt ': T.append([float(x) for x in l.split()[1:3]])
        elif l[:2] == 'g ': g = l.split()[1] if len(l.split()) > 1 else ''
        elif l[:2] == 'f ':
            f = [(int(t.split('/')[0]) - 1, int(t.split('/')[1]) - 1 if '/' in t and t.split('/')[1] else 0) for t in l.split()[1:]]
            F.append(f); G.append(g)
    return np.array(V), np.array(T if T else [[0, 0]]), F, G
BV, BT, BF, BG = load_obj(R + '3dobjs/base.obj'); NV = len(BV)

@functools.lru_cache(None)
def target(n):
    p = R + 'targets/' + n + '.target'
    if not os.path.exists(p): raise SystemExit('no target ' + n)
    a = np.array([[float(x) for x in l.split()] for l in open(p, encoding='utf8', errors='ignore') if l.strip() and l[0] != '#'])
    d = np.zeros((NV, 3)); 
    if len(a): d[a[:, 0].astype(int)] = a[:, 1:4]
    return d

def split(v, lo, mid, hi): return [(mid, 1 - abs(v - .5) * 2), (lo, max(0, .5 - v) * 2), (hi, max(0, v - .5) * 2)]
def morph(s):
    V = BV.copy(); g = s.get('sex', 'male'); old = s.get('old', 0); ages = [('young', 1 - old), ('old', old)]
    for r, w in s.get('race', dict(caucasian=.55, african=.35, asian=.1)).items():
        for a, wa in ages:
            if w * wa: V += target(f'macrodetails/{r}-{g}-{a}') * w * wa
    mus = split(s.get('muscle', .7), 'minmuscle', 'averagemuscle', 'maxmuscle'); wei = split(s.get('weight', .5), 'minweight', 'averageweight', 'maxweight'); h = s.get('height', .6)
    for a, wa in ages:
        for m, wm in mus:
            for e, we in wei:
                k = wa * wm * we
                if not k: continue
                V += target(f'macrodetails/universal-{g}-{a}-{m}-{e}') * k
                if h != .5: V += target(f'macrodetails/height/{g}-{a}-{m}-{e}-' + ('maxheight' if h > .5 else 'minheight')) * k * abs(h - .5) * 2
                V += target(f'macrodetails/proportions/{g}-{a}-{m}-{e}-idealproportions') * k * s.get('ideal', .8)
    for n, w in s.get('t', {}).items():
        if '/l-' in n: V += target(n) * w + target(n.replace('/l-', '/r-')) * w
        elif '-left-' in n: V += target(n) * w + target(n.replace('-left-', '-right-')) * w
        else: V += target(n) * w
    return V

SK = json.load(open(R + 'rigs/default.mhskel')); JV = SK['joints']; BO = SK['bones']; MW = json.load(open(R + 'rigs/default_weights.mhw'))['weights']
joint = lambda V, n: V[JV[n]].mean(0)
BONES = ['hips', 'spine', 'chest', 'neck', 'head', 'jaw'] + [b + s for s in 'LR' for b in ('clav', 'arm', 'fore', 'ftw', 'hand', 'leg', 'shin', 'foot', 'toe')]
HEADOF = dict(hips='root', spine='spine05', chest='spine03', neck='neck01', head='head', jaw='jaw')
for s in 'LR': HEADOF.update({'clav' + s: 'clavicle.' + s, 'arm' + s: 'upperarm01.' + s, 'fore' + s: 'lowerarm01.' + s, 'ftw' + s: 'lowerarm02.' + s, 'hand' + s: 'wrist.' + s, 'leg' + s: 'upperleg01.' + s, 'shin' + s: 'lowerleg01.' + s, 'foot' + s: 'foot.' + s, 'toe' + s: 'toe2-1.' + s})
def mapbone(n):
    b, _, s = n.partition('.')
    if b in ('root', 'pelvis'): return 'hips'
    if b in ('spine05', 'spine04'): return 'spine'
    if b[:5] == 'spine' or b == 'breast': return 'chest'
    if b[:4] == 'neck': return 'neck'
    if b in ('jaw', 'special04', 'oris01', 'oris02') or b[:6] == 'tongue' or b in ('oris06', 'oris07') and s: return 'jaw'
    if b in ('clavicle', 'shoulder01'): return 'clav' + s
    if b[:8] == 'upperarm': return 'arm' + s
    if b == 'lowerarm01': return 'fore' + s
    if b == 'lowerarm02': return 'ftw' + s
    if b[:5] == 'wrist' or b[:6] == 'finger' or b[:4] == 'meta': return 'hand' + s
    if b[:8] == 'upperleg': return 'leg' + s
    if b[:8] == 'lowerleg': return 'shin' + s
    if b == 'foot': return 'foot' + s
    if b[:3] == 'toe': return 'toe' + s
    return 'head'
W = np.zeros((NV, len(BONES)))
for n, l in MW.items():
    j = BONES.index(mapbone(n)); a = np.array(l) if l else np.zeros((0, 2)); W[a[:, 0].astype(int), j] += a[:, 1]
W[W.sum(1) == 0, 0] = 1; W /= W.sum(1, keepdims=True)

def rot(ax, a):
    ax = ax / np.linalg.norm(ax); x, y, z = ax; c, s = np.cos(a), np.sin(a); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
FW = {}
for s in 'LR':
    for n in BO:
        if n.endswith('.' + s) and n[:6] == 'finger' and MW.get(n): FW[n] = np.array(MW[n])
def curl(V, amt):  # bends the fingers into a fist (amt 1) or a relaxed hand (amt .25)
    O = V.copy()
    for s in 'LR':
        h = lambda n: joint(V, n + '.' + s + '____head'); t = lambda n: joint(V, n + '.' + s + '____tail')
        across = h('finger5-1') - h('finger2-1'); fwd = h('finger3-1') - joint(V, 'wrist.' + s + '____head'); palm = np.cross(across, fwd) * (1 if s == 'L' else -1); palm /= np.linalg.norm(palm)
        # palm must point to the side the thumb closes on
        th = h('finger1-2') - h('finger2-1'); 
        for f in range(1, 6):
            M = np.eye(4)
            for k in range(1, 4):
                n = f'finger{f}-{k}'; p = h(n); d = t(n) - p; d /= np.linalg.norm(d)
                if f == 1: 
                    ax = np.cross(d, palm + across / np.linalg.norm(across) * 1.3); a = [.42, .62, .85][k - 1]
                else: ax = np.cross(d, palm); a = [1.28, 1.72, 1.12][k - 1]
                L = np.eye(4); L[:3, :3] = rot(ax, a * amt); L[:3, 3] = p - L[:3, :3] @ p; M = M @ L
                w = FW.get(n + '.' + s)
                if w is None: continue
                i = w[:, 0].astype(int); O[i] += ((V[i] @ M[:3, :3].T + M[:3, 3]) - V[i]) * w[:, 1:2]
    return O

@functools.lru_cache(None)
def mhclo(path):
    sc = {}; rows = []; dele = set(); mode = None; obj = None; mat = None
    for l in open(path, encoding='utf8', errors='ignore'):
        q = l.split()
        if not q or q[0][0] == '#': continue
        if q[0] in ('x_scale', 'y_scale', 'z_scale'): sc[q[0][0]] = (int(q[1]), int(q[2]), float(q[3]))
        elif q[0] == 'obj_file': obj = q[1]
        elif q[0] == 'material': mat = q[1]
        elif q[0] == 'verts': mode = 'v'
        elif q[0] == 'delete_verts': mode = 'd'
        elif q[0] == 'weights': mode = None
        elif q[0][0].isalpha(): continue
        elif mode == 'v':
            if len(q) == 1: rows.append([int(q[0])] * 3 + [1, 0, 0, 0, 0, 0])
            else: rows.append([int(x) for x in q[:3]] + [float(x) for x in q[3:6]] + ([float(x) for x in q[6:9]] if len(q) > 8 else [0, 0, 0]))
        elif mode == 'd':
            i = 0
            while i < len(q):
                if i + 2 < len(q) and q[i + 1] == '-': dele |= set(range(int(q[i]), int(q[i + 2]) + 1)); i += 3
                else: dele.add(int(q[i])); i += 1
    return sc, np.array(rows, float), dele, os.path.join(os.path.dirname(path), obj)
@functools.lru_cache(None)
def cobj(p): return load_obj(p)
def fit(path, V):
    sc, r, dele, op = mhclo(path); i = r[:, :3].astype(int); w = r[:, 3:6]
    k = np.array([abs(V[sc[a][0]][n] - V[sc[a][1]][n]) / sc[a][2] if a in sc else 1 for n, a in enumerate('xyz')])
    P = (V[i] * w[:, :, None]).sum(1) + r[:, 6:9] * k; cw = np.clip(w, 0, None); cw /= np.maximum(cw.sum(1, keepdims=True), 1e-6)
    return P, (W[i] * cw[:, :, None]).sum(1), dele, op

def tri(F): return [t for f in F for t in ([(f[0], f[1], f[2]), (f[0], f[2], f[3])] if len(f) == 4 else [(f[0], f[1], f[2])])]
def comps(F, n):
    p = list(range(n))
    def fd(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for f in F:
        a = fd(f[0][0])
        for v in f[1:]: p[fd(v[0])] = a
    return np.array([fd(i) for i in range(n)])
def pack(P, UV, F, Wt, nP=None, extra=None, two=False):
    # P metres; F list of polygons of (v, vt); welded normals, split on uv seams
    T = np.array(tri(F)); v = T[:, :, 0]; N = np.zeros_like(P); fn = np.cross(P[v[:, 1]] - P[v[:, 0]], P[v[:, 2]] - P[v[:, 0]])
    for c in range(3): np.add.at(N, v[:, c], fn)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    key, inv = np.unique(T.reshape(-1, 2), axis=0, return_inverse=True); vi = key[:, 0]; ti = key[:, 1]; w = Wt[vi]; o = np.argsort(-w, 1)[:, :4]; sw = np.take_along_axis(w, o, 1); sw /= sw.sum(1, keepdims=True)
    q = np.round(sw * 255).astype(int); q[:, 0] += 255 - q.sum(1)
    out = dict(pos=P[vi].astype('<f4'), nor=np.round(N[vi] * 127).astype('i1'), uv=UV[ti].astype('<f4'), si=o.astype('u1'), sw=q.astype('u1'), idx=inv.reshape(-1).astype('<u2' if len(key) < 65535 else '<u4'))
    if extra is not None: out['open'] = extra[vi].astype('<f4')
    return out
def save(id, joints, parts, meta):
    head = dict(J=joints, bones=BONES, parts=[], **meta); blob = b''
    for name, p in parts:
        h = dict(name=name)
        for k, a in p.items():
            b = a.tobytes(); h[k] = [len(blob), a.size, a.dtype.str[1:]]; blob += b + b'\0' * (-len(b) % 4)
        head['parts'].append(h)
    j = json.dumps(head, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(f'{OUT}{id}.bin', 'wb').write(struct.pack('<I', len(j)) + j + blob)

def find(k, n): 
    c = glob.glob(f'{A}{k}/{n}/{n}.mhclo') + glob.glob(f'{A}{k}/{n}/*.mhclo') + glob.glob(f'{H}{k}/{n}/*.mhclo')
    if not c: raise SystemExit('missing ' + n)
    return c[0].replace('\\', '/')
BODY = [f for f, g in zip(BF, BG) if g == 'body']; SKIRT = [f for f, g in zip(BF, BG) if g == 'helper-skirt']
def build(id, s):
    V = morph(s); V0 = V
    y0 = V[:13380, 1].min(); k = .1 * s.get('size', 1); M = lambda P: (P - [0, y0, 0]) * k
    J = {b: [round(float(x), 5) for x in M(joint(V, HEADOF[b] + '____head'))] for b in BONES}
    for b in 'LR': J['tip' + b] = [round(float(x), 5) for x in M(joint(V, 'finger3-1.' + b + '____head'))]
    J['crown'] = [0, round(float(M(V[:13380])[:, 1].max()), 5), 0]
    if s.get('belly'):  # a real stomach: the trunk and the cloth over it swell out, arms and joints stay where they are
        tw = np.clip(sum(W[:, BONES.index(b)] for b in ('hips', 'spine', 'chest')) + .5 * sum(W[:, BONES.index('leg' + b)] for b in 'LR'), 0, 1); sk = sorted({v for f in SKIRT for v, _ in f}); tw[sk] = 1; cy = joint(V, 'spine04____head') + [0, .35, 0]; h = V[:, 1] - cy[1]; g = np.exp(-(np.where(h > 0, h / 2.1, h / 2.3)) ** 2) * tw * s['belly']; nb = np.ones(len(V), bool); nb[sk] = False; g = np.where(nb, g * (1 - .55 * np.clip((h[sk].max() - .15 - h) / .5, 0, 1)), g); dz = V[:, 2] - cy[2]; V = V.copy(); V[:, 2] += g * np.where(dz > 0, .75 * np.minimum(1, dz / .9), .22 * np.maximum(-1, dz / .9)); V[:, 0] += g * .42 * np.clip(V[:, 0] / 1.2, -1, 1); o = np.zeros(len(V)); o[sk] = np.exp(-((h[sk] + .9) / 1.5) ** 2); V[:, 2] += o * np.where(dz > 0, .60, 0) * np.clip(dz / .6, 0, 1); V[:, 0] += o * -.10 * np.clip(V[:, 0] / 1.2, -1, 1)
    if s.get('hunch'):  # a bent back: each part of the spine leans on the one below it, the head comes back up, the arms hang from the moved shoulders
        P0 = {b: joint(V0, HEADOF[b] + '____head') for b in BONES}; RX = lambda a: np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); TR = {}; hs = s['hunch']; prev = (np.eye(3), P0['hips'], P0['hips'])
        for b, a in (('hips', 0), ('spine', .15), ('chest', .42), ('neck', .78), ('head', .10)):
            R0, c0, c1 = prev; at = c1 + R0 @ (P0[b] - c0); TR[b] = prev = (RX(a * hs), P0[b], at)
        TR['jaw'] = TR['head']; mv = lambda b, p: TR[b][2] + (p - TR[b][1]) @ TR[b][0].T
        for q in 'LR':
            TR['clav' + q] = (TR['chest'][0], P0['clav' + q], mv('chest', P0['clav' + q])); d0 = mv('clav' + q, P0['arm' + q])
            for b in ('arm', 'fore', 'ftw', 'hand'): TR[b + q] = (np.eye(3), P0['arm' + q], d0)
            for b in ('leg', 'shin', 'foot', 'toe'): TR[b + q] = TR['hips']
        N = V * 0; ws = W.sum(1)
        for i, b in enumerate(BONES):
            if W[:, i].any(): N += mv(b, V) * W[:, i:i + 1]
        V = np.where(ws[:, None] > .5, N / np.maximum(ws[:, None], 1e-6), V); J = {b: [round(float(x), 5) for x in M(mv(b, P0[b]))] for b in BONES}
        for b in 'LR': J['tip' + b] = [round(float(x), 5) for x in M(mv('hand' + b, joint(V0, 'finger3-1.' + b + '____head')))]
        J['crown'] = [0, round(float(M(V[:13380])[:, 1].max()), 5), 0]
    fist, op = curl(V, 1), curl(V, .22); dele = set(); parts = []
    waist = joint(V, 'spine05____head')[1]
    for c in s.get('clothes', []):
        n, _, which = c.partition(':'); P, w, d, o = fit(find('clothes', n), V); _, T, F, _ = cobj(o)
        if which:
            C = comps(F, len(P)); tops = {r for r in set(C) if (P[C == r][:, 1].max() > waist + 2.2)}
            keep = (lambda r: r in tops) if which == 'top' else (lambda r: r not in tops); F = [f for f in F if keep(C[f[0][0]])]
            d = {i for i in d if (V[i, 1] > waist) == (which == 'top')}
        if which == 'shorts':  # the trousers cut off at the knee and let out, so they hang loose
            for q in 'LR':
                a, b2 = joint(V, 'upperleg01.' + q + '____head'), joint(V, 'lowerleg01.' + q + '____head')
                if q == 'L': cut = b2[1] + .25; F = [f for f in F if any(P[v, 1] > cut for v, _ in f)]; used = {v for f in F for v, _ in f}; P = P.copy(); lowv = np.array([i in used and P[i, 1] < cut for i in range(len(P))]); P[lowv, 1] = cut
                sd = P[:, 0] > 0 if a[0] > 0 else P[:, 0] <= 0; u = np.clip((a[1] - P[:, 1]) / (a[1] - cut), 0, 1); ax = a[None] + (b2 - a)[None] * u[:, None]; r = P - ax; k3 = 1 + .34 * u ** 1.2 * sd; P[:, 0] = np.where(sd, ax[:, 0] + r[:, 0] * k3, P[:, 0]); P[:, 2] = np.where(sd, ax[:, 2] + r[:, 2] * k3, P[:, 2])
            d = {i for i in d if V[i, 1] > cut + .9}; which = 'bottom'
        dele |= d; parts.append((n + ('_' + which if which else ''), pack(M(P), T, F, w)))
    if s.get('sarong'):  # a long cloth hides the legs, so nothing can poke through it
        lo = joint(V, 'lowerleg01.L____head')[1] * .45 + joint(V, 'foot.L____head')[1] * .55; dele |= {i for i in range(13380) if lo < V[i, 1] < waist - .6 and abs(V[i, 0]) < 3.2}
    F = [f for f in BODY if not all(v in dele for v, _ in f)]
    parts.insert(0, ('body', pack(M(fist), BT, F, W, extra=(op - fist) * k)))
    if s.get('skirt'): parts.append(('skirt', pack(M(V), BT, SKIRT, W)))
    for k2, n in [('eyes', 'high-poly'), ('eyebrows', s.get('brow', 'eyebrow001')), ('eyelashes', s.get('lash', 'eyelashes01')), ('teeth', 'teeth_base')] + ([('hair', s['hair'])] if s.get('hair') else []):
        P, w, d, o = fit(find(k2, n), V); _, T, F2, _ = cobj(o)
        if k2 == 'eyes': F2 = [f for f in F2 if not all(T[t][0] > .84 and T[t][1] < .16 for _, t in f)]  # drop the clear outer shell
        parts.append((k2, pack(M(P), T, F2, w)))
    save(id, J, parts, dict(skin=s.get('skin', 'mA'), hair=s.get('hair'), brow=s.get('brow', 'eyebrow001')))
    print(id, 'height %.2f' % J['crown'][1], 'verts', sum(p['pos'].shape[0] for _, p in parts), os.path.getsize(f'{OUT}{id}.bin') // 1024, 'KB', [n for n, _ in parts], flush=True)
want = sys.argv[1:]
for id, s in {**SPECS, **CROWD}.items():
    if not want or id in want: build(id, s)
