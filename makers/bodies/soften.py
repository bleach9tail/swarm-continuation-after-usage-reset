# python3 soften.py <folk.json in> <folk.json out>
# Makes the sculpted bodies soft and toy-like: muscles, collarbones and other small shapes are smoothed away, the outline stays.
# It also leaves out the old sculpted faces (the head is drawn by island-game/face.js now), so the file gets smaller and loads faster.
import base64, json, struct, sys
import numpy as np, scipy.sparse as sp
T = {'i1': 'i1', 'u1': 'u1', 'i2': '<i2', 'u2': '<u2'}
raw = base64.b64decode(json.load(open(sys.argv[1]))['b']); n = struct.unpack('<I', raw[:4])[0]; H = json.loads(raw[4:4 + n]); at = 4 + n
get = lambda q: np.frombuffer(raw, T[q[0]], q[2], at + q[1])
nb = H['nb']; part = get(H['part']); t = get(H['t']) / 20000 - .5; F = get(H['F']).reshape(-1, 3)
if 'mask' in H:
    mask = get(H['mask']).reshape(-1, 6); used = np.zeros(nb, bool); used[F.ravel()] = True
    H['lipi'] = int(mask[:, 0].argmax()); headI = np.nonzero((part == 5) & (t > .8) & (mask[:, 5] < 20) & (mask[:, 4] < 20) & used)[0].astype('<u2')
    # points at the same spot on every body are one point
    key = np.hstack([get(b['P'])[:nb * 3].reshape(-1, 3) for b in H['bodies']]); _, one, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); m = len(one)
    E = inv[np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])]; A = sp.coo_matrix((np.ones(len(E) * 2), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (m, m)).tocsr(); A.data[:] = 1; d = np.asarray(A.sum(1)).ravel(); A = sp.diags(1 / np.maximum(d, 1)) @ A
    w = np.ones(nb); w[(part == 5)] = np.clip((.86 - t[part == 5]) / .06, 0, 1); limb = (part == 3) | (part == 4); w[limb] = np.clip((.97 - t[limb]) / .05, .25, 1); arm = (part == 1) | (part == 2); w[arm] = np.clip((1.06 - t[arm]) / .05, 0, 1)
    ww = np.zeros(m); np.maximum.at(ww, inv, w); ww[d == 0] = 0; new = {}
    for i, b in enumerate(H['bodies']):
        P0 = get(b['P'])[:nb * 3].reshape(-1, 3).astype(float); P = P0[one].copy()
        for k in range(110):
            for l in (.55, -.565): P += l * ww[:, None] * (A @ P - P)
        new[i] = np.clip(np.round(P[inv]), -32767, 32767).astype('<i2').ravel()
        print(i, 'moved', np.abs(P[inv] - P0).max(0) * H['pos'])
    for i, b in enumerate(H['bodies']): b['P'] = new[i]; [b.pop(k, 0) for k in ('mor', 'bul', 'head')]
    H['headI'] = headI; H['shape'] = {k: v for k, v in H['shape'].items() if k.startswith('heavy')}
    for k in ('nk', 'mi', 'mask', 'ringl', 'ringr', 'age', 'kpart', 'kd', 'kF', 'kn'): H.pop(k, 0)
# pack everything again
out = bytearray(); done = {}
def put(q):
    if isinstance(q, np.ndarray): a = q
    elif isinstance(q, list) and len(q) == 3 and isinstance(q[0], str) and q[0] in T:
        if tuple(q) in done: return done[tuple(q)]
        a = get(q)
    else: return None
    while len(out) % 4: out.append(0)
    r = [{'int8': 'i1', 'uint8': 'u1', 'int16': 'i2', 'uint16': 'u2'}[a.dtype.name], len(out), int(a.size)]; out.extend(a.tobytes())
    if isinstance(q, list): done[tuple(q)] = r
    return r
def walk(o):
    for k, v in (o.items() if isinstance(o, dict) else enumerate(o)):
        r = put(v)
        if r is not None: o[k] = r
        elif isinstance(v, (dict, list)): walk(v)
walk(H); h = json.dumps(H, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4)
json.dump({'b': base64.b64encode(struct.pack('<I', len(h)) + h + bytes(out)).decode()}, open(sys.argv[2], 'w'))
print('size', len(raw), '->', 4 + len(h) + len(out))
