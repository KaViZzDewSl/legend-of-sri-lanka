# Skin, cloth and hair textures -> dist/t/*.webp (web sized). Skins get a pore/muscle normal map made from their own detail.
import os, glob, sys
sys.path.insert(0, 'tools')
import numpy as np
from PIL import Image, ImageFilter
from concurrent.futures import ProcessPoolExecutor
from specs import SPECS, CROWD
A = 'raw/mh_assets/x/'; H = 'raw/mh_hair/x/'; O = 'dist/t/'; os.makedirs(O, exist_ok=True)
def out(im, n, s, q=84): im.resize((s, s), Image.LANCZOS).save(O + n + '.webp', quality=q, method=6)
def normal(L, k):
    gx = np.roll(L, -1, 1) - np.roll(L, 1, 1); gy = np.roll(L, 1, 0) - np.roll(L, -1, 0); n = np.dstack([-gx * k, -gy * k, np.ones_like(L)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return Image.fromarray(((n * .5 + .5) * 255).astype('u1'))
def skin(a):
    n, f = a; im = Image.open(f).convert('RGB').resize((2048, 2048), Image.LANCZOS); im.save(O + f'skin-{n}.webp', quality=86, method=6)
    g = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(.8)), float) / 255; lo = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(9)), float) / 255
    mid = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(4)), float) / 255; big = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(40)), float) / 255
    out(normal((g - lo) * 5 + (mid - big) * 9, 1.6), f'skin-{n}-n', 1024, 88); return n
def cloth(n):
    d = A + 'clothes/' + n + '/'; df = (glob.glob(d + '*diffuse*.png') + ['raw/mh_assets/x/clothes/shoes01/shoes01_diffuse.png'])[0]; im = Image.open(df).convert('RGBA'); out(im, n, 1024)
    for k in ('normal', 'ao'):
        p = glob.glob(d + f'*{k}*.png')
        if p: out(Image.open(p[0]).convert('RGB'), f'{n}-{k[0]}', 1024, 86)
    return n
def hair(n):
    d = (glob.glob(A + 'hair/' + n) + glob.glob(H + 'hair/' + n))[0]; ps = [p for p in glob.glob(d + '/*.png') if not any(x in p.lower() for x in ('norm', 'spec', 'bump', '_nrm'))]; im = Image.open(ps[0]).convert('RGBA'); a = np.asarray(im)
    g = np.asarray(im.convert('L'), float); m = g[a[..., 3] > 128].mean(); g = np.clip(g / max(m, 1) * 105, 0, 255).astype('u1')  # grey, so any hair colour can be tinted in
    out(Image.merge('LA', (Image.fromarray(g), im.getchannel('A'))).convert('RGBA'), 'hair-' + n, 1024, 88); return n, ps[0][-30:]
def main():
    S = {'mA': A + 'skins/young_african_male/*.png', 'mC': A + 'skins/young_caucasian_male/*.png', 'mM': A + 'skins/middleage_caucasian_male/*.png', 'fA': A + 'skins/young_african_female/*.png', 'fI': 'raw/mh_skins/x/skins/cutoff3d_indian_female_enhanced/*.png'}
    al = list(SPECS.values()) + list(CROWD.values()); cl = sorted({c.split(':')[0] for s in al for c in s.get('clothes', [])}); hs = sorted({s['hair'] for s in al if s.get('hair')})
    with ProcessPoolExecutor(6) as ex:
        r = [ex.submit(skin, (k, glob.glob(v)[0])) for k, v in S.items()] + [ex.submit(cloth, c) for c in cl] + [ex.submit(hair, h) for h in hs]
        for x in r: print(x.result(), end=' ')
    out(Image.open(A + 'eyes/materials/brown_eye.png').convert('RGB'), 'eye', 512); out(Image.open(A + 'eyes/materials/ice_eye.png').convert('RGB'), 'eye-ice', 512); out(Image.open(A + 'teeth/teeth_base/teeth.png').convert('RGB'), 'teeth', 512)
    for b in {s.get('brow', 'eyebrow001') for s in al}: out(Image.open(glob.glob(A + f'eyebrows/{b}/*.png')[0]).convert('RGBA'), b, 512, 90)
    for b in {s.get('lash', 'eyelashes01') for s in al}: out(Image.open(glob.glob(A + f'eyelashes/{b}/*.png')[0]).convert('RGBA'), b, 512, 90)
if __name__ == '__main__': main()
