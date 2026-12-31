# Puts the freshly drawn middle (dev/pano.html?over=1&save=1) into raw/bg, soft at the edges, then grades it. python tools/over_bg.py lanka
import sys, subprocess, numpy as np; from PIL import Image
n = sys.argv[1]; b = Image.open(f'raw/bg/bg-{n}.webp').convert('RGB'); a = Image.open(f'dist/portraits/pano-{n}.webp').convert('RGB'); W, H = b.size; assert a.size == b.size
x = np.arange(W) / W; k = np.clip(np.minimum(x - .377, .623 - x) / .012, 0, 1)[None, :, None]
Image.fromarray((np.asarray(a) * k + np.asarray(b) * (1 - k) + .5).astype(np.uint8)).save(f'raw/bg/bg-{n}.webp', quality=95, method=6); subprocess.run([sys.executable, 'tools/grade_bg.py', n], check=True)
