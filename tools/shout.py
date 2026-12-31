# Dinel's big shout: the two battle cries of raw/grunts/m.wav, held long, three throats on top of each other and the echo of an open beach. -> dist/voice/shout-dinel.mp3
import subprocess, numpy as np
SR = 32000; H = 320
def ff(a, f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f, '-ar', str(SR), '-f', 'f32le', '-'], input=a.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32)
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'raw/grunts/m.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
w = np.array([np.sqrt((a[i:i + H] ** 2).mean()) for i in range(0, len(a) - H, H)]); on = w > max(.006, w.max() * .03); S = []; i = 0
while i < len(on):
    if on[i]:
        j = i; q = 0
        while j < len(on) and q < 25: q = 0 if on[j] else q + 1; j += 1
        S.append((i, j - q)); i = j
    else: i += 1
out = np.zeros(int(SR * 3.0), np.float32)
for c, p, at, g in [(17, 1.06, 0, 1), (14, 1.0, .03, .7), (17, .80, .05, .55)]:
    s, e = S[c]; x = a[s * H:e * H]; x = ff(x, f'asetrate={int(SR * p)},aresample={SR},atempo=0.5,atempo=0.55'); v = np.sqrt(np.convolve(x ** 2, np.ones(3200) / 3200, 'same')) + 1e-4; n0 = int(np.argmax(v > v.max() * .3)); x = x[n0:]; v = v[n0:]; keep = np.maximum(v, v.max() * .035); T = np.arange(len(x)) / SR; x = x / keep * .2 * g * np.clip(1.15 - (T / 1.9) ** 3, 0, 1); k = int(at * SR); x = x[:len(out) - k]; out[k:k + len(x)] += x
t = np.arange(len(out)) / SR; out *= np.clip(t / .03, 0, 1); out = np.tanh(out * 2.6) * .7; out = ff(out, 'highpass=f=130,equalizer=f=1500:t=q:w=1:g=4,aecho=0.9:0.7:180|390:0.32|0.18,alimiter=limit=0.95')[:int(SR * 3)]; out = out.copy(); out[-6000:] *= np.linspace(1, 0, 6000)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-codec:a', 'libmp3lame', '-b:a', '64k', 'dist/voice/shout-dinel.mp3'], input=out.astype(np.float32).tobytes(), check=True)
r = [round(float(np.sqrt((out[i:i + SR // 4] ** 2).mean())), 2) for i in range(0, len(out), SR // 4)]; print('segments', len(S), 'loudness per quarter second', r)
