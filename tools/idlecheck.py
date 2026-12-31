# which stance loops have a punch in them, and how far every loop's hands travel
import json, struct, numpy as np, sys
from scipy.spatial.transform import Rotation as R
b = open('dist/t/moves.bin', 'rb').read(); n = struct.unpack('<I', b[:4])[0]; h = json.loads(b[4:4 + n]); B = h['bones']; nb = len(B)
for k, c in h['clips'].items():
    if c['k'] != 'l': continue
    q = np.frombuffer(b, '<i2', c['n'] * nb * 4, 4 + n + c['o']).reshape(c['n'], nb, 4).astype(float) + 1e-9; out = []
    for s, sg in (('Left', 1), ('Right', -1)):
        d = lambda x: R.from_quat(q[:, B.index(s + x)]).apply([sg, 0, 0]); p = d('Arm') * .29 + d('ForeArm') * .26; out.append((np.linalg.norm(p, axis=1).max(), (p[:, 2].max() - p[:, 2].min()), np.abs(np.diff(p, axis=0, append=p[:1])).max() * 40))
    print(k, c['src'], 'd%.2f' % c['d'], ' '.join('reach %.2f travel %.2f speed %.1f |' % o for o in out), 'PUNCH' if max(o[1] for o in out) > .2 else '')
