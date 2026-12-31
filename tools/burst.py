# The fire burst behind VS: tongues of flame thrown out from one point, drawn from noise. python tools/burst.py -> dist/art/burst.webp
import numpy as np
from PIL import Image
from scipy import ndimage as N
S = 900; r = np.random.default_rng(11); y, x = np.mgrid[0:S, 0:S].astype(np.float32); x = (x - S / 2) / (S / 2); y = (y - S / 2) / (S / 2); R = np.hypot(x, y); A = np.arctan2(y, x) / 6.28318 + .5
def noise(na, nr, seed):  # noise on a ring: no seam where the circle closes
    q = np.random.default_rng(seed).standard_normal((nr, na)); return q
def samp(q, a, rr, order=3):
    q = np.concatenate([q[:, -4:], q, q[:, :4]], 1); return N.map_coordinates(q, [rr * (q.shape[0] - 1), (a % 1) * (q.shape[1] - 8) + 4], order=order, mode='nearest')
bend = samp(noise(14, 6, 1), A, R) * .018 * R + samp(noise(40, 14, 2), A, R) * .007 * R
a2 = A + bend; n = samp(noise(26, 4, 3), a2, R * .8) * .9 + samp(noise(64, 7, 4), a2, R * .9) * .6 + samp(noise(150, 16, 5), a2, R) * .3
reach = .60 + .15 * samp(noise(17, 2, 6), a2, R * 0) + .10 * samp(noise(46, 2, 7), a2, R * 0)      # every tongue ends at its own length
heat = np.clip((reach - R) / .42, -1, 1.2) + n * .20 * np.clip(R * 2.2, 0, 1); heat = np.clip(heat, 0, 1) * np.clip((.985 - R) / .10, 0, 1)
t = heat[..., None]; stops = [0, .12, .34, .60, .84, 1]; col = np.array([[70, 8, 2], [150, 26, 4], [232, 84, 12], [255, 160, 36], [255, 224, 128], [255, 250, 226]], np.float32)
rgb = np.stack([np.interp(heat, stops, col[:, c]) for c in range(3)], -1); al = np.clip(heat * 3.4, 0, 1) ** 1.2
for _ in range(150):  # sparks thrown out ahead of the fire
    an, d, l = r.uniform(0, 6.283), r.uniform(.42, .93), r.uniform(4, 17); cx, cy = S / 2 * (1 + np.cos(an) * d), S / 2 * (1 + np.sin(an) * d)
    for k in np.linspace(0, 1, int(l * 2)):
        px, py = int(cx + np.cos(an) * l * k), int(cy + np.sin(an) * l * k)
        if 1 < px < S - 2 and 1 < py < S - 2: w = k * (1.05 - d) * 1.6; al[py:py + 2, px:px + 2] = np.maximum(al[py:py + 2, px:px + 2], min(1, w)); rgb[py:py + 2, px:px + 2] = (255, 196, 96)
Image.fromarray(np.dstack([rgb, al * 255]).clip(0, 255).astype(np.uint8), 'RGBA').save('dist/art/burst.webp', quality=80, method=6)
