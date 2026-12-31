# The name in chiselled gold: raw/logo/v4/l.png (l.html in Chrome; Cinzel Decorative, Cinzel, Abhaya Libre, all OFL) -> dist/logo.webp. python tools/logo4.py, then python tools/nameanim.py
import numpy as np
from PIL import Image
from scipy import ndimage as N
A = np.asarray(Image.open('raw/logo/v4/l.png').convert('L')).astype(np.float32) / 255; H, W = A.shape; F = A > .5; r = np.random.default_rng(5)
yy = np.where(F.any(1))[0]; B = [np.arange(100, 202), np.arange(238, 668), np.arange(700, yy[-1] + 1)]; BAND = B[1]; cut = 672
ns = lambda s, k: (lambda n: n / n.std())(N.gaussian_filter(np.random.default_rng(k).standard_normal((H, W)).astype(np.float32), s))
d = N.distance_transform_edt(F); Y = np.mgrid[0:H, 0:W][0]; big = (Y >= BAND[0]) & (Y < cut); bw = np.where(big, 60, 26)
h = np.minimum(d, bw) * .82; h = N.gaussian_filter(h, 1.1) + ns(2.2, 1) * .22 + ns(9, 2) * .38
gy, gx = np.gradient(h); nz = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); L = lambda v: (lambda v: np.clip((-gx * v[0] - gy * v[1] + v[2]) * nz, 0, 1))(np.array(v) / np.linalg.norm(v))
key, rim, spec = L([-.55, -.75, .55]), L([.7, .55, .25]), L([-.4, -.55, .75]) ** 26; C = lambda *c: np.array(c, np.float32)
v = np.zeros((H, W), np.float32)
for b in B: v = np.where((Y >= b[0] - 4) & (Y <= b[-1] + 4), np.clip((Y - b[0]) / max(1, b[-1] - b[0]), 0, 1), v)
v = v[..., None]
base = C(1, .84, .50) * (1 - v) + C(.74, .34, .10) * v; col = base * (.12 + 1.42 * key[..., None]) + C(1, .45, .15) * (rim ** 2)[..., None] * .42 + C(1, .97, .84) * spec[..., None] * 1.0
col *= (1 - .22 * np.clip(ns(26, 7), 0, 2) / 2)[..., None]
a = np.clip(N.gaussian_filter(F.astype(np.float32), .9) * 1.5 - .25, 0, 1); o = np.zeros((H, W, 4), np.float32)
def over(rgb, al):
    al = al[..., None]; b = o[..., 3:].copy(); n = al + b * (1 - al); o[..., :3] = np.where(n > 1e-5, (rgb * al + o[..., :3] * b * (1 - al)) / np.maximum(n, 1e-5), 0); o[..., 3:] = n
side = a.copy()
for k in range(1, 13): side = np.maximum(side, N.shift(a, (k, 0), order=1))
grow = np.clip(1 - (N.distance_transform_edt(side < .5) - 5) / 2, 0, 1); over(C(.03, .015, .01), N.gaussian_filter(grow, 22) * .85); over(C(.10, .045, .02), grow); over(C(.33, .15, .05), side); over(np.clip(col, 0, 1), a)
im = Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8), 'RGBA'); xs = np.where(F.any(0))[0]; import json; json.dump([int(max(0, xs[0] - 46)), int(max(0, yy[0] - 46))], open('raw/logo/v4/crop.json', 'w')); im = im.crop((max(0, xs[0] - 46), max(0, yy[0] - 46), min(W, xs[-1] + 46), min(H, yy[-1] + 60))); im.save('raw/logo/v4/logo4.png')
q = im.resize((1200, round(1200 * im.height / im.width)), Image.LANCZOS); q.save('dist/logo.webp', quality=90, method=6); b = Image.new('RGBA', q.size, (40, 44, 52, 255)); b.alpha_composite(q); b.convert('RGB').save('raw/logo/v4/see.jpg'); print(q.size)
