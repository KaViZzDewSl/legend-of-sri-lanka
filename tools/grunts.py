# raw/grunts/*.wav -> dist/voice/fight-<m|d|f>.mp3: every sound at the start of its own 1.5 s slot, in the order of USE. python tools/grunts.py
import subprocess, json, numpy as np
SR = 32000; H = 320; SLOT = 1.5
USE = {'m': {'ha': [0, 1, 2, 3, 4], 'uh': [6, 7, 8, 9, 10, 11, 12, 13], 'yell': [14, 17], 'ko': [18, 20]}, 'd': {'ha': [0, 1, 2, 4, 5, 6], 'uh': [7, 8, 9, 10, 12, 14, 15], 'yell': [11, 17], 'ko': [16, 13]}, 'f': {'ha': [0, 1, 2, 3], 'uh': [4, 5, 6, 7, 8, 9], 'yell': [10, 11], 'ko': [12, 13, 14]}}
LOUD = {'ha': .62, 'uh': .82, 'yell': .9, 'ko': .9}; M = {}
for k, U in USE.items():
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'raw/grunts/{k}.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    w = np.array([np.sqrt((a[i:i + H] ** 2).mean()) for i in range(0, len(a) - H, H)]); on = w > max(.006, w.max() * .03); S = []; i = 0
    while i < len(on):
        if on[i]:
            j = i; q = 0
            while j < len(on) and q < 25: q = 0 if on[j] else q + 1; j += 1
            S.append((i, j - q)); i = j
        else: i += 1
    out = np.zeros(int(SR * SLOT * sum(map(len, U.values()))), np.float32); n = 0; M[k] = {}
    for kind, L in U.items():
        M[k][kind] = [n, len(L)]
        for c in L:
            s, e = S[c]; x = a[max(0, s * H - 96):min(len(a), e * H + 1900)].copy()[:int(SR * 1.4)]; f = min(1600, len(x) // 4); x[-f:] *= np.linspace(1, 0, f) ** 1.5; x[:64] *= np.linspace(0, 1, 64)
            r = np.sqrt(np.sort(x ** 2)[-len(x) // 2:].mean()); x = np.tanh(x * (.26 / r) * 1.1) * LOUD[kind]; x *= min(1, .95 / abs(x).max()); p = int(n * SLOT * SR); out[p:p + len(x)] = x; n += 1
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-codec:a', 'libmp3lame', '-b:a', '64k', f'dist/voice/fight-{k}.mp3'], input=out.tobytes(), check=True)
json.dump(M, open('src/grunts.json', 'w'), separators=(',', ':')); print(M)
