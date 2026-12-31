# raw/icon/icon.png (1024) -> the three icon files
from PIL import Image, ImageFilter
im = Image.open('raw/icon/icon.png').convert('RGB')
for n in (512, 192, 180): im.resize((n, n), Image.LANCZOS).save(f'dist/icon-{n}.png', optimize=True)
o = Image.new('RGB', (900, 530), (210, 214, 222)); o.paste(im.resize((512, 512), Image.LANCZOS), (8, 8))
for n, y in ((192, 20), (96, 240), (60, 360)): o.paste(im.resize((n, n), Image.LANCZOS), (540, y))
o.save('raw/icon/see.jpg', quality=92)
