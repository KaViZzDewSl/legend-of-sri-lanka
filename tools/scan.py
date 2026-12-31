import sys; sys.path.insert(0, 'tools')
import glob, json, numpy as np
from concurrent.futures import ProcessPoolExecutor
from bvh import load
def job(f):
    try: m = load(f)
    except Exception as e: return [(f, 'ERR ' + repr(e))]
    P, out = m['P'], []; H = P['Hips']
    for lim, a, b in [('RH', 'RightArm', 'RightHand'), ('LH', 'LeftArm', 'LeftHand'), ('RF', 'RightUpLeg', 'RightFoot'), ('LF', 'LeftUpLeg', 'LeftFoot')]:
        rel = P[b] - H; v = np.linalg.norm(np.gradient(rel, axis=0), axis=1) * 60; v = np.convolve(v, np.ones(5) / 5, 'same'); ext = np.linalg.norm(P[b] - P[a], axis=1); L = np.percentile(ext, 99.7); th = 5.0 if 'H' in lim else 5.6; i = 20
        while i < m['n'] - 30:
            w = v[max(0, i - 20):i + 21]
            if v[i] > th and v[i] == w.max():
                j = i + int(np.argmax(ext[i:i + 12])); d = P[b][j] - H[j]; hz = np.hypot(d[0], d[2]); fwd = m['W']['Spine1'][j] @ np.array([0, 0, 1.]); yaw = np.degrees(np.arctan2(d[0], d[2]) - np.arctan2(fwd[0], fwd[2])); yaw = (yaw + 180) % 360 - 180
                sup = 'LeftFoot' if lim == 'RF' else 'RightFoot'
                y = P[b][j][1]
                if hz > .5 and ext[j] > .72 * L and (lim[1] == 'H' or y > .35): out.append((m['id'], lim, round(j / 60, 2), round(float(v[i]), 1), round(float(y), 2), round(float(hz), 2), int(yaw), round(float(min(P['LeftFoot'][j][1], P['RightFoot'][j][1])), 2)))
                i += 15
            i += 1
    return [(m['id'], m['n'] / 60, out)]
if __name__ == '__main__':
    fs = sorted(glob.glob('raw/mocap/*.bvh')); R2 = []
    with ProcessPoolExecutor(8) as ex:
        for r in ex.map(job, fs): R2 += r
    json.dump(R2, open('raw/scan.json', 'w'))
    for r in R2:
        if len(r) == 2: print(r); continue
        o = sorted(r[2], key=lambda q: -q[3]); print(r[0], '%.0fs' % r[1], len(o), ' '.join(f"{q[1]}@{q[2]}v{q[3]:.0f}y{q[4]}r{q[5]}a{q[6]}{'J' if q[7]>.22 else ''}" for q in o[:7]))
