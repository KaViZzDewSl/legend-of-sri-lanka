# The loading picture, drawn in the app icon's own style (thick dark outline, gold, teal, red, sun rays) from the icon's own mask. bash tools/loadart.sh does it all
import re, sys, math, random
T = 'tall' in sys.argv  # tall: the same picture for a phone held upright
if 'out' in sys.argv:
    from PIL import Image; import os
    for n, z in (('load', (1920, 1080)),): Image.open(f'raw/load/{n}.jpg').convert('RGB').resize(z, Image.LANCZOS).save(f'dist/art/{n}.webp', quality=84, method=6); print(n, os.path.getsize(f'dist/art/{n}.webp'))
    sys.exit()
random.seed(5); src = open('raw/icon/icon.html', encoding='utf8').read(); defs = re.search(r'<defs>(.*?)</defs>', src, re.S)[1]; mask = re.search(r'filter="url\(#sh\)">(.*)</g></svg>', src, re.S)[1]
K = '#1a0503'; o = []; A = o.append
def P(d, f, w=7, extra=''): return f'<path d="{d}" fill="{f}" stroke="{K}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'
CX, CY = 830, 372
rays = ''.join(f'<path transform="rotate({i*15} {CX} {CY})" d="M{CX} {CY}L{CX-52} -900L{CX+52} -900Z"/>' for i in range(24))
def hill(pts, f, w=8):  # smooth ridge down to the bottom edge
    d = f'M-20 920L-20 {pts[0][1]}'; px, py = -20, pts[0][1]
    for x, y in pts: d += f'C{(px+x)/2:.0f} {py} {(px+x)/2:.0f} {y} {x} {y}'; px, py = x, y
    return P(d + 'L1620 920Z', f, w)
def curl(x, y, s, f, flip=1): # a cloud with the curled ends of old temple painting
    return f'<g transform="translate({x} {y}) scale({s*flip} {s})">' + P('M-150 40C-196 40-200-14-156-18C-160-62-96-78-74-44C-56-92 22-92 36-40C70-66 120-44 112-6C160-10 168 40 130 40Z', f, 7/s) + f'<path d="M-140 8a18 18 0 1 1 24 16M-66-18a24 24 0 1 1 34 20M44-12a20 20 0 1 1 26 18" fill="none" stroke="{K}" stroke-width="{5/s:.1f}" stroke-linecap="round" opacity=".75"/></g>'
def sword(a): return f'<g transform="rotate({a} {CX} {CY})"><g transform="translate({CX} {CY-300})">' + P('M-15 0C-20-120-12-250 26-330C32-240 22-110 15 0Z', 'url(#steel)') + f'<path d="M0-10C0-110 4-210 20-290" fill="none" stroke="#fff" stroke-width="4" opacity=".7"/>' + P('M-13 0h26v190h-26z', '#8a3a12') + '<path d="M-13 30h26M-13 56h26M-13 82h26M-13 108h26" stroke="#1a0503" stroke-width="5"/>' + P('M-48 -4C-30 -20 30 -20 48 -4C40 14 -40 14 -48 -4Z', 'url(#gold)') + '</g></g>'
def spear(a): return f'<g transform="rotate({a} {CX} {CY})"><g transform="translate({CX} {CY-300})">' + P('M-6 220L-6 -230L6 -230L6 220Z', '#8a3a12') + P('M0-352C30-308 30-268 12-228L-12-228C-30-268-30-308 0-352Z', 'url(#steel)') + P('M-15-228h30v18h-30z', 'url(#gold)', 6) + P('M-12-208C-40-190-34-150-46-128C-20-136-8-160 0-190C8-160 20-136 46-128C34-150 40-190 12-208Z', 'url(#grn)', 6) + '</g></g>'
def palm(x, y, s, f=1):
    g = f'<g transform="translate({x} {y}) scale({s*f} {s})">' + P('M-13 300C-4 190 6 100 40 6L58 12C34 104 26 196 21 300Z', '#a4560f') + ''.join(f'<path d="M{-6+i*5} {262-i*42}q14 8 26 0" fill="none" stroke="{K}" stroke-width="5"/>' for i in range(6))
    for a in (-170, -138, -100, -62, -30, 2, 30): g += f'<g transform="translate(48 8) rotate({a})">' + P('M0 0C42-34 104-30 150 14L128 8L118 24L104 6L90 22L76 4L62 18L50 2L38 12L26 2Z', 'url(#grn)', 6) + '</g>'
    return g + ''.join(f'<circle cx="{x}" cy="{y}" r="13" fill="url(#gold)" stroke="{K}" stroke-width="6"/>' for x, y in ((36, 24), (62, 26), (49, 38))) + '</g>'
def lotus(x, y, s):
    g = f'<g transform="translate({x} {y}) scale({s})">'
    for a, h in ((-74, 84), (74, 84), (-48, 98), (48, 98), (-24, 108), (24, 108), (0, 114)): g += f'<g transform="rotate({a})">' + P(f'M0 0C-32 -34 -28 -{h*.7:.0f} 0 -{h}C28 -{h*.7:.0f} 32 -34 0 0Z', 'url(#pet)', 6/s) + '</g>'
    return g + P('M-34 4C-20-22 20-22 34 4Z', 'url(#gold)', 6/s) + '</g>'
rock = 'M1060 640C1066 596 1082 560 1080 520C1078 470 1092 420 1100 392C1130 372 1180 380 1216 366C1270 352 1330 356 1378 372C1410 380 1418 400 1414 436C1424 480 1440 520 1436 560C1450 600 1462 620 1470 650Z'
A(f'<rect y="-700" width="1600" height="2300" fill="url(#lb)"/><g fill="#ffb43c" opacity=".17">{rays}</g><circle cx="{CX}" cy="{CY}" r="330" fill="url(#glow)"/>')
A(curl(210, 420, .95, 'url(#cl)')); A(curl(1480, 150, .9, 'url(#cl)', -1)); A(curl(1180, 80, .55, 'url(#cl)'))
if T: [A(spear(a)) for a in (-62, 62)]  # wide: the logo stands there
for a in (-40, 40): A(sword(a) if a > 0 else f'<g transform="translate({2*CX} 0) scale(-1 1)">{sword(40)}</g>')
A(hill([(150, 600), (380, 540), (620, 610), (900, 640), (1120, 600), (1400, 520), (1620, 570)], 'url(#h1)'))
A('<g transform="translate(330 300) scale(.55)">' if T else '<g>'); A(P(rock, 'url(#rk)', 9)); A(f'<path d="M1130 410C1126 470 1112 540 1120 610M1190 396C1180 470 1196 540 1180 626M1254 384C1262 460 1240 530 1256 620M1322 384C1318 450 1336 540 1320 620M1376 396C1370 470 1390 540 1386 620" fill="none" stroke="#6a1608" stroke-width="9" stroke-linecap="round" opacity=".55"/>'); A(P('M1090 402C1110 356 1150 372 1172 352C1200 336 1230 352 1256 338C1290 326 1320 346 1348 344C1386 344 1412 366 1420 398C1380 384 1340 396 1300 382C1240 372 1160 392 1090 402Z', 'url(#grn)', 8))
A('</g>')
# the great stupa
A('<g transform="translate(424 268) scale(.6)">' if T else '<g transform="translate(66 118) scale(.815)">')
A(P('M190 610h330v26h-330zM214 584h282v26h-282z', 'url(#wh)', 8)); A(P('M232 584C224 470 286 410 355 410C424 410 486 470 478 584Z', 'url(#wh)', 9)); A(f'<path d="M256 560C254 490 296 440 340 432" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round" opacity=".8"/>'); A(P('M318 372h74v40h-74z', 'url(#wh)', 8)); A(P('M334 372L355 236L376 372Z', 'url(#gold)', 8)); A(f'<circle cx="355" cy="232" r="13" fill="#e02a2a" stroke="{K}" stroke-width="6"/><path d="M340 340h30M345 312h20M349 286h12" stroke="{K}" stroke-width="5"/>')
A('</g>')
A(f'<g transform="translate({CX} {CY}) scale({1.02 if T else 1.16}) translate(-256 -262)" filter="url(#sh)">{mask}</g>')
A(hill([(120, 690), (330, 650), (560, 690), (830, 648), (1080, 694), (1330, 640), (1620, 700)], 'url(#h2)', 9))
A(curl(560, 672, .8, 'url(#cl)')); A(curl(1080, 676, .85, 'url(#cl)', -1))

if T: A(palm(524, 570, .72)); A(palm(1140, 556, .76, -1))
else: A(palm(70, 470, 1.0)); A(palm(1500, 440, 1.05, -1)); A(palm(212, 560, .66, -1))
A(hill([(200, 770), (500, 744), (820, 772), (1120, 744), (1400, 776), (1620, 750)], 'url(#h3)', 9))
A(P('M-20 806C200 782 400 822 620 802S1040 786 1240 808S1500 790 1620 804V1600H-20Z', 'url(#wt)', 9)); A('<g fill="none" stroke="#7fe0c0" stroke-width="6" stroke-linecap="round" opacity=".45"><path d="M40 850q40-16 80 0t80 0M330 838q30-12 60 0t60 0M700 862q40-16 80 0t80 0M1010 842q30-12 60 0t60 0"/></g>')
for x, y, s in (((640, 880, .6), (1010, 905, .72), (820, 1010, .95)) if T else ((250, 846, .62), (560, 872, .8), (900, 850, .6))): A(lotus(x, y, s))
G = lambda i, *s: f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">' + ''.join(f'<stop offset="{k}" stop-color="{c}"/>' for k, c in s) + '</linearGradient>'
defs += '<radialGradient id="lg"><stop offset=".35" stop-color="#1c0408" stop-opacity=".8"/><stop offset="1" stop-color="#1c0408" stop-opacity="0"/></radialGradient>' + G('cl', (0, '#ffe2a0'), (1, '#e07a2a')) + G('h1', (0, '#9a2416'), (1, '#4a0a10')) + G('h2', (0, '#12705c'), (1, '#06302e')) + G('h3', (0, '#0a4a40'), (1, '#052422')) + G('wt', (0, '#0e6a66'), (1, '#03201f')) + G('rk', (0, '#f59a3a'), (.6, '#c2481a'), (1, '#6a1610')) + G('wh', (0, '#fffaf0'), (1, '#e8b878')) + G('pet', (0, '#ffd8dc'), (1, '#e0405a')) + G('steel', (0, '#fdf6e6'), (1, '#9aa4a8')) + f'<radialGradient id="lb" gradientUnits="userSpaceOnUse" cx="{CX}" cy="{CY}" r="980"><stop offset="0" stop-color="#ffb03a"/><stop offset=".30" stop-color="#d8420f"/><stop offset=".62" stop-color="#6a0d12"/><stop offset="1" stop-color="#22050a"/></radialGradient><radialGradient id="glow"><stop offset="0" stop-color="#ffe08a"/><stop offset="1" stop-color="#ffb03a00"/></radialGradient><radialGradient id="vg" cx=".5" cy=".42" r=".75"><stop offset=".55" stop-color="#1a050500"/><stop offset="1" stop-color="#140306c0"/></radialGradient>'
A('<rect x="510" y="-300" width="640" height="1387" fill="url(#vg)"/>' if T else '<ellipse cx="280" cy="130" rx="480" ry="250" fill="url(#lg)"/><rect width="1600" height="900" fill="url(#vg)"/>')
open(f'raw/load/{"load-tall" if T else "load"}.html', 'w', encoding='utf8').write(f'<!DOCTYPE html><meta charset=utf-8><style>*{{margin:0}}svg{{display:block;width:100vw;height:100vh}}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="{"510 -300 640 1387" if T else "0 0 1600 900"}" preserveAspectRatio="xMidYMid slice"><defs>{defs}</defs>' + ''.join(o) + '</svg>')
