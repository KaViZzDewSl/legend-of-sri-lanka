# BVH reader: world rotations (matrices) and joint positions in metres at 60 fps.
import numpy as np, glob, os
def R(ax, a):
    c, s = np.cos(a), np.sin(a); o = np.zeros(a.shape + (3, 3)); i = 'XYZ'.index(ax); j, k = (i + 1) % 3, (i + 2) % 3
    o[..., i, i] = 1; o[..., j, j] = c; o[..., k, k] = c; o[..., j, k] = -s; o[..., k, j] = s; return o
def load(f):
    L = open(f).read().split('MOTION'); names, par, off, ch, st = [], [], [], [], []; cur = -1; end = False
    for l in L[0].split('\n'):
        q = l.split()
        if not q: continue
        if q[0] in ('ROOT', 'JOINT'): names.append(q[1]); par.append(cur); off.append(None); ch.append([]); new = len(names) - 1
        elif q[0] == 'End': end = True
        elif q[0] == '{': st.append(cur); cur = cur if end else new
        elif q[0] == '}': cur = st.pop(); end = False
        elif q[0] == 'OFFSET' and not end: off[cur] = [float(x) for x in q[1:]]
        elif q[0] == 'CHANNELS': ch[cur] = q[2:]
    M = L[1].strip().split('\n'); ft = float(M[1].split()[-1]); D = np.array(' '.join(M[2:]).split(), np.float32).reshape(len(M) - 2, -1); k = max(1, round((1 / 60) / ft)); D = D[1:][::k].astype(float)
    n = len(D); W = {}; P = {}; c = 0
    for i, nm in enumerate(names):
        r = np.broadcast_to(np.eye(3), (n, 3, 3)); t = np.broadcast_to(np.array(off[i]), (n, 3)).copy()
        for h in ch[i]:
            v = D[:, c]; c += 1
            if h[1:] == 'position': t[:, 'XYZ'.index(h[0])] = v + (off[i]['XYZ'.index(h[0])] if par[i] < 0 else 0)
            else: r = r @ R(h[0], np.radians(v))
        p = par[i]
        if p < 0: W[nm], P[nm] = r, t
        else: pn = names[p]; W[nm] = W[pn] @ r; P[nm] = P[pn] + (W[pn] @ t[:, :, None])[:, :, 0]
    O = dict(zip(names, np.array(off))); PAR = {n2: (names[p] if p >= 0 else None) for n2, p in zip(names, par)}
    leg = np.linalg.norm(O['LeftLeg']) + np.linalg.norm(O['LeftFoot']); s = .84 / leg
    for k2 in P: P[k2] = P[k2] * s
    return dict(W=W, P=P, O=O, par=PAR, s=s, n=n, id=os.path.basename(f)[:-4])
