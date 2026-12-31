# The name being forged letter by letter on the first loading screen. Cuts raw/logo/v4/logo4.png into letters.
# Writes dist/logo-hot.webp, dist/spark.webp and src/name.html (put into the page by build.mjs). python tools/nameanim.py
# Only transform and opacity move, so the browser keeps it going while the game is busy loading.
import numpy as np
from PIL import Image, ImageFilter
L = Image.open('raw/logo/v4/logo4.png'); W, H = L.size; A = np.asarray(L).astype(np.float32); al = A[..., 3] / 255; lum = A[..., :3].max(2) / 255
face = np.clip((lum - .28) / .3, 0, 1) * (al > .9)   # the letter itself, without its dark side and shadow
m = Image.fromarray((face * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))
g = np.asarray(m.filter(ImageFilter.GaussianBlur(16))).astype(np.float32) / 255; m = np.asarray(m).astype(np.float32) / 255
o = np.zeros((H, W, 4), np.float32); a = np.clip(m + g * .85, 0, 1); o[..., :3] = np.array([255, 96, 16]) * (1 - m[..., None]) + np.array([255, 236, 170]) * m[..., None]; o[..., 3] = a * 255
Image.fromarray(o.clip(0, 255).astype('uint8'), 'RGBA').resize((1200, round(1200 * H / W)), Image.LANCZOS).save('dist/logo-hot.webp', quality=45, method=6)
# one burst of sparks
S = 512; r = np.random.default_rng(3); q = Image.new('RGBA', (S, S)); from PIL import ImageDraw; d = ImageDraw.Draw(q)
for i in range(46):
    t = r.uniform(0, 6.283); u = r.uniform(.18, .47) * S; n = r.uniform(.02, .07) * S; w = int(r.integers(2, 5)); p = lambda k: (S / 2 + np.cos(t) * k, S / 2 + np.sin(t) * k * .8)
    d.line([p(u - n), p(u)], fill=(255, int(r.integers(150, 235)), 90, 255), width=w)
b = q.filter(ImageFilter.GaussianBlur(5)); b.alpha_composite(q.filter(ImageFilter.GaussianBlur(.6))); b.resize((256, 256), Image.LANCZOS).save('dist/spark.webp', quality=80, method=6)
import json; J = json.load(open('raw/logo/v4/rects.json')); X0, Y0 = json.load(open('raw/logo/v4/crop.json')); fit = lambda k: [(max(0, a - X0), min(W, b - X0)) for a, b in J[k]]
x1, x2, x3 = fit('a'), fit('b'), fit('c'); edge = [0, 220 - Y0, 676 - Y0, H]
P = []
for n, X in enumerate((x1, x2, x3)):
    e = [0] + [(X[i][1] + X[i + 1][0]) // 2 for i in range(len(X) - 1)] + [W]
    P += [(e[i], edge[n], e[i + 1], edge[n + 1], n, i, (X[i][0] + X[i][1]) / 2) for i in range(len(X))]
h = []; pc = lambda v: f'{v:.3f}'.rstrip('0').rstrip('.')
for x0, y0, x1_, y1, n, i, cx in P:
    w, hh = x1_ - x0, y1 - y0; t = (.1 + i * .04, .4 + i * .14, 1.55 + i * .08)[n]
    st = f'left:{pc(x0 / W * 100)}%;top:{pc(y0 / H * 100)}%;width:{pc(w / W * 100)}%;height:{pc(hh / H * 100)}%;--w:{pc(W / w * 100)}%;--h:{pc(H / hh * 100)}%;--x:{pc(x0 / max(1, W - w) * 100)}%;--y:{pc(y0 / (H - hh) * 100)}%;--t:{pc(t)}s;--o:{pc((cx - x0) / w * 100)}%'
    h.append(f'<i class="k{n}" style="{st}"><b></b><u></u>{"<s></s>" if n == 1 else ""}</i>')
open('src/name.html', 'w', encoding='utf-8').write('<div class="forge" aria-hidden="true"><em></em>' + ''.join(h) + f'<img src="logo.webp" width="1200" height="{round(1200 * H / W)}" alt=""><q></q></div>')
