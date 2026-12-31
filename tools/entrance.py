# One piece of music for every fighter: 6 bars that walk him in, then the fight. Every sound is made here from numbers.
# python tools/entrance.py [ids]      -> dist/m/e-<id>.mp3 and src/tracks.json (where the parts begin)
import sys, os, json, zlib, subprocess, shutil, numpy as np
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
from concurrent.futures import ProcessPoolExecutor
SR = 44100; PI2 = 2 * np.pi; hz = lambda n: 440 * 2 ** ((n - 69) / 12)
def T(s): return np.arange(int(SR * s)) / SR
def filt(x, kind, f, o=2): return sosfilt(butter(o, np.array(f) / (SR / 2), kind, output='sos'), x)
def env(n, a, r): e = np.ones(n); A, R = min(n, int(a * SR)), min(n, int(r * SR)); e[:A] = np.linspace(0, 1, A); e[n - R:] *= np.linspace(1, 0, R) ** 1.5; return e
def saw(f, t, ph=0.): # band-limited enough: PolyBLEP
    dt = f / SR; p = (ph + (np.cumsum(np.broadcast_to(dt, t.shape)))) % 1; dt = np.broadcast_to(dt, t.shape); y = 2 * p - 1; a = p < dt; q = p[a] / dt[a]; y[a] -= q + q - q * q - 1; b = p > 1 - dt; q = (p[b] - 1) / dt[b]; y[b] -= q * q + q + q + 1; return y
def sup(f, t, R, n=5, d=.007): return sum(saw(f * (1 + d * (k - (n - 1) / 2) / n * 2), t, R.random()) for k in range(n)) / n ** .6
# ---- instruments: f(note, seconds, random) -> mono
def strings(n, d, R): t = T(d + .35); return filt(sup(hz(n) * (1 + .003 * np.sin(PI2 * 5.2 * t)), t, R, 6, .010), 'low', 3400) * env(len(t), .09, .33) * .5
def stac(n, d, R): t = T(.26); return filt(sup(hz(n), t, R, 4, .008), 'low', 4200) * np.exp(-t * 13) * env(len(t), .006, .03) * .8
def brass(n, d, R): t = T(d + .16); x = sup(hz(n) * (1 - .03 * np.exp(-t * 28)), t, R, 4, .005); b = np.minimum(1, t / .05) * (.45 + .55 * np.exp(-t * 3.2)); return (filt(x, 'low', 900) * (1 - b) + filt(x, 'low', 4200) * b) * env(len(t), .025, .14) * .62
def organ(n, d, R): t = T(d + .2); return sum(np.sin(PI2 * hz(n) * k * t + R.random() * 6) * a for k, a in ((.5, .5), (1, 1), (2, .7), (3, .3), (4, .35), (6, .16), (8, .14))) * env(len(t), .02, .18) * .28
def lead(n, d, R): t = T(d + .1); f = hz(n) * (1 + .006 * np.sin(PI2 * 5.6 * t) * np.minimum(1, t * 4)); return filt(sup(f, t, R, 3, .006) + .5 * np.sign(np.sin(PI2 * np.cumsum(f / 2) / SR)), 'low', 5200) * env(len(t), .008, .09) * .42
def flute(n, d, R): t = T(d + .1); f = hz(n) * (1 + .008 * np.sin(PI2 * 5.1 * t) * np.clip(t * 3 - .3, 0, 1) - .05 * np.exp(-t * 34)); p = PI2 * np.cumsum(f) / SR; b = filt(R.standard_normal(len(t)), 'bandpass', [min(9000, hz(n) * 1.6), min(14000, hz(n) * 3.4)]); return (np.sin(p) + .22 * np.sin(2 * p) + .07 * np.sin(3 * p) + b * .16 * (1 + 2 * np.exp(-t * 20))) * env(len(t), .035, .09) * .55
def reed(n, d, R): # horanewa
    t = T(d + .08); f = hz(n) * (1 + .011 * np.sin(PI2 * 6.1 * t) * np.clip(t * 5 - .3, 0, 1) - .06 * np.exp(-t * 26)); x = saw(f, t) + .6 * saw(f * 1.004, t, .3); return (sum(filt(x, 'bandpass', b, 1) * g for b, g in (([800, 1350], .9), ([1650, 2250], .8), ([2700, 3600], .5))) + x * .08) * env(len(t), .018, .06) * .62
def pluck(n, d, R, damp=.4965, br=.55, L=None): L = L or max(d, .9) + .6; m = int(SR * L); N = SR / hz(n) - .5; k = int(N); fr = N - k; x = np.zeros(m); b = R.uniform(-1, 1, k + 1); x[:k + 1] = lfilter([br], [1, br - 1], b); a = np.zeros(k + 3); a[0] = 1; a[k] = -damp * (1 - fr); a[k + 1] = -damp; a[k + 2] = -damp * fr; return lfilter([1], a, x) * env(m, .001, .25)
def veena(n, d, R): x = pluck(n, d, R, .4978, .9); t = np.arange(len(x)) / SR; return (np.tanh(x * 2.4) * .5 + filt(x, 'bandpass', [900, 4200]) * .7) * .75
def harp(n, d, R): return pluck(n, d, R, .4972, .35) * 1.1
def pizz(n, d, R): return pluck(n, d, R, .488, .4, .5) * 1.5
def chug(n, d, R): x = pluck(n, d, R, .4925 if d < .2 else .4985, .8, d + .12) + pluck(n + 7, d, R, .4925 if d < .2 else .4985, .8, d + .12) + .7 * pluck(n + 12, d, R, .4925 if d < .2 else .4985, .8, d + .12); x = np.tanh(filt(x, 'high', 90) * 14); return filt(filt(x, 'low', 4600, 4), 'high', 80) * env(len(x), .002, .05) * .5
def bell(n, d, R): t = T(2.2); f = hz(n); return sum(np.sin(PI2 * f * k * t + 1.4 * np.sin(PI2 * f * 3.51 * t) * np.exp(-t * 7) * (k == 1)) * a * np.exp(-t * q) for k, a, q in ((1, 1, 2.4), (2.76, .4, 5), (5.4, .22, 8), (8.9, .08, 12))) * env(len(t), .002, .3) * .42
def box(n, d, R): t = T(1.5); f = hz(n); return (np.sin(PI2 * f * t) * np.exp(-t * 3.4) + .35 * np.sin(PI2 * f * 4.02 * t) * np.exp(-t * 9) + .10 * np.sin(PI2 * f * 9.7 * t) * np.exp(-t * 22)) * env(len(t), .001, .3) * .5
def glass(n, d, R): t = T(d + 1.4); f = hz(n); return (np.sin(PI2 * f * t) + .5 * np.sin(PI2 * f * 1.003 * t) + .3 * np.sin(PI2 * f * 2.99 * t) * np.exp(-t * 2)) * env(len(t), .05, 1.2) * .3
FORM = dict(a=(730, 1150, 2500), o=(450, 820, 2450), u=(320, 700, 2300), i=(300, 2200, 2900))
def choir(n, d, R, v='a'): t = T(d + .4); x = sum(saw(hz(n) * (1 + .006 * (k - 2) + .004 * np.sin(PI2 * (4.6 + .25 * k) * t + k)), t, R.random()) for k in range(5)); return sum(filt(x, 'bandpass', [f * .90, f * 1.10], 1) * g for f, g in zip(FORM[v], (1, .75, .4))) * env(len(t), .11, .38) * .40
def choiro(n, d, R): return choir(n, d, R, 'o')
def choiru(n, d, R): return choir(n, d, R, 'u')
def shout(n, d, R): t = T(.34); return choir(n, .2, R, 'a')[:len(t)] * np.exp(-t[:len(choir(n, .2, R, 'a')[:len(t)])] * 5) * 2.6
def sub(n, d, R): t = T(d + .05); p = PI2 * hz(n) * t; return np.tanh(np.sin(p) * 1.7 + .25 * np.sin(2 * p)) * env(len(t), .006, .05) * .62
def b808(n, d, R): t = T(d + .3); p = PI2 * np.cumsum(hz(n) * (1 + 1.2 * np.exp(-t * 32))) / SR; return np.tanh(np.sin(p) * 2.4) * np.exp(-t * 2.1) * env(len(t), .002, .2) * .75
def growl(n, d, R): t = T(d + .05); x = sup(hz(n), t, R, 3, .012); w = .5 + .5 * np.sin(PI2 * (2 / max(d, .12)) * t - 1.5); return np.tanh((filt(x, 'low', 380) * (1 - w) + filt(x, 'low', 1900) * w) * 2.2) * env(len(t), .005, .04) * .5
INS = dict(strings=strings, stac=stac, brass=brass, organ=organ, lead=lead, flute=flute, reed=reed, veena=veena, harp=harp, pizz=pizz, chug=chug, bell=bell, box=box, glass=glass, choir=choir, choiro=choiro, choiru=choiru, shout=shout, sub=sub, b808=b808, growl=growl)
# ---- drums
def skin(f, L, dec, bend, click, R, modes=((1, 1), (1.5, .5), (1.98, .35), (2.44, .2)), drive=1.6): t = T(L); p = PI2 * np.cumsum(f * (1 + bend * np.exp(-t * 38))) / SR; x = sum(np.sin(p * k) * a * np.exp(-t / (dec / (1 + i * .55))) for i, (k, a) in enumerate(modes)); return np.tanh((x + filt(R.standard_normal(len(t)), 'low', 5000) * click * np.exp(-t * 170)) * drive) * env(len(t), .0005, .05)
GM = ((1, 1), (2.01, .55), (3.02, .3), (4.05, .12))
def kit(R):
    N = lambda L: R.standard_normal(len(T(L))); m = {}; t = T(.45); m['k'] = np.tanh(np.sin(PI2 * np.cumsum(46 + 190 * np.exp(-t * 42) + 900 * np.exp(-t * 420)) / SR) * np.exp(-t * 7) * 2.4) * .95
    t = T(.34); m['s'] = np.tanh((filt(N(.34), 'high', 1500) * np.exp(-t * 17) * .8 + np.sin(PI2 * 196 * t) * np.exp(-t * 24)) * 1.5) * .75; m['p'] = filt(N(.30), 'bandpass', [900, 3600]) * sum(np.exp(-np.maximum(0, t[:len(N(.30))] - q) * (120 if i < 3 else 18)) * (t[:len(N(.30))] >= q) for i, q in enumerate((0, .011, .022, .031))) * .7
    t = T(.06); m['h'] = filt(N(.06), 'high', 7500) * np.exp(-t * 75) * .34; t = T(.25); m['H'] = filt(N(.25), 'high', 6500) * np.exp(-t * 15) * .30; t = T(2.6); m['C'] = filt(N(2.6), 'high', 4200) * np.exp(-t * 1.9) * .34
    m['D'] = skin(74, .9, .28, .5, .5, R, drive=1.9) * .95; m['J'] = skin(148, .6, .2, .25, .4, R) * .7; m['T'] = skin(262, .22, .05, .25, 1.1, R) * .6; m['n'] = skin(330, .14, .03, .25, .8, R) * .38
    m['d'] = skin(118, .6, .2, .35, .4, R) * .85; m['j'] = skin(392, .5, .17, .06, .5, R, GM) * .55; m['t'] = skin(236, .25, .06, .25, 1, R) * .6; m['i'] = skin(520, .14, .032, .1, .6, R, GM) * .34; m['a'] = skin(296, .2, .055, .25, 1.2, R) * .42; m['b'] = skin(402, .18, .045, .25, 1.3, R) * .38
    m['O'] = skin(52, 1.6, .5, .35, .9, R, drive=2.2); t = T(1.1); m['X'] = sum(np.sin(PI2 * f * t) * np.exp(-t * q) for f, q in ((1870, 5), (2730, 7), (4110, 9), (5520, 13))) * .22 + filt(N(1.1), 'high', 3000) * np.exp(-t * 90) * .5
    t = T(.5); q = lambda s: np.where(t >= s, np.sin(PI2 * 46 * (t - s)) * np.exp(-np.maximum(0, t - s) * 15), 0); m['B'] = q(0) * 1.3 + q(.19) * .85; m['z'] = sum(np.sin(PI2 * f * T(1.4) + i) * np.exp(-T(1.4) * (2 + i * .5)) for i, f in enumerate((2310, 3170, 4120, 5230, 6410))) * .10; return m
def riser(s, R): t = T(s); u = t / s; x = R.standard_normal(len(t)); return (filt(x, 'bandpass', [300, 1500]) * (1 - u) + filt(x, 'high', 3000) * u) * u ** 2.2 * .5
def conch(n, s, R): t = T(s); f = hz(n) * (1 - .16 * np.exp(-t * 5)); p = PI2 * np.cumsum(f) / SR; return (np.sin(p) + .42 * np.sin(2 * p) + .18 * np.sin(3 * p) + .07 * np.sin(4 * p)) * env(len(t), .35, .5) * .45
def thunder(R, s=3.): t = T(s); x = filt(R.standard_normal(len(t)), 'low', 240) * 3; return np.tanh(x * (np.exp(-t * 1.6) + .6 * np.exp(-np.abs(t - .55) * 7)) * 2.) * env(len(t), .004, .6) * .8
def roar(R, f=70): t = T(1.7); q = f * (1 + .5 * np.sin(np.minimum(1, t / 1.5) * np.pi)) * (1 + .05 * filt(R.standard_normal(len(t)), 'low', 40) * 8); x = saw(np.maximum(20, q), t) + saw(np.maximum(20, q * 1.51), t, .4) + R.standard_normal(len(t)) * .5; return np.tanh(sum(filt(x, 'bandpass', b, 1) for b in ([380, 640], [950, 1500], [2000, 2900])) * 1.6) * env(len(t), .12, .7) * .55
def hiss(R): t = T(1.6); return filt(R.standard_normal(len(t)), 'bandpass', [3800, 9500]) * env(len(t), .3, .8) * (.8 + .2 * np.sin(PI2 * 22 * t)) * .22
def wind(R, s=7.): t = T(s); x = R.standard_normal(len(t)); return (filt(x, 'bandpass', [260, 620]) * (.5 + .5 * np.sin(t * 1.3)) + filt(x, 'bandpass', [700, 1500]) * (.5 + .5 * np.sin(t * .9 + 2)) * .5) * env(len(t), 1.2, 2) * .5
def screech(R): t = T(1.2); p = PI2 * np.cumsum(1500 + 900 * np.sin(np.minimum(1, t / .8) * 3.1) + 120 * np.sin(PI2 * 31 * t)) / SR; return np.tanh(np.sin(p) + .5 * np.sin(p * 1.52)) * env(len(t), .04, .6) * .16
def crow(R): t = T(1.); f = 62 * (1 + .1 * np.sin(PI2 * 3 * t)); return filt(saw(f, t), 'bandpass', [500, 900]) * env(len(t), .1, .4)
FX = dict(conch=None, thunder=thunder, roar=roar, hiss=hiss, wind=wind, screech=screech)
# ---- the fighters. hook: scale step:length in sixteenths, two bars. dr: intro grid / fight grid, one string per drum, 16 steps (12 when tri)
A7, H7, M7, P5 = [0, 2, 3, 5, 7, 8, 10], [0, 1, 4, 5, 7, 8, 11], [0, 2, 4, 5, 7, 9, 11], [0, 2, 4, 7, 9]
F = {
 'ravana': dict(r=38, s=H7, bpm=92, hook='0:3 4:1 4:4 5:2 4:2 7:4 | 5:3 4:1 2:4 1:4 0:4', i=['brass', 'choir'], f=['brass', 'reed'], pad='choir', bass='growl', ost='veena', op=['conch', 'roar'], a=dict(O='x.......x.....x.', T='....n...........'), b=dict(k='x...x...x...x...', D='x..x..x...x..x..', j='..x..x.x..x..x.x', s='....x.......x...', h='x.x.x.x.x.x.x.x.'), bl=[0, 0, 1, 0]),
 'mahasona': dict(r=33, s=[0, 1, 3, 6, 7, 8, 10], bpm=76, hook='0:6 1:2 0:4 3:4 | 4:4 3:4 1:8', i=['chug'], f=['chug', 'reed'], pad='choiro', bass='growl', ost=None, op=['roar', 'thunder'], a=dict(O='x...........x...', D='x..n..T.x..n.T..'), b=dict(k='x.x...x.x.x...x.', s='........x.......', D='x..x..T.D..x..T.', H='x...x...x...x...', X='............x...'), bl=[0, 0, 1, 3]),
 'surya': dict(r=43, s=P5, bpm=112, hook='0:2 2:2 3:4 4:2 3:2 2:4 | 3:2 4:2 5:6 4:2 3:4', i=['flute', 'strings'], f=['strings', 'flute'], pad='strings', bass='sub', ost='stac', op=['conch'], a=dict(d='x.....x...x.....', a='x.xxx.x.x.xxx.x.'), b=dict(k='x...x...x...x...', d='x..x..x.x..x..x.', a='x.xxx.xxx.xxx.xx', s='....x.......x..x', h='..x...x...x...x.'), bl=[0, 3, 2, 0]),
 'vidula': dict(r=40, s=A7, bpm=132, hook='0:3 2:3 4:2 7:4 6:4 | 4:3 2:3 3:2 0:8', i=['lead', 'bell'], f=['lead', 'strings'], pad='strings', bass='growl', ost='lead', op=['thunder', 'thunder'], a=dict(k='x.......x.......', h='x.x.x.x.x.x.x.x.'), b=dict(k='x...x...x...x...', s='....x.......x...', H='..x...x...x...x.', h='xxxxxxxxxxxxxxxx', p='....x.......x.x.'), bl=[0, 5, 2, 6]),
 'hima': dict(r=42, s=[0, 2, 3, 7, 8], bpm=100, hook='4:4 3:4 2:4 1:4 | 0:6 2:2 1:8', i=['glass', 'bell'], f=['bell', 'strings'], pad='glass', bass='b808', ost='box', op=['wind'], a=dict(O='x...............', z='x.......x.......'), b=dict(k='x.....x...x.....', p='........x.......', h='x.xxx.xxx.xxxxxx', z='x...x...x...x...', O='x...............'), bl=[0, 3, 4, 1]),
 'tharu': dict(r=37, s=[0, 1, 5, 7, 8], bpm=88, hook='0:8 3:8 | 4:6 3:2 1:8', i=['organ', 'choiru'], f=['choir', 'lead'], pad='choiru', bass='growl', ost='glass', op=['thunder'], a=dict(O='x.......x.......', B='x...............'), b=dict(k='x..x..x...x..x..', s='....x.......x...', O='x...............', h='x.x.x.x.x.x.x.x.', H='..............x.'), bl=[0, 0, 1, 4]),
 'gini': dict(r=45, s=[0, 1, 4, 5, 7, 8, 10], bpm=126, hook='4:2 5:2 4:2 2:2 1:2 2:2 0:4 | 0:2 1:2 2:2 4:2 5:4 4:4', i=['reed'], f=['reed', 'veena'], pad='strings', bass='sub', ost='veena', op=['screech'], a=dict(p='....x.......x...', d='x..x..x.x..x..x.', z='x...x...x...x...'), b=dict(k='x...x...x...x...', d='x..x..xxx..x..xx', j='.xx.xx.x.xx.xx.x', p='....x.......x...', z='x.x.x.x.x.x.x.x.'), bl=[0, 0, 3, 1]),
 'naga': dict(r=41, s=H7, bpm=100, hook='0:4 1:1 0:1 1:2 2:4 1:4 | 4:3 5:1 4:2 2:2 1:2 0:6', i=['reed'], f=['reed', 'choiru'], pad='choiru', bass='b808', ost='pizz', op=['hiss', 'hiss'], a=dict(d='x.....x.........', i='..x.x...x.x.x...', z='x.......x.......'), b=dict(k='x..x..x.....x...', p='....x.......x...', d='x..x..x...x.x...', i='x.xxx.xxx.xxx.xx', h='x.x.x.xxx.x.x.x.'), bl=[0, 0, 1, 0]),
 'gurulu': dict(r=43, s=[0, 2, 3, 5, 7, 9, 10], bpm=138, hook='4:6 6:2 7:8 | 8:4 7:2 6:2 4:8', i=['strings', 'brass'], f=['brass', 'strings'], pad='strings', bass='sub', ost='stac', op=['screech', 'wind'], a=dict(O='x.......x.......', D='x..xx.x.x..xx.x.'), b=dict(k='x..x..x.x..x..x.', s='....x.......x...', D='x.xxx.xxx.xxx.xx', H='x...x...x...x...', O='x...............'), bl=[0, 6, 5, 3]),
 'yanthra': dict(r=36, s=[0, 1, 3, 5, 6, 7, 8], bpm=112, hook='0:2 0:2 0:1 0:1 4:2 0:2 0:2 3:4 | 0:2 0:2 0:1 0:1 5:2 4:4 3:2 1:2', i=['chug'], f=['chug', 'brass'], pad='organ', bass='growl', ost=None, op=['roar'], a=dict(X='x.......x...x...', O='x.......x.......'), b=dict(k='x.xx..x.x.xx..x.', s='....x.......x...', X='x...x...x...x..x', H='x.x.x.x.x.x.x.x.', O='x...............'), bl=[0, 0, 0, 1]),
 'ulama': dict(r=35, s=[0, 1, 3, 6, 7], bpm=84, hook='0:2 r:2 3:2 r:2 2:2 r:6 | 4:2 r:2 3:2 r:2 1:4 0:4', i=['pizz'], f=['pizz', 'choiru'], pad='choiru', bass='b808', ost='pizz', op=['wind', 'screech'], a=dict(B='x.......x.......'), b=dict(k='x.....x.x.......', p='........x.......', B='x...............', h='x..x..x.x..x.xxx', i='....x..x....x..x'), bl=[0, 0, 3, 1]),
 'vega': dict(r=45, s=P5, bpm=144, tri=1, hook='0:1 1:1 2:1 3:3 2:3 1:3 | 3:1 4:1 5:1 4:3 3:3 0:3', i=['strings', 'flute'], f=['flute', 'strings'], pad='strings', bass='sub', ost='stac', op=['wind'], a=dict(D='x.xx.xx.xx.x', a='..x..x..x..x'), b=dict(k='x.....x.....', D='x.xx.xx.xx.x', a='xxxxxxxxxxxx', s='...x.....x..', H='x.....x.....'), bl=[0, 3, 4, 0]),
 'sinha': dict(r=38, s=A7, bpm=96, hook='0:4 4:4 7:6 6:2 | 4:2 5:2 6:4 4:8', i=['brass', 'strings'], f=['brass', 'choir'], pad='choir', bass='growl', ost='stac', op=['roar', 'conch'], a=dict(O='x.....x.x.....x.', b='x.xxx.xxx.xxx.xx'), b=dict(k='x...x...x...x...', O='x.......x.......', b='x.xxx.xxx.xxxxxx', s='....x.......x...', d='x..x..x.x..x..x.', C='x...............'), bl=[0, 5, 2, 6]),
 'grahana': dict(r=36, s=[0, 2, 3, 6, 7, 8, 11], bpm=90, hook='7:8 6:4 5:4 | 4:4 3:4 2:4 0:4', i=['organ', 'choir'], f=['organ', 'choir'], pad='choir', bass='growl', ost='bell', op=['thunder'], a=dict(O='x...............', z='x...............'), b=dict(k='x..x..x.x..x..x.', s='....x.......x...', O='x...............', h='x.xxx.xxx.xxx.xx', D='x..x..x...x..x..'), bl=[0, 5, 3, 4]),
 'malli': dict(r=40, s=[0, 2, 4, 5, 7, 9, 10], bpm=104, hook='0:2 0:2 2:2 3:2 4:4 4:4 | 5:2 4:2 3:2 2:2 0:4 r:4', i=['choiro', 'reed'], f=['reed', 'shout'], pad='choiro', bass='sub', ost='veena', op=['conch'], a=dict(d='x...j...x.j.t.ii', p='....x.......x...'), b=dict(k='x.......x.......', d='x...x.i.x.x.t.tt', j='..x...x...x..x..', p='....x.......x...', a='x.xxx.x.x.xxx.xx', O='x...............'), bl=[0, 0, 3, 4]),
 'kavi': dict(r=41, s=A7, bpm=168, hook='7:2 8:2 9:2 8:2 7:4 4:4 | 5:2 6:2 7:4 4:8', i=['flute'], f=['flute', 'strings'], pad='strings', bass='growl', ost='harp', op=['wind'], a=dict(h='x.x.x.x.x.x.x.x.', i='x..x..x...x.x...'), b=dict(k='x.........x.....', s='....x..x.x..x...', h='x.x.x.x.x.x.x.x.', i='x..x..x...x.x.xx', H='..........x.....'), bl=[0, 5, 6, 3]),
 'neon': dict(r=38, s=[0, 3, 5, 7, 10], bpm=122, hook='0:2 1:1 0:1 2:2 0:2 3:4 2:4 | 0:2 1:1 0:1 4:2 3:2 2:8', i=['pizz', 'flute'], f=['flute', 'shout'], pad='choiro', bass='b808', ost='pizz', op=['screech'], a=dict(D='x..n..T.D..nT.Tn', i='x.xxx.xxx.xxx.xx'), b=dict(k='x...x...x...x...', D='x..x..T.D..xT.TT', n='..xx..xx..xx..xx', i='x.xxx.xxx.xxx.xx', p='............x...'), bl=[0, 0, 2, 4]),
 'angam': dict(r=43, s=P5, bpm=108, hook='0:2 2:2 3:2 2:2 4:4 3:4 | 2:2 3:2 2:2 1:2 0:8', i=['shout'], f=['reed', 'shout'], pad='choiro', bass='sub', ost=None, op=['conch'], a=dict(D='x..D.D..T.D.T.nn', t='....x...x...x...'), b=dict(k='x.......x.......', D='x..x.x..x.x.x...', J='...x....x..x....', T='....x...x...x.xx', d='x..x..x...x..x..', p='....x.......x...', O='x...............'), bl=[0, 0, 3, 0]),
 'mohini': dict(r=45, s=[0, 2, 3, 5, 7, 8, 11], bpm=84, tri=1, hook='4:3 7:3 6:3 5:3 | 4:3 2:3 3:3 1:3', i=['box'], f=['choiru', 'box'], pad='choiru', bass='sub', ost='box', op=['wind'], a=dict(B='x...........'), b=dict(k='x.....x.....', p='...x.....x..', O='x...........', B='x...........', h='x.xx.xx.xx.x', z='x...........'), bl=[0, 5, 3, 4]),
 'kalu': dict(r=38, s=[0, 1, 4, 5, 8, 10], bpm=78, hook='0:4 r:2 1:2 0:2 r:2 4:4 | 3:4 r:2 2:2 1:8', i=['harp', 'choiru'], f=['choiru', 'lead'], pad='strings', bass='b808', ost='harp', op=['thunder'], a=dict(B='x.......x.......', z='x...............'), b=dict(k='x......x..x.....', p='........x.......', h='x.x.x.xxx.x.xxxx', H='......x.........', B='x...............'), bl=[0, 0, 1, 4]),
 'thera': dict(r=36, s=[0, 2, 3, 5, 7, 10], bpm=92, hook='0:4 0:2 1:2 2:4 3:4 | 4:4 3:2 2:2 0:8', i=['choiro', 'brass'], f=['brass', 'choiro'], pad='choiro', bass='sub', ost=None, op=['conch'], a=dict(O='x...x...x...x...', b='....x.x.....x.xx'), b=dict(k='x...x...x...x...', O='x...x...x...x...', s='....x.xx....x.xx', b='x.xxx.xxx.xxx.xx', d='x.......x..x....'), bl=[0, 0, 3, 4]),
 'sona': dict(r=34, s=P5, bpm=88, hook='0:3 0:1 2:4 1:4 0:4 | 3:3 3:1 4:4 2:8', i=['brass'], f=['brass', 'shout'], pad='choiro', bass='b808', ost=None, op=['roar'], a=dict(O='x..x....x..x....', p='....x.......x...'), b=dict(k='x..x....x.xx....', s='....x.......x...', p='....x.......x...', h='x.x.x.x.x.x.x.x.', O='x...............', d='..x...x...x...xx'), bl=[0, 0, 3, 2]),
 'khanja': dict(r=43, s=H7, bpm=146, hook='0:2 1:2 2:2 1:2 4:2 2:2 1:2 0:2 | 4:2 5:2 7:2 5:2 4:2 2:2 1:4', i=['veena'], f=['veena', 'flute'], pad='strings', bass='sub', ost='pizz', op=['wind'], a=dict(j='x..x..x.x..x..x.', z='x...x...x...x...'), b=dict(k='x...x...x...x...', j='x.xx.xx.x.xx.xxx', p='..x...x...x...x.', d='x.......x.......', z='x...x...x...x...'), bl=[0, 0, 1, 0]),
 'labhiya': dict(r=41, s=M7, bpm=112, hook='0:2 2:2 4:2 2:2 5:2 4:2 2:4 | 1:2 3:2 5:2 3:2 4:8', i=['pizz', 'flute'], f=['flute', 'brass'], pad='strings', bass='sub', ost='harp', op=['conch'], a=dict(d='x.....x.x.......', i='..x...x...x...x.'), b=dict(k='x...x...x...x...', d='x..x..x.x..x..x.', p='....x.......x...', i='..x.x.x...x.x.xx', O='x...............'), bl=[0, 3, 4, 0]),
 'kinduri': dict(r=48, s=[0, 2, 4, 6, 7, 9, 11], bpm=104, hook='4:2 5:2 6:4 7:2 6:2 4:4 | 3:2 4:2 5:4 2:8', i=['harp', 'flute'], f=['flute', 'strings'], pad='strings', bass='sub', ost='harp', op=['wind'], a=dict(z='x.......x.......', i='..x...x...x...x.'), b=dict(k='x...x...x...x...', j='..x..x.x..x..x.x', p='....x.......x...', z='x...x...x...x...', h='..x...x...x...x.'), bl=[0, 4, 3, 1]),
 'gopalu': dict(r=37, s=[0, 1, 4, 5, 7, 8, 10], bpm=96, hook='0:3 1:3 0:2 r:4 4:4 | 3:3 1:3 0:2 r:8', i=['reed', 'choiro'], f=['reed', 'chug'], pad='choiro', bass='growl', ost='bell', op=['roar', 'wind'], a=dict(D='x..T..D.D.T.T...', z='x...x...x...x...'), b=dict(k='x.....x.x.....x.', D='x..x..x.x.T.T.TT', J='..x..x.....x....', s='............x...', z='x.x...x.x...x...', O='x...............'), bl=[0, 0, 1, 0]),
 'sura': dict(r=40, s=[0, 3, 5, 6, 7, 10], bpm=94, hook='0:2 r:1 0:1 1:2 2:2 4:2 r:2 5:4 | 4:2 r:1 4:1 2:2 1:2 0:8', i=['brass'], f=['brass', 'veena'], pad='choiro', bass='b808', ost='stac', op=[], a=dict(k='x.......x.x.....', p='....x.......x...'), b=dict(k='x..x..x...x.....', s='....x.......x...', p='....x.......x..x', h='x.xxx.x.x.xxx.x.', d='x.......x.x.....', H='..............x.'), bl=[0, 0, 3, 4]),
 'basic': dict(r=41, s=M7, bpm=118, hook='0:2 2:2 4:2 2:2 0:2 r:2 4:2 r:2 | 5:2 4:2 2:2 1:2 0:4 r:4', i=['pizz', 'reed'], f=['reed', 'flute'], pad='organ', bass='sub', ost='pizz', op=[], a=dict(j='x..x..x...x.x...', i='..x...x...x...x.'), b=dict(k='x...x...x...x...', j='x..x..xx.x..x.x.', p='....x.......x...', i='..x.x.x...x.x.xx'), bl=[0, 3, 4, 0]),
 'shape': dict(r=43, s=M7, bpm=128, hook='4:2 4:1 5:1 4:2 2:2 4:4 r:4 | 5:2 5:1 6:1 5:2 3:2 4:8', i=['veena', 'brass'], f=['brass', 'veena'], pad='strings', bass='b808', ost='pizz', op=[], a=dict(k='x...x...x...x...', h='..x...x...x...x.'), b=dict(k='x...x...x...x...', p='....x.......x...', h='..x.x.x...x.x.xx', H='..x...x...x...x.', j='x..x..x.x..x..x.'), bl=[0, 5, 3, 4]),
 'thadi': dict(r=38, s=[0, 2, 4, 5, 7, 9, 10], bpm=108, hook='0:4 r:2 0:2 2:2 0:2 r:4 | 4:2 3:2 2:2 1:2 0:4 r:4', i=['brass'], f=['brass', 'reed'], pad='organ', bass='b808', ost='stac', op=[], a=dict(D='x.......x.......', z='....x.......x...'), b=dict(k='x.....x.x.......', D='x.......x...x...', p='....x.......x...', h='x.x.x.x.x.x.x.x.', d='..x..x.x..x..x.x'), bl=[0, 0, 3, 4]),
    'sedas': dict(r=45, s=M7, bpm=126, hook='4:2 r:1 4:1 5:2 4:2 2:4 r:4 | 4:2 r:1 4:1 6:2 5:2 4:8', i=['veena', 'flute'], f=['brass', 'veena'], pad='strings', bass='sub', ost='pizz', op=[], a=dict(k='x...x...x...x...', h='..x...x...x...x.'), b=dict(k='x...x...x...x...', p='....x.......x...', h='x.x.x.x.x.x.x.x.', j='x..x..xx.x..x.x.', H='..x...x...x...x.'), bl=[0, 4, 5, 3]),
    'kukka': dict(r=40, s=[0, 2, 3, 5, 7, 8, 10], bpm=122, hook='0:1 0:1 3:2 2:2 0:2 4:4 r:4 | 0:1 0:1 3:2 5:2 4:2 2:8', i=['pizz', 'reed'], f=['reed', 'brass'], pad='strings', bass='b808', ost='stac', op=[], a=dict(k='x.......x.......', h='x.x.x.x.x.x.x.x.'), b=dict(k='x..x..x...x..x..', p='....x.......x...', h='x.xxx.xxx.xxx.xx', j='..x..x..x..x..x.'), bl=[0, 5, 2, 6]),
    'dinel': dict(r=42, s=[0, 2, 4, 5, 7, 9, 10], bpm=132, hook='0:2 0:2 4:4 5:2 4:2 r:4 | 0:2 0:2 6:4 4:8', i=['brass'], f=['brass', 'reed'], pad='organ', bass='b808', ost='stac', op=[], a=dict(D='x...x...x...x...', z='..x...x...x...x.'), b=dict(k='x...x...x...x...', D='x.....x...x.....', p='....x.......x..x', d='..x.x...x.x...x.', h='x.x.x.x.x.x.x.x.'), bl=[0, 3, 0, 4]),
    'gindari': dict(r=38, s=[0, 1, 4, 5, 7, 8, 10], bpm=112, hook='4:6 5:2 4:4 r:4 | 3:4 1:4 0:8', i=['flute', 'veena'], f=['reed', 'flute'], pad='strings', bass='sub', ost='pizz', op=[], a=dict(D='x.......x.......', z='..x..x....x..x..'), b=dict(k='x.....x...x.....', D='x..x..x.x..x..x.', p='....x.......x...', d='..x...x...x...x.'), bl=[0, 1, 0, 5]),
    'andare': dict(r=43, s=M7, bpm=114, hook='4:1 5:1 4:1 2:1 0:2 2:2 4:4 r:4 | 5:1 6:1 5:1 4:1 2:2 1:2 0:8', i=['flute', 'pizz'], f=['reed', 'flute'], pad='organ', bass='sub', ost='pizz', op=[], a=dict(d='x..x..x.x..x..x.', i='..x...x...x...x.'), b=dict(k='x.......x.......', D='x..x..x.x..x..x.', z='....x.......x...', d='..x.x.x...x.x.x.', i='..x...x...x...x.'), bl=[0, 3, 4, 0]),
    'party': dict(r=41, s=[0, 2, 3, 5, 7, 9, 10], bpm=124, hook='0:1 r:2 0:1 r:2 3:2 r:2 2:2 r:4 | 0:1 r:2 0:1 r:2 4:2 3:2 2:2 r:4', i=['pizz'], f=['brass', 'reed'], pad='organ', bass='b808', ost='stac', op=[], a=dict(k='x...x...x...x...', H='..x...x...x...x.'), b=dict(k='x...x...x...x...', p='....x.......x...', H='..x...x...x...x.', h='x.xxx.xxx.xxx.xx', j='...x..x....x..x.'), bl=[0, 0, 3, 6]),
}
OSTP = [0, 2, 4, 2, 5, 4, 2, 4]
def make(id):
    q = F[id]; R = np.random.default_rng(zlib.crc32(id.encode())); N = 12 if q.get('tri') else 16; st = 60 / q['bpm'] / 4; bar = st * N; bars = 22; tot = int((bars * bar + 2.5) * SR); K = kit(R); s = q['s']; L = len(s)
    dry, wet, low, dr = (np.zeros((tot, 2)) for _ in range(4)); kicks = []
    def put(B, x, t, g=1., pan=0.): i = int(t * SR); x = x[:max(0, tot - i)]; B[i:i + len(x), 0] += x * g * min(1, 1 - pan); B[i:i + len(x), 1] += x * g * min(1, 1 + pan)
    dg = lambda d: s[d % L] + 12 * (d // L)
    def fit(n, ins): lo, hi = dict(brass=(48, 68), chug=(31, 46), choir=(50, 70), choiro=(45, 64), choiru=(55, 76), flute=(70, 91), reed=(62, 82), veena=(52, 74), harp=(60, 84), pizz=(52, 74), bell=(66, 88), box=(70, 92), glass=(66, 88), lead=(60, 80), strings=(55, 78), organ=(48, 70), shout=(50, 64), stac=(55, 78)).get(ins, (50, 74)); return n
    oct_ = dict(brass=12, chug=0, choir=12, choiro=12, choiru=24, flute=36, reed=24, veena=12, harp=24, pizz=24, bell=36, box=36, glass=36, lead=24, strings=24, organ=12, shout=12, stac=24); cache = {}
    def tone(ins, n, d, k=0): c = (ins, n, round(d, 3), k); return cache.setdefault(c, None) if cache.get(c) is not None else cache.__setitem__(c, INS[ins](n, d, R)) or cache[c]
    def up(ins, d): n = q['r'] + oct_[ins] + dg(d); lim = dict(flute=93, reed=84, box=96, bell=93, glass=93, shout=66, choiro=67, choir=72, brass=72, chug=52, lead=86).get(ins, 90); lo = dict(chug=33, shout=48, brass=46).get(ins, 0);
        # one octave only, whatever the root is
    def note(ins, d):
        n = q['r'] + oct_[ins] + dg(d); lim = dict(flute=93, reed=84, box=96, bell=93, glass=93, shout=66, choiro=67, choir=72, brass=72, chug=48, lead=86).get(ins, 88)
        while n > lim: n -= 12
        return n
    H = []; t0 = 0
    for w in q['hook'].replace('|', ' ').split(): a, b = w.split(':'); H.append((t0, None if a == 'r' else int(a), int(b))); t0 += int(b)
    def hook(b0, n, ins, g, pan=0., over=0, w=.4):
        for b in range(b0, b0 + n, 2):
            for a, d, l in H:
                if d is None: continue
                end = b + 2 >= b0 + n and n > 2 and a >= N * 1.5; x = tone(ins, note(ins, 0 if end and l >= 4 else d + over), l * st * .96); t = b * bar + a * st + R.uniform(0, .006); put(dry, x, t, g, pan); put(wet, x, t, g * w, -pan)
    def grid(b0, n, G, g=1.):
        for b in range(b0, b0 + n):
            last = b == b0 + n - 1
            for c, row in G.items():
                for i, z in enumerate(row[:N]):
                    if z == '.' or c == 'C' and b != b0: continue
                    k = c if z == 'x' else z
                    if k not in K: k = c
                    if c in 'Oz' and b % 2 and i == 0 and c == 'z': pass
                    v = g * (1.1 if i % 4 == 0 else .82) * R.uniform(.88, 1.06); pan = dict(h=.3, H=-.3, i=.35, j=.25, a=-.35, b=-.35, n=.2, z=.4, X=-.2, p=.05).get(k, 0); t = (b * N + i) * st + (0 if k in 'kO' else R.uniform(0, .006)); put(dr, K[k], t, v, pan); 
                    if k in 'OXpsz': put(wet, K[k], t, v * .30, -pan)
                    if k == 'k': kicks.append(t)
            if last and n > 1:
                for i in range(N // 2, N): put(dr, K['D' if i % 3 == 0 else 'T' if i % 2 else 'J'], (b * N + i) * st, g * (.35 + .6 * (i - N / 2) / (N / 2)), .2 * (-1) ** i)
    def bass(b0, n, g=1.):
        P = [i for i, z in enumerate((q['b'].get('k') or 'x' + '.' * 15)[:N]) if z == 'x']
        for b in range(b0, b0 + n):
            m = q['r'] + dg(q['bl'][(b // 1) % 4]); m = m if m >= 31 else m + 12; m = m - 12 if m > 46 else m
            for j, i in enumerate(P): l = (P[j + 1] if j + 1 < len(P) else N) - i; put(low, tone(q['bass'], m, min(l, 5) * st * .9), (b * N + i) * st, g)
    def pad(b0, n, g):
        for b in range(b0, b0 + n, 2):
            rt = q['bl'][(b // 1) % 4]
            for d, p in ((0, 0), (2, -.35), (4, .35)): x = tone(q['pad'], note(q['pad'], rt + d), bar * 2 * .97, d); put(dry, x, b * bar, g * .5, p); put(wet, x, b * bar, g * .5, -p)
    def ost(b0, n, g):
        if not q['ost']: return
        for b in range(b0, b0 + n):
            rt = q['bl'][b % 4]
            for i in range(0, N, 2 if q['bpm'] > 110 or N == 12 else 1 if q['ost'] in ('stac',) else 2): x = tone(q['ost'], note(q['ost'], rt + OSTP[(i // (2 if N == 16 and q['bpm'] <= 110 and q['ost'] != 'stac' else 1)) % 8]), st * 1.8); put(dry, x, (b * N + i) * st, g * (1 if i % 4 == 0 else .7), .45 * (-1) ** (i // 2)); put(wet, x, (b * N + i) * st, g * .3)
    # 0-6 the walk in
    for k, o in enumerate(q['op']):
        t = [0, 3 * bar][k % 2]; x = conch(q['r'] + 19, 2.4 * bar if bar < 1.6 else 3.4, R) if o == 'conch' else FX[o](R); put(dry, x, t, .8); put(wet, x, t, .7)
    I = q['i']; hook(0, 2, I[0], .55, 0, 0, .8); hook(2, 4, I[0], .85, 0, 0, .6); hook(4, 2, I[-1], .6, .25, 0, .6); pad(0, 6, .42); ost(2, 4, .30); put(dr, K['O'], 0, 1.1); put(wet, K['O'], 0, .6); grid(2, 4, q['a'], .8); bass(4, 2, .5); put(dry, riser(2 * bar, R), 4 * bar, .8)
    # 6-14 fight, 14-18 quiet, 18-22 harder
    x = K['C']; f0, f1 = q['f'][0], q['f'][-1]
    for b in (6, 10, 18): put(dr, x, b * bar, .9); put(wet, K['O'], b * bar, .7); put(dr, K['O'], b * bar, .9)
    grid(6, 8, q['b']); bass(6, 8); hook(6, 4, f0, .82); hook(10, 4, f1, .74, .15); hook(10, 4, f0, .42, -.2); pad(6, 8, .34); ost(6, 8, .34)
    pad(14, 4, .62); hook(14, 4, I[-1], .72, 0, 0, .9); grid(14, 4, {k: v for k, v in q['a'].items() if k in 'OBzidD'}, .55); put(dry, riser(bar * 2, R), 16 * bar, .8)
    grid(18, 4, {**q['b'], 'C': 'x...............'}, 1.05); bass(18, 4, 1.05); hook(18, 4, f0, .82); hook(18, 4, f1, .55, .25, 2 if f1 not in ('shout', 'chug') else 0); pad(18, 4, .40); ost(18, 4, .40)
    # room, the kick pushing the rest down, and glue
    n = int(SR * 2.4); tt = np.arange(n) / SR; ir = np.stack([filt(R.standard_normal(n), 'bandpass', [180, 6500]) * np.exp(-tt * 2.9) for _ in (0, 1)], 1); w = np.stack([fftconvolve(wet[:, c], ir[:, c])[:tot] for c in (0, 1)], 1); w *= .022
    duck = np.ones(tot); e = np.clip(np.arange(int(.22 * SR)) / (.22 * SR), 0, 1) ** .7
    for t in kicks: i = int(t * SR); m = min(len(e), tot - i); duck[i:i + m] = np.minimum(duck[i:i + m], .45 + .55 * e[:m])
    y = (dry * .52 + w) * duck[:, None] + low * (.25 + .75 * duck[:, None]) * .62 + dr * .74; y = np.stack([filt(y[:, c], 'high', 28) for c in (0, 1)], 1)
    a, b = int(6 * bar * SR), int(22 * bar * SR); tail = y[b:].copy(); m = min(len(tail), int(2 * SR)); y[a:a + m] += tail[:m] * np.linspace(1, 0, m)[:, None] * .8 # the end rings into the start of the loop
    y = y[:b + int(.12 * SR)]; y[b:] = y[a:a + len(y) - b]; rms = np.sqrt(np.mean(y[a:b] ** 2)); y = np.tanh(y / rms * .245 * 1.15) / 1.15; y = y / max(1, np.abs(y).max() / .97)
    out = f'dist/m/e-{id}.mp3'; ff = shutil.which('ffmpeg') or os.path.expanduser('~/bin/ffmpeg.exe'); subprocess.run([ff, '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', 'pipe:0', '-codec:a', 'libmp3lame', '-b:a', '96k', out], input=(y * 32000).astype('<i2').tobytes(), check=True)
    return id, dict(bar=round(bar, 5), a=round(6 * bar, 4), b=round(22 * bar, 4), calm=[round(14 * bar, 4), round(18 * bar, 4)]), os.path.getsize(out), float(np.abs(y).max()), float(np.sqrt(np.mean(y ** 2)))
if __name__ == '__main__':
    ids = sys.argv[1:] or list(F); J = 'src/tracks.json'; o = json.load(open(J)) if os.path.exists(J) else {}
    with ProcessPoolExecutor(2) as ex:
        for id, t, n, pk, rm in ex.map(make, ids): o[id] = t; print(id, n // 1024, 'KB', round(t['b'], 1), 's', 'peak', round(pk, 2), 'rms', round(rm, 3), flush=True)
    json.dump(o, open(J, 'w'), separators=(',', ':'))
