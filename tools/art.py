# The painted artwork, made ready for the game: baked words and buttons painted out, cards and portraits cut. python tools/art.py "<folder with the pictures>" -> dist/art
import sys, os, numpy as np
from PIL import Image, ImageFilter, ImageDraw
from scipy import ndimage as N
src = sys.argv[1]; out = 'dist/art'; os.makedirs(out, exist_ok=True)
G = lambda k: Image.open(next(os.path.join(src, f) for f in sorted(os.listdir(src)) if k in f)).convert('RGB')
def fill(im, boxes, seed=3, top=0):
    """paint the boxes over with what is around them: a smooth fill from the rim, then the grain of the picture"""
    a = np.asarray(im).astype(np.float32); H, W = a.shape[:2]; m = np.zeros((H, W), bool)
    for x0, y0, x1, y1 in boxes: m[y0:y1, x0:x1] = True
    acc = np.zeros_like(a); wt = np.zeros((H, W, 1), np.float32); k = (~m).astype(np.float32)
    f = a.copy()
    for s in (90, 45, 22, 11, 5):
        w = N.gaussian_filter(k, s)[..., None]; g = np.stack([N.gaussian_filter(a[..., c] * k, s) for c in range(3)], -1); ok = np.clip(w * 12, 0, 1); f = np.where(m[..., None], (g / np.maximum(w, 1e-4)) * ok + f * (1 - ok) if s != 90 else g / np.maximum(w, 1e-4), f)
    r = np.random.default_rng(seed); n = N.gaussian_filter(r.standard_normal((H, W)), 14) * 60 + N.gaussian_filter(r.standard_normal((H, W)), 3) * 9
    f += (n * m)[..., None]; e = np.clip(N.gaussian_filter(m.astype(np.float32), 4) * 2, 0, 1)[..., None]
    return Image.fromarray(np.clip(a * (1 - e) + f * e, 0, 255).astype(np.uint8))
def sky(im, box, seed=8):
    """clouds in place of the old name: a smooth fill, then soft drawn-out noise in the colours of the sky around it"""
    a = np.asarray(im).astype(np.float32); H, W = a.shape[:2]; x0, y0, x1, y1 = box; m = np.zeros((H, W), bool); m[y0:y1, x0:x1] = True
    soft = np.stack([N.gaussian_filter(a[..., c] * ~m, 7) / np.maximum(N.gaussian_filter((~m).astype(np.float32), 7), 1e-3) for c in range(3)], -1); q = 6; lo = soft[::q, ::q].copy(); lm = m[::q, ::q]; lo[lm] = lo[~lm].mean(0)  # colours run in from the rim, like a stretched skin
    for _ in range(1600): lo[1:-1, 1:-1] = np.where(lm[1:-1, 1:-1, None], (lo[:-2, 1:-1] + lo[2:, 1:-1] + lo[1:-1, :-2] + lo[1:-1, 2:]) / 4, lo[1:-1, 1:-1])
    b = np.stack([N.map_coordinates(lo[..., c], np.mgrid[0:H, 0:W] / q, order=1, mode='nearest') for c in range(3)], -1); far = np.clip(N.distance_transform_edt(m) / 70, 0, 1)[..., None]
    r = np.random.default_rng(seed); n = sum((lambda q: q / q.std())(N.gaussian_filter(r.standard_normal((H, W)).astype(np.float32), (s, s * 2.4))) * k for s, k in ((52, 1), (26, .62), (13, .4), (6, .22), (3, .1))); n = N.map_coordinates(n, np.mgrid[0:H, 0:W] + np.stack([N.gaussian_filter(r.standard_normal((H, W)), 24) * 900] * 2), order=1, mode='nearest')
    v = np.clip((np.mgrid[0:H, 0:W][0] - y0) / (y1 - y0), 0, 1)[..., None]; lit = np.clip(n, -2, 2)[..., None] * (1 - v * .7) * far; f = b + lit * np.array([25, 20, 15]) + np.clip(lit, 0, 2) * np.array([20, 9, -2]) * v
    e = np.clip(N.gaussian_filter(m.astype(np.float32), 5) * 2, 0, 1)[..., None]; return Image.fromarray(np.clip(a * (1 - e) + f * e, 0, 255).astype(np.uint8))
def stone(im, jobs, k):
    """(x0, y0, x1, y1, from x, from y): paving taken from a clean part of the floor, matched to the light around it"""
    a = np.asarray(im).astype(np.float32)
    for x0, y0, x1, y1, sx, sy in [[int(v * k) for v in j] for j in jobs]:
        h, w = y1 - y0, x1 - x0; src = a[sy:sy + h, sx:sx + w]; h, w = src.shape[:2]; base = np.asarray(fill(Image.fromarray(a.astype(np.uint8)), [(x0, y0, x0 + w, y0 + h)])).astype(np.float32)[y0:y0 + h, x0:x0 + w]; lo = lambda q: np.stack([N.gaussian_filter(q[..., c], 26) for c in range(3)], -1); g = lo(base) * np.clip(src / np.maximum(lo(src), 8), .3, 1.9)
        t = np.ones((h, w)); q = 9; r = np.minimum(np.arange(w) + 1, np.arange(w)[::-1] + 1) / q; c = np.minimum(np.arange(h) + 1, np.arange(h)[::-1] + 1) / q; t = np.clip(np.minimum(r[None], c[:, None]), 0, 1)[..., None]; a[y0:y0 + h, x0:x0 + w] = a[y0:y0 + h, x0:x0 + w] * (1 - t) + g * t
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def save(im, n, w=0, q=84):
    if w: im = im.resize((w, round(w * im.height / im.width)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.4, 60, 2))
    im.save(f'{out}/{n}.webp', quality=q, method=6)
home, load = G('I789mage'), G('221403'); print('size', home.size, load.size)
s = home.width / 1344; B = lambda L: [tuple(int(v * s) for v in b) for b in L]
K = home.width / 1920  # places below are measured on a 1920 wide copy
h = sky(home, tuple(int(v * K) for v in (74, 44, 858, 462)))
h = fill(h, [tuple(int(v * K) for v in b) for b in [(1348, 756, 1524, 822), (1664, 598, 1780, 640)]])
h = stone(h, [(246, 806, 360, 874, 596, 985), (390, 852, 560, 922, 596, 985), (566, 920, 744, 994, 400, 985), (874, 818, 1128, 888, 560, 985), (1180, 826, 1252, 862, 700, 1000), (778, 896, 1330, 1046, 200, 905), (1132, 846, 1500, 1000, 330, 900), (1320, 985, 1850, 1050, 330, 985), (1490, 846, 1850, 1000, 880, 900)], K)
save(h, 'home', 1920); Image.open(out + '/home.webp').convert('RGB').save('raw/art/home_full.jpg', quality=88)
if 'home' in sys.argv: sys.exit()  # only the home picture
save(fill(load, B([(44, 40, 402, 170), (12, 552, 326, 744), (366, 636, 978, 740)])), 'load', 1920)
S8 = G('I23mage'); S4 = G('Gen223'); s8 = S8.width / 1344
for i, n in enumerate(['colombo', 'sigiriya', 'lanka', 'knuckles', 'mirissa', 'galle', 'nagadeepa', 'ritigala']):
    x, y = 38 + 329 * (i % 4), 121 + 342 * (i // 4); save(S8.crop([int(v * s8) for v in (x, y, x + 283, y + 250)]), 'st-' + n, 640)
for i, n in enumerate(['sripada', 'dunhinda', 'polon', 'horton']):
    x, y = 46 + 660 * (i % 2), 106 + 334 * (i // 2); save(S4.crop([int(v * s8) for v in (x, y, x + 594, y + 250)]), 'st-' + n, 960)
P = {}; F9 = G('d833bb7e96b3b162'); s9 = F9.width / 864
for i, n in enumerate(['ravana', 'mahasona', 'kalu', 'mohini', 'gopalu', 'yanthra', 'gurulu', 'naga', 'kinduri']): x, y = 56 + 274 * (i % 3), 127 + 350 * (i // 3); P[n] = F9.crop([int(v * s9) for v in (x, y, x + 208, y + 241)])
F6 = G('d833b45b')
for i, n in enumerate(['vidula', 'gini', 'ulama', 'sinha', 'grahana', 'sura']): x, y = 50 + 276 * (i % 3), 157 + 507 * (i // 2 // 2 if False else i // 3); P[n] = F6.crop([int(v * s9) for v in (x, y, x + 212, y + 246)])
for n, b in dict(malli=(398, 338, 528, 488), thera=(628, 356, 748, 494), surya=(846, 364, 966, 502), sona=(286, 372, 406, 510)).items(): P[n] = home.crop([int(v * s) for v in b])
for n, im in P.items(): save(im.resize((420, round(420 * im.height / im.width)), Image.LANCZOS), 'f-' + n)
T = [out + '/f-' + n + '.webp' for n in P]; C = Image.new('RGB', (7 * 200, 3 * 235)); [C.paste(Image.open(p).resize((196, 228)), (i % 7 * 200, i // 7 * 235)) for i, p in enumerate(T)]; C.save('raw/art/faces.jpg')
C = Image.new('RGB', (1500, 1130)); C.paste(Image.open(out + '/home.webp').resize((748, 421)), (0, 0)); C.paste(Image.open(out + '/load.webp').resize((748, 421)), (752, 0))
for i, n in enumerate(['colombo', 'sigiriya', 'lanka', 'knuckles', 'mirissa', 'galle', 'nagadeepa', 'ritigala', 'sripada', 'dunhinda', 'polon', 'horton']): C.paste(Image.open(f'{out}/st-{n}.webp').resize((245, 215)), (i % 6 * 250, 430 + i // 6 * 225))
C.save('raw/art/see.jpg', quality=88); Image.open(out + '/home.webp').convert('RGB').save('raw/art/home_full.jpg', quality=88)
