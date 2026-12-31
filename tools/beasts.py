# Sculpts the heads that are not human (boar, lion, owl, eagle, goat skull, iron helm), the cobra hood and the small faces of Ravana.
# Everything is our own shape, put together from rounded pieces that melt into each other. -> dist/p/beasts.bin
# python tools/beasts.py     space: metres, x to the left hand, y up from the eye line, z forward from the middle of the head
import numpy as np, struct, json
def V(*a): return np.array(a, float)
def hexc(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]) ** 2.2
class S:
    def __init__(s, lo, hi, vox): s.lo, s.hi, s.vox, s.P, s.cut, s.paint = V(*lo), V(*hi), vox, [], [], None
    def ell(s, c, r, col, k=.02, rot=None, sym=True): s.P.append(('e', V(*c), V(*r), hexc(col), k, None if rot is None else R(*rot), sym)); return s
    def cap(s, a, b, ra, rb, col, k=.02, sym=True, sx=1.): s.P.append(('c', V(*a), V(*b), ra, rb, hexc(col), k, sym, sx)); return s
    def carve(s, c, r, col='#120a08', k=.008, rot=None): s.cut.append((V(*c), V(*r), hexc(col), k, None if rot is None else R(*rot))); return s
def R(x, y, z):
    cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
def ellip(p, r): k0 = np.linalg.norm(p / r, axis=-1); k1 = np.linalg.norm(p / (r * r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def field(s, p, col=False):
    q = p.copy(); q[..., 0] = np.abs(q[..., 0]); D, C, W = None, 0, 0
    for a in s.P:
        if a[0] == 'e': _, c, r, cc, k, m, sym = a; u = (q if sym else p) - c; u = u @ m if m is not None else u; d = ellip(u, r)
        else:
            _, A, B, ra, rb, cc, k, sym, sx = a; u = (q if sym else p) - A; e = B - A; t = np.clip((u @ e) / (e @ e), 0, 1); w = u - t[..., None] * e; w = w * [1 / sx, 1, 1]; d = np.linalg.norm(w, axis=-1) - (ra + (rb - ra) * t)
        if col: w = np.exp(-np.clip(d, -.05, .2) / .0045); C = C + w[..., None] * cc; W = W + w
        if D is None: D = d
        else: h = np.clip(.5 + .5 * (D - d) / k, 0, 1); D = D * (1 - h) + d * h - k * h * (1 - h)
    if col: C = C / np.maximum(W, 1e-30)[..., None]
    for c, r, cc, k, m in s.cut:
        u = q - c; u = u @ m if m is not None else u; d = -ellip(u, r)
        if col: w = np.clip(1 - np.abs(d) / .006, 0, 1) * (d > D - .006); C = C * (1 - w[..., None]) + cc * w[..., None]
        h = np.clip(.5 - .5 * (D - d) / k, 0, 1); D = D * (1 - h) + d * h + k * h * (1 - h)
    return (D, C) if col else D
def mesh(s):
    n = np.ceil((s.hi - s.lo) / s.vox).astype(int) + 1; g = np.stack(np.meshgrid(*[s.lo[i] + np.arange(n[i]) * s.vox for i in range(3)], indexing='ij'), -1); D = field(s, g); I = D < 0
    o = np.array([[i, j, k] for i in (0, 1) for j in (0, 1) for k in (0, 1)]); N = n - 1; sl = lambda a, c: a[c[0]:c[0] + N[0], c[1]:c[1] + N[1], c[2]:c[2] + N[2]]
    cnt = sum(sl(I, c).astype(int) for c in o); act = (cnt > 0) & (cnt < 8); ix = np.argwhere(act); vid = -np.ones(N, int); vid[act] = np.arange(len(ix)); acc = np.zeros((len(ix), 3)); m = np.zeros(len(ix)); d8 = [D[tuple((ix + c).T)] for c in o]
    for a in range(8):
        for b in range(a + 1, 8):
            if np.abs(o[a] - o[b]).sum() != 1: continue
            x = (d8[a] < 0) != (d8[b] < 0); t = d8[a][x] / (d8[a][x] - d8[b][x]); acc[x] += o[a] + (o[b] - o[a]) * t[:, None]; m[x] += 1
    P = s.lo + (ix + acc / m[:, None]) * s.vox; F = []
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3; e = np.eye(3, dtype=int); a = I; b = np.roll(I, -1, ax); ch = np.argwhere(a != b); ch = ch[(ch[:, ax] < N[ax]) & (ch[:, u] > 0) & (ch[:, w] > 0) & (ch[:, u] < N[u]) & (ch[:, w] < N[w])]
        q = [vid[tuple((ch - x).T)] for x in (0 * e[u], e[u], e[u] + e[w], e[w])]; f = np.stack(q, 1); ins = I[tuple(ch.T)]; f[~ins] = f[~ins][:, ::-1]; F.append(f)
    F = np.concatenate(F)
    for _ in range(2): d, h = field(s, P), 1e-3; G = np.stack([field(s, P + h * np.eye(3)[i]) - field(s, P - h * np.eye(3)[i]) for i in range(3)], 1) / (2 * h); P = P - G * np.clip(d, -s.vox, s.vox)[:, None] / np.maximum((G * G).sum(1), .2)[:, None]
    h = .0012; G = np.stack([field(s, P + h * np.eye(3)[i]) - field(s, P - h * np.eye(3)[i]) for i in range(3)], 1); Nn = G / np.maximum(np.linalg.norm(G, axis=1), 1e-9)[:, None]; C = field(s, P, True)[1]
    # soft shadow in the hollows
    ao = sum(np.clip(field(s, P + Nn * r) / r, 0, 1) for r in (.008, .02, .04)) / 3; C = C * (.30 + .70 * ao)[:, None]
    if s.paint: C = s.paint(P, Nn, C)
    T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    if ((np.cross(b - a, c - a) * Nn[T[:, 0]]).sum(1) > 0).mean() < .5: T = T[:, ::-1]
    return P, Nn, np.clip(C, 0, 1), T
def noise(p, f, seed=0): r = np.random.default_rng(seed); k = r.normal(size=(9, 3)) * f; ph = r.uniform(0, 6.28, 9); return np.sin(p @ k.T + ph).mean(1)
M = {}
# ---- boar: Mahasona
H, H2, PK = '#3b2c25', '#2a1f1a', '#6e4238'
b = S((-.21, -.30, -.20), (.21, .23, .34), .0072)
b.ell((0, .03, -.03), (.105, .105, .125), H).cap((0, .015, .05), (0, -.062, .235), .082, .050, H, .03).ell((0, -.070, .262), (.056, .048, .022), PK, .010).ell((.068, -.055, .06), (.052, .060, .075), H, .03).cap((.018, .056, .118), (.092, .074, .062), .021, .016, H2, .012).cap((0, .03, .10), (0, -.02, .215), .030, .020, H2, .02)
for i in range(4): b.cap((.004, .002 - i * .016, .158 + i * .022), (.050, .004 - i * .019, .134 + i * .024), .0085, .005, H2, .006)
b.cap((0, -.05, -.05), (0, -.25, -.075), .100, .118, H, .04).ell((.128, .132, -.035), (.042, .085, .015), H2, .012, (-.25, .5, -.55)).carve((.128, .138, -.020), (.024, .058, .012), '#5a2f28', .006, (-.25, .5, -.55)).carve((.052, .026, .128), (.023, .016, .020), '#0c0504').carve((.021, -.066, .284), (.011, .014, .016)).carve((0, -.120, .20), (.075, .016, .12), '#3a0c0a', .008)
M['boar'] = b
b = S((-.10, -.22, -.04), (.10, -.07, .27), .0072); b.cap((0, -.130, .02), (0, -.142, .195), .046, .030, H, .02).ell((0, -.128, .205), (.034, .022, .030), H2, .012).carve((0, -.108, .17), (.026, .014, .075), '#4a100c', .006); M['boarJ'] = b
# ---- lion: Sinha
T1, T2, CR = '#9a5f24', '#6e3c14', '#d3ab72'
b = S((-.17, -.26, -.18), (.17, .20, .24), .0068)
b.ell((0, .035, -.02), (.098, .098, .110), T1).ell((.030, -.040, .122), (.036, .035, .050), CR, .016).cap((0, .060, .070), (0, -.004, .158), .036, .026, T1, .02).ell((0, -.006, .172), (.027, .015, .015), '#3a1a14', .007).ell((.060, -.035, .055), (.050, .056, .060), T1, .025).cap((.020, .056, .108), (.078, .056, .062), .020, .017, T2, .012).ell((.088, .118, -.02), (.034, .040, .014), T2, .012, (-.2, .4, -.5)).cap((0, -.05, -.05), (0, -.22, -.07), .090, .100, T2, .04)
b.carve((.044, .028, .116), (.022, .014, .020), '#140804').carve((0, -.082, .10), (.050, .018, .085), '#4e0f0c', .008).carve((0, -.030, .176), (.0022, .024, .02), '#3a1a14', .004).carve((.010, -.008, .188), (.006, .005, .008), '#0a0404', .003)
for i in range(3): b.cap((.016 + i * .004, -.030 - i * .011, .172 - i * .004), (.055, -.034 - i * .012, .145), .0026, .0016, T2, .003)
M['lion'] = b
import copy; M['lionS'] = copy.copy(b); M['lionS'].vox = .0145
b = S((-.09, -.20, -.02), (.09, -.07, .20), .0068); b.cap((0, -.135, .03), (0, -.150, .118), .044, .034, CR, .02).ell((0, -.156, .128), (.036, .024, .030), CR, .012).carve((0, -.118, .09), (.034, .022, .068), '#4e0f0c', .006).ell((0, -.128, .085), (.018, .007, .040), '#a3403c', .004); M['lionJ'] = b
# ---- owl: Ulama
O1, O2, O3 = '#4c3826', '#2b1f17', '#a98a5e'
b = S((-.17, -.24, -.16), (.17, .22, .18), .0068)
b.ell((0, .025, -.015), (.108, .112, .108), O1).ell((.048, .004, .074), (.056, .068, .030), O3, .010, (0, .42, .12)).cap((.004, .020, .112), (.050, .066, .092), .017, .017, O2, .010).cap((.050, .066, .092), (.112, .165, .015), .017, .006, O2, .010).cap((0, .030, .100), (0, -.004, .130), .015, .017, '#1c1612', .006).cap((0, -.004, .130), (0, -.054, .124), .017, .004, '#1c1612', .006).cap((0, -.05, -.02), (0, -.20, -.04), .088, .10, O2, .03).carve((.046, .010, .110), (.026, .026, .020), '#0c0806')
b.paint = lambda P, N, C: C * (1 + .55 * noise(P * [1, .35, 1], 190, 3))[:, None]
M['owl'] = b
# ---- eagle: Gurulu
E1, E2, Y1 = '#8a6a48', '#4e3724', '#d28f1c'
b = S((-.14, -.26, -.20), (.14, .17, .24), .0066)
b.ell((0, .035, -.02), (.082, .082, .105), E1).cap((0, .020, .070), (0, .010, .150), .040, .026, Y1, .012, sx=.82).cap((0, .010, .150), (0, -.022, .186), .025, .013, Y1, .010, sx=.8).cap((0, -.022, .186), (0, -.066, .180), .013, .003, '#6a4410', .008).cap((.014, .052, .100), (.074, .064, .034), .016, .013, E2, .008).cap((0, -.05, -.04), (0, -.24, -.06), .078, .10, E1, .04).ell((.045, -.015, .04), (.035, .04, .05), E1, .02).carve((.050, .030, .082), (.017, .014, .018), '#140a04').carve((.013, .024, .128), (.004, .004, .010), '#2a1604', .003)
b.paint = lambda P, N, C: C * (1 + (.45 * noise(P * [1, .5, .5], 170, 5)) * (P[:, 2] < .08))[:, None]
M['eagle'] = b
b = S((-.06, -.10, .0), (.06, .02, .19), .0066); b.cap((0, -.030, .05), (0, -.044, .145), .028, .010, '#b87a18', .01, sx=.85).carve((0, -.018, .10), (.016, .012, .055), '#7a1c14', .005); M['eagleJ'] = b
# ---- goat skull: Gopalu
B1, B2 = '#b9a582', '#7d6a4c'
b = S((-.21, -.18, -.17), (.21, .17, .18), .0066)
b.ell((0, .040, -.02), (.080, .084, .100), B1).cap((0, .000, .055), (0, -.088, .112), .050, .031, B1, .02).cap((.066, -.004, .040), (.036, -.052, .092), .016, .012, B1, .010).cap((.014, .036, .096), (.070, .040, .052), .018, .014, B1, .010).ell((.142, .038, -.03), (.060, .024, .013), '#4a3524', .012, (.2, .5, -.25)).cap((0, -.04, -.04), (0, -.17, -.05), .055, .06, '#3a2c20', .02).carve((.040, .004, .092), (.027, .024, .034), '#0a0504', .008).carve((.010, -.046, .124), (.011, .024, .022), '#0a0504', .006, (0, 0, -.3)).carve((.055, -.052, .055), (.018, .026, .030), '#1a100a', .008)
for i in range(3): b.cap((.010 + i * .014, .075, .064 - i * .010), (.022 + i * .018, .118 - i * .01, .020 - i * .01), .0018, .0012, B2, .003)
b.paint = lambda P, N, C: C * (1 + .35 * noise(P, 120, 7) + .2 * noise(P, 340, 8))[:, None]
M['skull'] = b
b = S((-.09, -.19, -.03), (.09, -.06, .15), .0062); b.cap((.056, -.080, .010), (.040, -.136, .065), .015, .014, B1, .01).cap((.040, -.136, .065), (0, -.142, .108), .014, .016, B1, .012); b.paint = M['skull'].paint; M['skullJ'] = b
# ---- iron helm with a face inside: Kalavela
I1, I2, SK = '#3c3d42', '#23242a', '#5a2a20'
b = S((-.15, -.24, -.17), (.15, .20, .18), .0066)
b.ell((0, .042, -.012), (.110, .118, .122), I1).cap((0, .165, -.02), (0, .070, .112), .013, .017, I2, .008).cap((0, .165, -.02), (0, .06, -.125), .013, .012, I2, .008).cap((0, .036, .118), (.092, .070, .070), .017, .015, I2, .006).cap((0, .036, .116), (0, -.040, .122), .013, .010, I2, .006).ell((0, -.070, .050), (.070, .056, .062), SK, .010).cap((.084, -.005, .060), (.066, -.130, .062), .024, .017, I1, .007).cap((.030, -.128, .085), (.066, -.130, .062), .018, .018, I2, .010).cap((0, -.128, .092), (.030, -.128, .085), .020, .018, I2, .010).cap((0, -.05, -.05), (0, -.20, -.05), .092, .096, I2, .03).carve((.042, .010, .106), (.030, .017, .030), '#0a0302', .005, (0, 0, .28)).carve((0, -.078, .118), (.032, .011, .020), '#140403', .004)
b.paint = lambda P, N, C: C * (1 + .22 * noise(P, 150, 9))[:, None]
M['helm'] = b
# ---- cobra hood behind the queen's head
G1, G2, TN = '#1f6a44', '#0d3424', '#b3a06c'
b = S((-.32, -.34, -.24), (.32, .50, .16), .0105)
b.ell((0, .10, -.150), (.225, .290, .030), G1, .02, sym=False).cap((.16, .02, -.145), (.20, .20, -.120), .030, .026, G1, .03).cap((.20, .20, -.12), (.11, .36, -.115), .026, .026, G1, .03).cap((0, .33, -.135), (0, .425, -.075), .060, .050, G1, .03).ell((0, .425, -.02), (.072, .040, .095), G1, .02).cap((.02, .447, .010), (.055, .447, -.02), .014, .012, G2, .008).cap((0, -.10, -.15), (0, -.30, -.14), .075, .055, G1, .05).carve((0, .405, .055), (.05, .004, .045), '#0a0504', .003)
def hood(P, N, C):
    f = (N[:, 2] > .25) & (P[:, 1] < .37); band = .72 + .28 * np.cos(P[:, 1] * 165); r = np.abs(P[:, 0]); t = hexc(TN) * band[:, None]; k = np.clip((.165 - r) / .03, 0, 1) * f; C = C * (1 - k[:, None]) + t * k[:, None]
    e = np.hypot(r - .135, (P[:, 1] - .19) * .75); k = np.clip((.036 - e) / .008, 0, 1) * f; C = C * (1 - k[:, None]) + hexc('#0c130e') * k[:, None]; k = np.clip((.007 - np.abs(e - .036)) / .003, 0, 1) * f; return C * (1 - k[:, None]) + hexc('#d8c07a') * k[:, None]
b.paint = hood; M['hood'] = b
# ---- the small faces beside Ravana's own
G, GD, SKN, BD = '#c8923c', '#8a5a1c', '#7a4a2c', '#140c08'
b = S((-.10, -.14, -.10), (.10, .30, .12), .0125)
b.ell((0, 0, 0), (.064, .088, .074), SKN).cap((0, .02, .066), (0, -.014, .086), .009, .013, SKN, .010).cap((.012, .030, .070), (.044, .034, .050), .008, .006, BD, .006).ell((0, -.072, .036), (.044, .036, .040), BD, .012).cap((.0, -.030, .076), (.026, -.040, .064), .0075, .005, BD, .004).ell((.024, .012, .066), (.010, .006, .008), '#e8d8b0', .003).ell((0, .066, 0), (.076, .026, .080), G, .006, sym=False).cap((0, .075, 0), (0, .150, 0), .064, .040, G, .008, sym=False).ell((0, .112, 0), (.066, .009, .068), GD, .004, sym=False).ell((0, .152, 0), (.050, .009, .052), GD, .004, sym=False).cap((0, .16, 0), (0, .235, 0), .032, .010, G, .006, sym=False).ell((0, .250, 0), (.013, .016, .013), G, .004, sym=False).ell((0, .092, .070), (.018, .028, .010), GD, .004)
M['mini'] = b
head, blob = [], b''
for n, s in M.items():
    P, N, C, T = mesh(s); assert len(P) < 65536
    q = dict(n=n, v=len(P), t=len(T), lo=P.min(0).round(5).tolist(), hi=P.max(0).round(5).tolist()); lo, hi = np.array(q['lo']), np.array(q['hi']); a = np.round((P - lo) / (hi - lo) * 65535).clip(0, 65535).astype('<u2'); nn = np.round(N * 127).astype('i1'); c = np.round(C ** (1 / 2.2) * 255).astype('u1'); q['o'] = len(blob)
    for x in (a, T.astype('<u2'), nn, c): y = x.tobytes(); blob += y + b'\0' * (-len(y) % 4)
    head.append(q); print(n, len(P), 'points', len(T), 'triangles')
j = json.dumps(head, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open('dist/p/beasts.bin', 'wb').write(struct.pack('<I', len(j)) + j + blob); print((len(blob) + len(j)) // 1024, 'KB')
