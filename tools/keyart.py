# The picture behind the loading screen, put together from the game's own renders.
import sys, numpy as np; from PIL import Image, ImageFilter, ImageChops, ImageDraw, ImageEnhance
D='raw/key/'; W,H=2000,1000; rng=np.random.default_rng(4)
bg=Image.open(D+'key-lanka.webp').convert('RGB'); s=W/bg.width; bg=bg.resize((W,int(bg.height*s)),3).crop((0,60,W,60+H)).filter(ImageFilter.GaussianBlur(5))
a=np.asarray(bg).astype(float)/255; y,x=np.mgrid[0:H,0:W]; a=a**1.25*np.array([.95,.62,.45])
glow=np.exp(-(((x-1000)/520)**2+((y-300)/330)**2)); a+=glow[...,None]*np.array([1.0,.50,.16])*.75; a=np.clip(a,0,1)
im=Image.fromarray((a*255).astype('uint8'))
def smoke(seed,k,c,y0,y1):
    r=np.random.default_rng(seed); t=np.zeros((H,W))
    for n,w in((4,1),(9,.6),(20,.35),(44,.2)): t+=w*np.asarray(Image.fromarray(r.random((n,n*2)).astype('float32')).resize((W,H),3))
    t=np.clip((t/2.15-.42)*3,0,1)*np.clip((y-y0)/(y1-y0),0,1)*k; return Image.fromarray((np.dstack([np.full((H,W),v) for v in c]+[t*255])).astype('uint8'),'RGBA')
def put(n,cx,top,h,rim,dark=1.0,flip=0,blur=0,tint=(1,1,1)):
    global im
    c=Image.open(D+n+'.webp').convert('RGBA')
    if flip: c=c.transpose(0)
    bb=c.getchannel('A').point(lambda v:255*(v>40)).getbbox(); c=c.crop(bb); k=h/c.height; c=c.resize((int(c.width*k),h),1); al=c.getchannel('A')
    p=np.asarray(c.convert('RGB')).astype(float)/255; p=np.clip(((p-.5)*1.16+.5),0,1)*dark*np.array(tint); yy=np.linspace(0,1,h)[:,None,None]; p*=1-.55*np.clip((yy-.35)/.5,0,1)
    # warm light from behind catches the edges
    e=np.asarray(ImageChops.subtract(al,al.filter(ImageFilter.GaussianBlur(9)))).astype(float)/255; e=np.clip(e*2.2,0,1)[...,None]; e*=(1-np.clip((yy-.5)/.4,0,1)); p=1-(1-p)*(1-e*np.array(rim)*.9)
    c=Image.fromarray((np.clip(p,0,1)*255).astype('uint8')).convert('RGBA'); c.putalpha(al)
    if blur: c=c.filter(ImageFilter.GaussianBlur(blur))
    lay=Image.new('RGBA',(W,H)); sh=Image.new('RGBA',(W,H)); xy=(int(cx-c.width/2),top); lay.paste(c,xy); sa=Image.new('L',(W,H)); sa.paste(al,xy); sh=Image.new('RGBA',(W,H),(8,2,1,255)); sh.putalpha(sa.filter(ImageFilter.GaussianBlur(38)).point(lambda v:int(v*.8))); im=Image.alpha_composite(Image.alpha_composite(im.convert('RGBA'),sh),lay)
g=(1,.62,.24)
put('key-1',1000,20,1150,g,.80); im=Image.alpha_composite(im,smoke(3,.55,(120,46,16),200,800))
put('key-6',560,235,1000,g,.88); put('key-8',1440,205,1040,g,.88); im=Image.alpha_composite(im,smoke(8,.5,(70,24,10),350,900))
put('key-2',270,120,1420,(1,.55,.2)); put('key-5',1735,95,1420,(.55,.9,.5))
im=Image.alpha_composite(im,smoke(11,.75,(26,8,4),480,960)); im=im.convert('RGB'); d=Image.new('RGB',(W,H)); q=ImageDraw.Draw(d)
for _ in range(230):
    X,Y,r=rng.random()*W,rng.random()**.7*H,rng.random()**3*4+.8; q.ellipse((X-r,Y-r*1.5,X+r,Y+r*1.5),fill=(255,int(120+90*rng.random()),40))
im=ImageChops.screen(im,d.filter(ImageFilter.GaussianBlur(1))); im=ImageChops.screen(im,d.filter(ImageFilter.GaussianBlur(9)))
a=np.asarray(im).astype(float)/255; a*=(1-.93*np.clip((y-430)/440,0,1)**1.3)[...,None]; a*=(1-.35*(np.abs(x-W/2)/(W/2))**4)[...,None]; a+=rng.normal(0,.012,(H,W,1)); Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save('dist/key.webp',quality=80,method=6); print(__import__('os').path.getsize('dist/key.webp'))
