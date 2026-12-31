# Turns the strip shot by CARDS() in dev/dev.js into menu cards that sit next to the painted ones.
import sys, numpy as np
from PIL import Image, ImageFilter, ImageEnhance
ids = sys.argv[1:]; S = Image.open('dist/portraits/_cards.webp').convert('RGB')
y, x = np.mgrid[0:488, 0:420]; v = np.clip(1.18 - (((x - 210) / 250) ** 2 + ((y - 200) / 330) ** 2) * .62, .22, 1.1)[..., None]
for i, n in enumerate(ids):
    a = S.crop((i * 420, 0, i * 420 + 420, 488)); p = a.filter(ImageFilter.ModeFilter(3)).filter(ImageFilter.MedianFilter(3)); a = Image.blend(a, p, .6).filter(ImageFilter.UnsharpMask(2, 90, 2))
    q = np.asarray(ImageEnhance.Color(ImageEnhance.Contrast(a).enhance(1.12)).enhance(1.06)).astype(float) / 255; l = q.mean(2, keepdims=True); q = q * (1 - .12 * (1 - l)) + np.array([.05, .025, .0]) * l; q = np.clip(q * v, 0, 1)
    Image.fromarray((q * 255).astype('uint8')).save(f'dist/art/f-{n}.webp', quality=88)
