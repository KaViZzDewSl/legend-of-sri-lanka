# home-screen icon: the king's heads with the painted name across them. python tools/icon.py
from PIL import Image, ImageFilter
import numpy as np
S = 1024; h = Image.open('raw/logo/heads-512.png').convert('RGB').resize((S, S), Image.LANCZOS); a = np.asarray(h).astype(float) / 255
a = np.roll(a, -70, 0); a[-70:] = a[-71]; y = np.linspace(0, 1, S)[:, None, None]; k = np.clip((y - .52) / .26, 0, 1); k = k * k * (3 - 2 * k); a = a * (1 - k) + np.array([.07, .012, .01]) * k
im = Image.fromarray((a * 255).astype('uint8')).convert('RGBA'); L = Image.open('raw/logo/logo3.png'); w = 930; L = L.resize((w, round(w * L.height / L.width)), Image.LANCZOS)
g = Image.new('RGBA', im.size); g.paste((8, 1, 1, 255), ((S - w) // 2, 560), L.getchannel('A')); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(L, ((S - w) // 2, 560))
im = im.convert('RGB')
for n in (512, 192, 180): im.resize((n, n), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2)).save(f'dist/icon-{n}.png', optimize=True)
o = Image.new('RGB', (900, 530), (210, 214, 222)); o.paste(Image.open('dist/icon-512.png'), (8, 8)); x = 540
for n in (192, 96, 60): o.paste(Image.open('dist/icon-192.png').resize((n, n), Image.LANCZOS), (x, 20 if n == 192 else 240 if n == 96 else 360)); 
o.save('raw/logo/icons.jpg')
