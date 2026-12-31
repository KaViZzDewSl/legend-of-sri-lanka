# cuts the painted sheets from Google Flow (raw/cards/flow) into fighter cards, places and the home picture
import glob, sys
from PIL import Image
G = {'038be719': ['andare', 'angam', 'basic', 'dinel'], '5fcf30c4': ['kukka', 'labhiya', 'neon', 'party'], 'c42600aa': ['gindari', 'hima', 'kavi', 'khanja']}
def fit(a, w, h, y=0.0):
    k = max(w / a.width, h / a.height); a = a.resize((round(a.width * k), round(a.height * k)), Image.LANCZOS); x = (a.width - w) // 2; t = round((a.height - h) * y); return a.crop((x, t, x + w, t + h))
def cells(a):
    w, h = a.size; m = 10; return [a.crop(b) for b in ((4, 4, w // 2 - m, h // 2 - m), (w // 2 + m, 4, w - 4, h // 2 - m), (4, h // 2 + m, w // 2 - m, h - 4), (w // 2 + m, h // 2 + m, w - 4, h - 4))]
for f in glob.glob('raw/cards/flow/Four*.jpg'):
    k = f.split('_')[-2]; I = G.get(k, ['sedas', 'shape', 'thadi', 'tharu'])
    for i, c in zip(I, cells(Image.open(f).convert('RGB'))): fit(c, 630, 732).save(f'dist/art/f-{i}.webp', quality=86)
fit(Image.open(glob.glob('raw/cards/flow/Ancient*')[0]).convert('RGB'), 630, 732).save('dist/art/f-vega.webp', quality=86)
a = Image.open(glob.glob('raw/cards/flow/Bridge*')[0]).convert('RGB'); w, h = a.size
for i, b in (('ella', (4, 4, w - 4, h // 2 - 20)), ('port', (4, h // 2 + 20, w - 4, h - 4))): fit(a.crop(b), 960, 600, .5).save(f'dist/art/st-{i}.webp', quality=86)
fit(Image.open('raw/cards/flow/home.jpg').convert('RGB'), 2560, 1440).save('dist/art/scene.webp', quality=84)
