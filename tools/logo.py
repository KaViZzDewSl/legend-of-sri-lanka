# The painted name: letter skeletons -> slanted brush -> dry edges -> cracked lava with a gold bevel. python tools/logo.py -> dist/logo.webp, raw/logo/logo.png
import numpy as np
from PIL import Image
from scipy import ndimage as N
from scipy.spatial import cKDTree
rng = np.random.default_rng(11)
A = np.asarray(Image.open('raw/logo/letters.webp').convert('L')).astype(np.float32) / 255
H, W = 1120, 2400; pad = np.zeros((H, W), np.float32); pad[:1000] = A; A = pad
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
def noise(sx, sy, ang=0, seed=0):
    r = np.random.default_rng(seed)
    if min(sx, sy) >= 40: k = 8; n = N.gaussian_filter(r.standard_normal((H // k + 60, W // k + 60)).astype(np.float32), (sy / k, sx / k)); n = N.zoom(n[30:30 + H // k + 1, 30:30 + W // k + 1], k, order=1)[:H, :W]; return n / n.std()
    n = r.standard_normal((H + 400, W + 400)).astype(np.float32); n = N.gaussian_filter(n, (sy, sx)); 
    if ang: n = N.rotate(n, ang, reshape=False, order=1, mode='wrap')
    n = n[200:200 + H, 200:200 + W]; return n / n.std()
sm = lambda e0, e1, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - e0) / (e1 - e0), 0, 1))
# a little life in the line, and a lean to the right
dx, dy = noise(90, 90, seed=1) * 5 + (Y - 600) * .10, noise(90, 90, seed=2) * 5
M = N.map_coordinates(A, [Y + dy, X + dx], order=1)
def nib(a, b, deg):
    s = int(a) + 2; y, x = np.mgrid[-s:s + 1, -s:s + 1]; t = np.radians(deg); u, v = x * np.cos(t) + y * np.sin(t), -x * np.sin(t) + y * np.cos(t); return (u / a) ** 2 + (v / b) ** 2 <= 1
B = N.distance_transform_edt(M > .5) > 7.5; B = N.binary_dilation(B, nib(32, 6, -40))
# the stroke under the name: one sweep of the brush, thick in the middle, broken at the end
t = np.linspace(0, 1, 1400); px = 150 + t * 2080; py = 868 - 70 * np.sin(t * 3.1) + 96 * (t - .30) ** 2 * 1.0 + 26 * np.sin(t * 6.0 + .6); wd = 34 * np.sin(np.clip(t * 1.02, 0, 1) * np.pi) ** .55 * (1 - .35 * t) + 3
D, I = cKDTree(np.c_[px, py]).query(np.c_[X.ravel(), Y.ravel()], workers=-1); D = D.reshape(H, W); I = I.reshape(H, W); sw = wd[I] - D; T = t[I]
streak = noise(38, 3.2, 0, 5) * .5 + noise(160, 4.2, 0, 6) * .7; sw = sw - np.maximum(0, streak * .9 + .1) * (4 + 26 * sm(.45, 1, T) + 14 * sm(.12, 0, T))
S = sw > 0
d = N.distance_transform_edt(B) - N.distance_transform_edt(~B)
dry = noise(60, 2.6, 38, 7); wear = sm(.45, 1.6, noise(150, 150, seed=9)); rough = noise(5, 5, seed=3) * .35 + noise(24, 24, seed=4) * 1.9
d = d + rough - np.maximum(0, dry - .9) * (7 * wear)
F = (d > 0) | S; L0 = F.copy()
# drops thrown off the brush
for _ in range(64):
    u = rng.random(); cx, cy = 150 + u * 2100, (300 if rng.random() < .35 else 800) + rng.normal(0, 95); r = abs(rng.normal(0, 3.6)) + 1.6; a = rng.random() * 3; e = 1 + rng.random() * .7
    x0, x1, y0, y1 = [int(v) for v in (max(0, cx - 30), min(W, cx + 30), max(0, cy - 30), min(H, cy + 30))]; q = (slice(y0, y1), slice(x0, x1)); U = (X[q] - cx) * np.cos(a) + (Y[q] - cy) * np.sin(a); V = -(X[q] - cx) * np.sin(a) + (Y[q] - cy) * np.cos(a); F[q] |= (U / e) ** 2 + V ** 2 < r * r
lab, n = N.label(F); sz = N.sum(F, lab, range(n + 1)); F &= sz[lab] > 14; F = N.binary_opening(F, iterations=1)
a = np.clip(N.gaussian_filter(F.astype(np.float32), 1.0) * 1.6 - .3, 0, 1)
di = N.distance_transform_edt(F).astype(np.float32); do = N.distance_transform_edt(~L0).astype(np.float32)
# height: rounded shoulder, flat top, brush grain and cracks cut into it
h = 22 * np.sqrt(np.clip(1 - (1 - np.clip(di / 27, 0, 1)) ** 2, 0, 1)); h = N.gaussian_filter(h, 1.6)
P = np.c_[rng.random(1500) * W, rng.random(1500) * H]; wx, wy = X + noise(9, 9, seed=21) * 5, Y + noise(9, 9, seed=22) * 5; q, _ = cKDTree(P).query(np.c_[wx.ravel(), wy.ravel()], k=2, workers=-1); ck = (q[:, 1] - q[:, 0]).reshape(H, W).astype(np.float32)
cw = .7 + 1.5 * sm(-.6, 1.4, noise(70, 70, seed=23)); crack = sm(cw * 2.2, cw * .6, ck) * sm(5, 12, di) * sm(-1.0, .3, noise(55, 55, seed=24))
h2 = h + noise(30, 2.2, 38, 31) * .22 + noise(2, 2, seed=32) * .35 - crack * 5
gy, gx = np.gradient(h2); nz = 1 / np.sqrt(1 + (gx * 1.15) ** 2 + (gy * 1.15) ** 2); nx, ny = -gx * 1.15 * nz, -gy * 1.15 * nz
def lit(L): L = np.array(L, float); L /= np.linalg.norm(L); return np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
key = lit([-.45, -.80, .55]); rim = lit([.6, .75, .25]); spec = lit([-.30, -.62, .95]) ** 26
v = np.clip((Y - 260) / 520, 0, 1)[..., None]; C = lambda *c: np.array(c, np.float32)
base = C(.86, .10, .035) * (1 - v) + C(.36, .015, .02) * v
col = base * (.30 + 1.05 * key[..., None]) + C(1, .30, .06) * (rim ** 2)[..., None] * .55 + C(1, .80, .60) * spec[..., None] * .55
gold = sm(7.4, 5.6, di) * sm(8, 13, N.maximum_filter(di, 31)) * F; gc = C(1, .78, .36) * (.28 + 1.15 * key[..., None]) + C(1, .95, .8) * (spec ** .6)[..., None] * .45 + C(.75, .25, .05) * rim[..., None] * .5; col = col * (1 - gold[..., None]) + gc * gold[..., None]
hot = crack[..., None]; glow = N.gaussian_filter(crack, 5)[..., None]; col = col * (1 - hot * .9) + (C(1, .86, .42) * hot ** 1.5 + C(1, .38, .04) * hot) * .95 + C(1, .26, .03) * glow * 1.1
col = np.clip(col, 0, 1) ** .92
# thick dark side below the letters, then heat around them
side = np.zeros((H, W), np.float32)
for k in range(1, 15): side = np.maximum(side, N.shift(a, (k, k * .25), order=1) * (1 - k / 60))
sc = C(.17, .02, .015) * (1 + .5 * (noise(2, 14, seed=40) * .3)[..., None]); shadow = N.gaussian_filter(side, 16) * .75; heat = np.exp(-do / 26) * .34
out = np.zeros((H, W, 4), np.float32)
def over(rgb, al): 
    global out; al = al[..., None]; A0 = out[..., 3:]; na = al + A0 * (1 - al); out[..., :3] = np.where(na > 1e-5, (rgb * al + out[..., :3] * A0 * (1 - al)) / np.maximum(na, 1e-5), 0); out[..., 3:] = na
over(np.broadcast_to(C(1, .24, .03), (H, W, 3)), heat); over(np.broadcast_to(C(.04, .005, .005), (H, W, 3)), shadow * .8); over(np.clip(sc, 0, 1), side); over(col, a)
ys, xs = np.where(F); y0, y1, x0, x1 = max(0, ys.min() - 34), min(H, ys.max() + 44), max(0, xs.min() - 40), min(W, xs.max() + 40)
im = Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').crop((x0, y0, x1, y1)); im.save('raw/logo/logo.png'); im.resize((1300, round(1300 * im.height / im.width)), Image.LANCZOS).save('dist/logo.webp', quality=88, method=6)
bg = Image.new('RGBA', im.size, (24, 10, 8, 255)); bg.alpha_composite(im); bg.convert('RGB').resize((1300, round(1300 * im.height / im.width)), Image.LANCZOS).save('raw/logo/see.jpg', quality=88); print(im.size)
