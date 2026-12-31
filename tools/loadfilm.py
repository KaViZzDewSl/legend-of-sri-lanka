# The loading picture that breathes: the storm painting in two layers, filmed as a loop so it stays smooth while the game loads.
# python tools/loadfilm.py [still]   raw/art/load_src.webp -> dist/p/load.mp4 + dist/art/load.webp (its first frame)
import numpy as np, sys, subprocess, torch, torch.nn.functional as F
from PIL import Image, ImageDraw
from scipy import ndimage as N
torch.set_num_threads(4); src = np.asarray(Image.open('raw/art/load_src.webp').convert('RGB')).astype(np.float32)
OX, W, H = 190, 1600, 900; T, FPS = 8, 24; pi2 = 2 * np.pi
r = src[788:908, 470:752][:, ::-1]; k = np.clip(np.arange(120) / 10, 0, 1)[:, None, None]; src[788:908, 188:470] = src[788:908, 188:470] * (1 - k) + r * k  # the ledge goes on where words used to be
im = src[0:H, OX:OX + W].copy()
C = lambda L: [(440 + x / 2 - OX, 400 + y / 2) for x, y in L]
def poly(*P, lines=()):
    m = Image.new('L', (W * 2, H * 2)); d = ImageDraw.Draw(m); [d.polygon([(x * 2, y * 2) for x, y in p], fill=255) for p in P]; [d.line([(x * 2, y * 2) for x, y in p], fill=255, width=w, joint='curve') for p, w in lines]
    return N.gaussian_filter(np.asarray(m.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255, .7)
WAR = C([(418,60),(440,70),(444,84),(470,92),(484,110),(482,180),(470,190),(500,186),(535,213),(547,240),(541,268),(529,285),(537,310),(541,345),(556,348),(573,405),(577,440),(589,470),(586,492),(560,496),(540,475),(522,462),(530,500),(530,590),(526,620),(528,650),(516,740),(522,765),(560,780),(562,798),(520,807),(467,806),(463,760),(449,690),(447,640),(430,627),(418,634),(402,602),(388,622),(384,680),(371,745),(377,762),(340,786),(313,782),(317,740),(321,640),(329,610),(324,560),(317,545),(340,520),(344,470),(332,482),(256,592),(222,614),(227,590),(270,533),(332,452),(311,440),(314,420),(290,370),(290,345),(304,310),(306,280),(317,262),(311,240),(315,208),(350,194),(372,190),(362,182),(338,188),(376,160),(309,150),(340,140),(390,148),(395,120),(401,100),(397,80)])
BOY = C([(666,350),(690,321),(720,314),(750,324),(763,350),(757,385),(746,400),(776,425),(781,470),(791,510),(813,560),(827,590),(868,613),(870,594),(886,608),(905,604),(968,684),(938,680),(880,657),(843,652),(862,636),(820,607),(800,602),(784,592),(788,630),(778,690),(786,702),(770,712),(774,770),(810,795),(796,809),(751,809),(747,770),(737,705),(722,642),(716,642),(702,695),(690,702),(682,775),(669,799),(644,795),(659,760),(659,700),(654,660),(623,645),(628,622),(603,616),(650,590),(639,560),(641,500),(654,455),(669,425),(690,406),(678,396),(668,375)])
ROCK = [(-20, 540)] + [(x - OX, y) for x, y in [(190, 742), (215, 724), (270, 709), (350, 711), (382, 758), (420, 748)]] + C([(30,703),(110,678),(180,688),(215,707),(320,699),(540,684),(600,681),(645,699),(800,699),(840,711),(950,734),(972,760),(1002,850),(1008,884),(1062,900),(1098,960),(1100,1040)]) + [(800, 920), (-20, 920)]
fig = poly(WAR, BOY, lines=[(C([(436,392),(575,478),(645,530)]), 26), (C([(622,447),(629,480),(612,520),(590,548),(558,553)]), 20)]); rock = poly(ROCK); fg = np.maximum(fig, rock)
def fill(a, m, q=4, it=1500):
    lo = a[::q, ::q].copy(); k = m[::q, ::q]; lo[k] = lo[~k].mean(0)
    for _ in range(it): lo[1:-1, 1:-1] = np.where(k[1:-1, 1:-1, None], (lo[:-2, 1:-1] + lo[2:, 1:-1] + lo[1:-1, :-2] + lo[1:-1, 2:]) / 4, lo[1:-1, 1:-1]); lo[-1] = lo[-2]
    return np.stack([N.map_coordinates(lo[..., c], np.mgrid[0:H, 0:W] / q, order=1, mode='nearest') for c in range(3)], -1)
big = N.binary_dilation(fg > .02, iterations=5); f = N.gaussian_filter(big.astype(np.float32), 2)[..., None]; back = im * (1 - f) + fill(im, big) * f
# the bolts, lifted out so they can strike
soft = np.stack([N.median_filter(back[::2, ::2, c], 21) for c in range(3)], -1).repeat(2, 0).repeat(2, 1); soft = np.stack([N.gaussian_filter(soft[..., c], 4) for c in range(3)], -1)
def bolt(x0, y0, x1, y1): m = np.zeros((H, W), np.float32); m[y0:y1, x0 - OX:x1 - OX] = 1; m = N.gaussian_filter(m, 12)[..., None]; return np.maximum(back - soft, 0) * m
B1 = bolt(660, 165, 925, 430); B2 = bolt(1210, 85, 1420, 225); B3 = bolt(425, 285, 515, 375); back = back - .72 * (B1 + B2 + B3)
R = np.random.default_rng(4); y, x = np.mgrid[0:H, 0:W].astype(np.float32)
fog = sum((lambda n: n / n.std())(N.gaussian_filter(R.standard_normal((H, W + 400)).astype(np.float32), (s, s * 3))) * a for s, a in ((44, 1), (20, .55), (9, .28))); fog = np.clip(fog * .3 + .28, 0, 1); fogm = np.exp(-((y - 560) / 130) ** 2) * .30
g = lambda cx, cy, sx, sy: np.exp(-((x - (440 + cx / 2 - OX)) / (sx / 2)) ** 2 - ((y - (400 + cy / 2)) / (sy / 2)) ** 2)
ribbon, sash, hair, bcloth, bhair = g(338, 160, 42, 26), g(385, 540, 52, 66), g(405, 180, 34, 34), g(690, 600, 50, 52), g(695, 360, 42, 40)
war = N.gaussian_filter((x < 440 + 594 / 2 - OX).astype(np.float32), 5); footW, footB = 400 + 790 / 2, 400 + 800 / 2; hW = np.clip((footW - y) / 365, 0, 1); hB = np.clip((footB - y) / 240, 0, 1); hh = war * hW + (1 - war) * hB
tt = lambda a: torch.from_numpy(np.ascontiguousarray(a.astype(np.float32))); X, Y = tt(x), tt(y)
def samp(a, dx, dy): return F.grid_sample(a[None], torch.stack([(X + dx) / (W - 1) * 2 - 1, (Y + dy) / (H - 1) * 2 - 1], -1)[None], mode='bicubic', padding_mode='reflection', align_corners=True)[0]
P3 = lambda a: tt(a).permute(2, 0, 1); tb, t1, t2, t3 = map(P3, (back, B1, B2, B3)); rk = np.clip(rock - fig * 0, 0, 1); rfill = im.copy(); fb = N.binary_dilation(fig > .02, iterations=4); fs = N.gaussian_filter(fb.astype(np.float32), 1.5)[..., None]
feet = fs * (y[..., None] > 400 + 690 / 2); shade = fill(im * 1.0, fb & (y > 400 + 690 / 2)); rfill = im * (1 - feet) + shade * feet; tr = P3(np.dstack([rfill * rk[..., None], rk])); tf = P3(np.dstack([im * fig[..., None], fig])); M = {k: tt(v) for k, v in dict(ribbon=ribbon, sash=sash, hair=hair, bcloth=bcloth, bhair=bhair, hh=hh, war=war, fogm=fogm).items()}; tfog = tt(fog)
em = [(R.uniform(260, 800), R.uniform(700, 900), R.integers(1, 3), R.uniform(0, 1), R.uniform(150, 330), R.uniform(-40, 90), R.uniform(1.3, 2.7)) for _ in range(26)]; vig = tt(np.clip(1.06 - .30 * ((x / W - .5) ** 2 * 2.2 + (y / H - .45) ** 2 * 1.7) * 2, .55, 1.03))
def strike(t, t0): d = t - t0; return 0 if d < 0 else np.exp(-d * 5.5) * (1 if d < .09 or d > .17 else .25)
def frame(i):
    t = i / FPS; w = pi2 * t / T; s1, s2, s3 = strike(t, 2.2), strike(t, 5.4), strike(t, 6.6); hit = max(s1, .5 * s2); jx, jy = 5 * hit * np.sin(t * 61), 6 * hit * np.sin(t * 73 + 1); cam = np.sin(w)
    def view(par, z): k = 1 + z * (1 - np.cos(w)) / 2; return (X - 640) * (1 / k - 1) + par * cam + jx * (1 + par / 20), (Y - 520) * (1 / k - 1) + jy
    dx, dy = view(-7, .018); b = samp(torch.cat([tb + t1 * (.10 + 1.5 * s1) + t2 * (.15 + 1.4 * s2) + t3 * (.2 + 1.5 * s3)]), dx, dy); sky = torch.clamp((470 - Y) / 470, 0, 1); b = b * (1 + (.16 + .42 * sky) * hit) + torch.tensor([10., 12., 22.])[:, None, None] * hit * sky
    fg_ = 0
    for ph in (0, .5): u = (t / T + ph) % 1; wt = np.sin(np.pi * u) ** 2; o = int(u * 190); fg_ = fg_ + wt * tfog[:, o:o + W]
    a = (fg_ * M['fogm'])[None]; b = b * (1 - a) + torch.tensor([150., 172., 180.])[:, None, None] * (1 + .3 * hit) * a
    dx, dy = view(9, .045); q = samp(tr, dx, dy); out = b * (1 - q[3:]) + q[:3]
    br, bb = np.sin(2 * w), np.sin(3 * w + .8) - np.sin(.8); h = M['hh']; amp = M['war'] * br + (1 - M['war']) * bb
    fx = dx - 3.2 * h * h * (M['war'] * np.sin(w) + (1 - M['war']) * np.sin(2 * w)) + (X - 555 - (1 - M['war']) * 105 + M['war'] * 97) * -.012 * h * amp * 0; fy = dy + 3.4 * h * amp
    wave = lambda n, l, p: torch.sin(n * w * torch.ones(1) - (X + Y * .6) / l + p) - torch.sin(-(X + Y * .6) / l + p)
    fx = fx + M['ribbon'] * 3.2 * wave(6, 13, 0) + M['sash'] * 3.6 * wave(5, 22, 1) + M['hair'] * 2.0 * wave(5, 15, 2) + M['bcloth'] * 3.4 * wave(6, 18, .4) + M['bhair'] * 2.6 * wave(7, 12, 1.3); fy = fy + M['ribbon'] * 5 * wave(6, 13, 1.2) + M['sash'] * 2.6 * wave(5, 20, 2) + M['bcloth'] * 2.6 * wave(6, 16, 2) + M['bhair'] * 2 * wave(7, 12, 0)
    q = samp(tf, fx, fy); out = out * (1 - q[3:]) + q[:3] * (1 + .28 * hit)
    gx, gy = 440 + 915 / 2 - OX - 9 * cam, 400 + 640 / 2; fl = .5 + .22 * np.sin(5 * w) + .14 * np.sin(11 * w + 1); d2 = (X - gx) ** 2 + (Y - gy) ** 2; out = out + torch.tensor([255., 150., 52.])[:, None, None] * (torch.exp(-d2 / 1500) * .55 + torch.exp(-d2 / 16000) * .16) * fl
    for ex, ey, n, p, rise, dr, sz in em:
        u = (t / T * n + p) % 1; px, py = ex + dr * u + 9 * np.sin(u * 9 + p * 6) - 9 * cam, ey - rise * u; x0, y0 = int(px) - 12, int(py) - 12
        if 0 < x0 < W - 25 and 0 < y0 < H - 25: yy, xx = torch.meshgrid(torch.arange(24) + y0 - py, torch.arange(24) + x0 - px, indexing='ij'); e = torch.exp(-(xx ** 2 + yy ** 2) / (2 * sz * sz)) * np.sin(np.pi * u) ** .6; out[:, y0:y0 + 24, x0:x0 + 24] += torch.tensor([255., 158., 56.])[:, None, None] * e
    return (out * vig).clamp(0, 255).permute(1, 2, 0).byte().numpy()
if len(sys.argv) > 1:
    for i in map(int, sys.argv[2:]): Image.fromarray(frame(i)).save(f'{sys.argv[1]}/lf{i}.jpg', quality=90)
    sys.exit()
Image.fromarray(frame(0)).save('dist/art/load.webp', quality=82, method=6)
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '26', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-level', '4.0', '-movflags', '+faststart', '-an', 'dist/p/load.mp4'], stdin=subprocess.PIPE)
for i in range(T * FPS): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait(); print('ok')
