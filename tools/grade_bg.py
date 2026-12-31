# Tones the painted distance: natural greens, a little haze toward the horizon, fine grain. Reads raw/bg, writes dist/t.
import numpy as np, glob, os
from PIL import Image, ImageFilter
for f in glob.glob('raw/bg/bg-*.webp') if len(__import__('sys').argv) < 2 else [f'raw/bg/bg-{n}.webp' for n in __import__('sys').argv[1:]]:
    n = os.path.basename(f)[3:-5]; im = Image.open(f).convert('RGB')
    if n == 'ritigala': im = im.filter(ImageFilter.GaussianBlur(26))
    a = np.asarray(im).astype(np.float32) / 255; r, g, b = a[..., 0], a[..., 1], a[..., 2]; l = a @ [.3, .59, .11]
    gr = np.clip((g - np.maximum(r * .97, b)) * 6, 0, 1)[..., None]                 # how leafy a pixel is
    leaf = (l[..., None] + (a - l[..., None]) * .55) * np.array([.98, .90, .92]) * .86
    a = a * (1 - gr) + leaf * gr
    if n == 'colombo': a = a * (1 - gr * .82) + gr * .82 * l[..., None] * np.array([.16, .22, .34]) * 1.1  # trees at night
    if n == 'lanka': w = np.clip((np.arange(a.shape[0]) / a.shape[0] - .55) / .16, 0, 1)[:, None, None]; l2 = a @ [.3, .59, .11]; hz = (l2[..., None] + (a - l2[..., None]) * .62) * np.array([.74, .72, .84]); a = a * (1 - w) + hz * w  # the hot haze over the city, calmer and darker
    if n == 'port': l2 = a @ [.3, .59, .11]; y0 = np.arange(a.shape[0])[:, None] / a.shape[0]; lit = np.clip((l2 - .62) * 5, 0, 1) * (y0 > .50) * (y0 < .84); up = np.asarray(im.filter(ImageFilter.GaussianBlur(9))).astype(np.float32) @ [.3, .59, .11] / 255; lit = (lit * np.clip((l2 - up - .06) * 9, 0, 1))[..., None]; a = a * (1 - lit * .55) + np.array([.80, .55, .34]) * lit * .55  # lit windows, warm and small, not white squares
    bl = np.clip((b - r) * 2.2, 0, 1)[..., None]; a = a * (1 - bl) + (l[..., None] + (a - l[..., None]) * .82) * bl  # calmer blue
    h, w = a.shape[:2]; rng = np.random.default_rng(3); a += rng.normal(0, .010, (h, w, 1))
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(f'dist/t/bg-{n}.webp', quality=84, method=6); print(n, os.path.getsize(f'dist/t/bg-{n}.webp') // 1024)
