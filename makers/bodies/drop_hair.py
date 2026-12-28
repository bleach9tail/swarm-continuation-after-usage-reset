# takes the older hair out of folk.json (hair now comes from makers/blend/hair.py). Run it after folk.json was made again.
import base64, json, os, struct
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../island-game/folk.json'); SZ = {'i1': 1, 'u1': 1, 'i2': 2, 'u2': 2}
b = base64.b64decode(json.load(open(F))['b']); n = struct.unpack('<I', b[:4])[0]; H = json.loads(b[4:4+n]); D = b[4+n:]; out = bytearray(); done = {}; H['hair'] = {}
def move(x):
    if isinstance(x, list) and len(x) == 3 and isinstance(x[0], str) and x[0] in SZ and isinstance(x[1], int):
        k = tuple(x)
        if k not in done:
            while len(out) % 4: out.append(0)
            done[k] = [x[0], len(out), x[2]]; out.extend(D[x[1]:x[1]+SZ[x[0]]*x[2]])
        return done[k]
    return [move(v) for v in x] if isinstance(x, list) else {k: move(v) for k, v in x.items()} if isinstance(x, dict) else x
H = json.dumps(move(H), separators=(',', ':')).encode(); H += b' '*(-len(H) % 4); json.dump({'b': base64.b64encode(struct.pack('<I', len(H))+H+bytes(out)).decode()}, open(F, 'w')); print(len(b)//1024, '->', (4+len(H)+len(out))//1024, 'KB')
