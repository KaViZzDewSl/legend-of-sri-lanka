# The living home picture: cleans the painting, lifts the eagle off it, and makes mist and cloud strips that repeat without a seam.
# python tools/home.py   raw/art/home_src.webp -> dist/art/scene.webp, eagle.webp, mist.webp, cloud.webp
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as N
a = np.asarray(Image.open('raw/art/home_src.webp').convert('RGB')).astype(np.float32); H, W = a.shape[:2]
G = lambda im, s: np.stack([N.gaussian_filter(im[..., c], s) for c in range(3)], -1)
def poly(p, soft):
    m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon(p, fill=255); m = np.asarray(m).astype(np.float32) / 255; return N.gaussian_filter(m, soft) if soft else m
def flow(im, m, q=4, it=2500):  # colours run in from the rim
    lo = im[::q, ::q].copy(); k = m[::q, ::q]; lo[k] = lo[~k].mean(0)
    for _ in range(it): lo[1:-1, 1:-1] = np.where(k[1:-1, 1:-1, None], (lo[:-2, 1:-1] + lo[2:, 1:-1] + lo[1:-1, :-2] + lo[1:-1, 2:]) / 4, lo[1:-1, 1:-1])
    return np.stack([N.map_coordinates(lo[..., c], np.mgrid[0:H, 0:W] / q, order=1, mode='nearest') for c in range(3)], -1)
# real clouds from the clean right side of the sky, their light taken out so they can sit anywhere
s = a[0:236, 1384:1900][:, ::-1].copy(); t = np.ones((76, 180)); t = np.minimum(np.minimum(np.arange(180), np.arange(180)[::-1])[None] / 22, (np.arange(76)[:, None] + 1) / 22).clip(0, 1)[..., None]; s[160:236, 125:305] = s[160:236, 125:305] * (1 - t) + s[60:136, 300:480] * t; s = np.asarray(Image.fromarray(s.astype(np.uint8)).resize((960, 480), Image.LANCZOS)).astype(np.float32); det = s / np.maximum(G(s, 60), 20)
# 1. the eagle
E = [(1022, 76), (1090, 80), (1190, 170), (1225, 184), (1262, 190), (1375, 146), (1382, 190), (1300, 246), (1236, 262), (1232, 308), (1180, 308), (1112, 300), (1130, 246), (1060, 200), (1022, 140)]
em = N.binary_dilation(poly(E, 0) > .5, iterations=5); bg = flow(a, em)
d = np.abs(a - bg).sum(-1) * (poly(E, 0) > .5); al = np.clip((d - 34) / 60, 0, 1); al = N.grey_closing(al, size=(9, 9)); al = N.binary_fill_holes(al > .5) * np.maximum(al, .0); lab, n = N.label(al > .3); big = np.argmax(N.sum(np.ones_like(al), lab, range(1, n + 1))) + 1; al *= N.binary_dilation(lab == big, iterations=2); al = N.gaussian_filter(al, .7)
y0, y1, x0, x1 = 66, 318, 1012, 1392; Image.fromarray(np.dstack([a, al * 255])[y0:y1, x0:x1].clip(0, 255).astype(np.uint8), 'RGBA').save('dist/art/eagle.webp', quality=86, method=6)
f = N.gaussian_filter(em.astype(np.float32), 4)[..., None]; dd = np.ones_like(a); dd[40:40 + 300, 1000:1000 + 420] = det[60:360, 300:720]; a = a * (1 - f) + bg * (.55 + .45 * dd) * f
# 2. the smeared sky on the left
m = np.zeros((H, W), bool); m[30:474, 60:872] = True; keep = poly([(846, 480), (858, 360), (880, 318), (960, 296), (1100, 300), (1100, 480)], 0) > .5; m &= ~keep
bg = flow(a, m, 6, 2500); dd = np.ones_like(a); dd[0:480, 0:960] = det; f = N.gaussian_filter(m.astype(np.float32), 9)[..., None]; v = np.clip((470 - np.mgrid[0:H, 0:W][0]) / 200, 0, 1)[..., None]
a = a * (1 - f) + bg * (1 + (dd - 1) * (.25 + .75 * v)) * f
# 3. stray letters in the paving
for bx, by, w, h, sx, sy in [(12, 868, 56, 212, 300, 868), (12, 960, 260, 120, 290, 960), (1862, 868, 58, 212, 1560, 868), (1640, 980, 280, 100, 1350, 980), (1476, 948, 44, 44, 1420, 1040 - 90), (1300, 990, 44, 44, 1240, 990)]:
    src = a[sy:sy + h, sx:sx + w].copy(); t = np.minimum(np.minimum(np.arange(w) + (99 if bx < 20 else 0), np.arange(w)[::-1] + (99 if bx + w >= W else 0))[None] / 9, np.minimum(np.arange(h), np.arange(h)[::-1] + (99 if by + h >= H else 0))[:, None] / 9).clip(0, 1)[..., None]; a[by:by + h, bx:bx + w] = a[by:by + h, bx:bx + w] * (1 - t) + src * t
# 4. room on the right for the buttons on long phones
x = a[:, ::-1][:, :480]; b = G(x, 16); k = np.clip(np.arange(480) / 200, 0, 1)[None, :, None]; a = np.concatenate([a, x * (1 - k) + b * k], 1); a = np.clip(a, 0, 255).astype(np.uint8); Image.fromarray(a).save('dist/art/scene.webp', quality=82, method=6)
# 5. strips that repeat
r = np.random.default_rng(5)
def strip(w, h, parts, stretch):
    n = 0
    for sg, k in parts: q = N.gaussian_filter(r.standard_normal((h, w)), (sg, sg * stretch), mode=('nearest', 'wrap')); n = n + q / q.std() * k
    return n / n.std()
y = np.linspace(0, 1, 256)[:, None]; n = strip(1024, 256, ((34, 1), (16, .6), (8, .35), (4, .18)), 2.6); k = np.clip(n * .34 + .34, 0, 1) * np.clip(np.sin(y * np.pi), 0, 1) ** 1.3
Image.fromarray(np.dstack([np.full((256, 1024, 3), (236, 218, 188), np.uint8), (k * 215).astype(np.uint8)]), 'RGBA').save('dist/art/mist.webp', quality=70, method=6)
print('ok')
