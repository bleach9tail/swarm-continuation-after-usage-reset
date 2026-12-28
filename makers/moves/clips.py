# Turns movement clips from Mesh2Motion (github.com/Mesh2Motion/mesh2motion-app, art assets are CC0) into one small file for the game.
# First unpack them with unpack.cjs (see there), then:
#   python3 -I makers/moves/clips.py <unpacked folder>   ->  island-game/moves.json
# Each frame holds: the hips (sway, height, forward), where both ankles are (in leg lengths), and how hips, back, head and arms are turned.
import base64, json, os, sys
import numpy as np

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../island-game/moves.json')
FPS = 20
WALK = 'walk walk-happy walk-relaxed walk-female walk-formal run-female moonwalk'.split()
LOOP = ('dance-simple dance-charleston dance-arm-pump clapping singing guitar-playing drumming idle-a idle-subtle idle-listening idle-talking '
        'idle-foldarms fishing-reel farm-watering shovel-dig sitting-idle sitting-talking sitting-writing sit-ground-idle jumping-jacks meditate swim-idle').split()
ONCE = ('greeting yes reject confused victory victory-fist-pump fishing-cast fishing-catch farm-harvest '
        'farm-plantseed backflip throw-ball pick-up').split()


def qm(a, b):
    ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0)
    return np.stack([aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz], -1)


def qi(a): return a * np.array([-1, -1, -1, 1.])


def rot(q, v):
    u = q[..., :3]; t = 2*np.cross(u, v); return v + q[..., 3:]*t + np.cross(u, t)


def arc(a, b):  # the shortest turn from a to b
    a = a/np.linalg.norm(a); b = b/np.linalg.norm(b); q = np.append(np.cross(a, b), 1+a@b); return q/np.linalg.norm(q)


def load(name):
    j = json.load(open(os.path.join(SRC, name+'.json'))); data = open(os.path.join(SRC, name+'.bin'), 'rb').read()

    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]
        c, n = {5126: ('<f4', 4), 5122: ('<i2', 2), 5120: ('i1', 1)}[a['componentType']]; assert not a.get('sparse')
        st = v.get('stride') or n*k; at = v['byteOffset']+a.get('byteOffset', 0); raw = np.frombuffer(data, 'u1', st*(a['count']-1)+n*k, at)
        r = np.stack([raw[i*st:i*st+n*k] for i in range(a['count'])]).copy().view(c).astype(float)
        return r/{4: 1, 2: 32767, 1: 127}[n] if a.get('normalized') else r
    N = j['nodes']; par = {c: i for i, x in enumerate(N) for c in x.get('children', [])}; an = j['animations'][0]; ch = {}
    for c in an['channels']:
        s = an['samplers'][c['sampler']]; ch[c['target']['node'], c['target']['path']] = (acc(s['input'])[:, 0], acc(s['output']), s.get('interpolation', 'LINEAR'))
    T = max(v[0][-1] for v in ch.values()); return N, par, ch, T


def world(N, par, ch, times):
    W = {}; F = len(times)

    def val(i, p, d):
        if ch is None or (i, p) not in ch: return np.tile(np.array(N[i].get(p, d), float), (F, 1))
        t, v, ip = ch[i, p]
        if len(t) == 1: return np.tile(v[0], (F, 1))
        assert ip != 'CUBICSPLINE'; k = np.clip(np.searchsorted(t, times, 'right')-1, 0, len(t)-2); u = np.clip((times-t[k])/(t[k+1]-t[k]), 0, 1)[:, None]
        if ip == 'STEP': u = np.floor(u)
        a, b = v[k], v[k+1]
        if p == 'rotation': b = np.where((a*b).sum(-1, keepdims=True) < 0, -b, b)
        r = a+(b-a)*u; return r/np.linalg.norm(r, axis=-1, keepdims=True) if p == 'rotation' else r

    def go(i):
        if i in W: return W[i]
        q, t = val(i, 'rotation', [0, 0, 0, 1]), val(i, 'translation', [0, 0, 0])
        if i in par: Q, P = go(par[i]); q, t = qm(Q, q), P+rot(Q, t)
        W[i] = (q, t); return W[i]
    return {x.get('name'): go(i) for i, x in enumerate(N)}


def clip(name, kind):
    N, par, ch, T = load(name); F = max(8, round(T*FPS)) if kind != 'once' else round(T*FPS)+1
    times = np.arange(F)/F*T if kind != 'once' else np.linspace(0, T, F)
    A = world(N, par, ch, times); R = world(REST_N, REST_P, None, np.zeros(1)); D = lambda b: qm(A[b][0], qi(np.tile(R[b][0], (F, 1))))
    leg = np.linalg.norm(R['thigh_l'][1]-R['calf_l'][1])+np.linalg.norm(R['calf_l'][1]-R['foot_l'][1]); gy = R['foot_l'][1][0, 1]
    hip, chest, head = D('pelvis'), D('spine_03'), D('head'); O = {}; DN = np.array([0, -1., 0])
    O['hip'] = hip; O['chest'] = qm(qi(hip), chest); O['head'] = qm(qi(chest), head)
    for s, o in (('l', 'r'), ('r', 'l')):  # their left hand is on the side the game calls right
        up = R['lowerarm_'+s][1][0]-R['upperarm_'+s][1][0]; lo = R['hand_'+s][1][0]-R['lowerarm_'+s][1][0]
        ua = qm(D('upperarm_'+s), np.tile(arc(DN, up), (F, 1))); fa = qm(D('lowerarm_'+s), np.tile(arc(DN, lo), (F, 1)))
        O['a'+o] = qm(qi(chest), ua); O['f'+o] = qm(qi(ua), fa)
    c = (A['thigh_l'][1]+A['thigh_r'][1])/2; c0 = (R['thigh_l'][1][0]+R['thigh_r'][1][0])/2; pos = (c-c0)/leg; feet = {}
    for s, o in (('l', 'r'), ('r', 'l')):
        p = (A['foot_'+s][1]-c0)/leg; p[:, 1] = (A['foot_'+s][1][:, 1]-gy)/leg
        toe = rot(D('foot_'+s), np.array([0, 0, 1.])); feet[o] = np.column_stack([p, np.arctan2(toe[:, 0], np.maximum(np.hypot(toe[:, 0], toe[:, 2]), 1e-3)*np.sign(toe[:, 2]+1e-9)), -np.arcsin(np.clip(toe[:, 1], -1, 1))])
    info = {}
    if kind == 'walk':
        k = int(np.argmax(feet['r'][:, 2])); r = lambda a: np.roll(a, -k, 0); O = {n: r(v) for n, v in O.items()}; feet = {n: r(v) for n, v in feet.items()}; pos = r(pos)
        sp = []
        for f in feet.values():
            dz = (np.roll(f[:, 2], -1)-np.roll(f[:, 2], 1))/2; lowp = f[:, 1] < f[:, 1].min()+.05; sp += list(-dz[lowp & (dz*(1 if name != 'moonwalk' else -1) < 0)])
        info['s'] = round(float(np.median(sp)*F), 3)
    fr = np.column_stack([pos, feet['l'], feet['r']]+[np.where(O[n][:, 3:] < 0, -O[n], O[n])[:, :3] for n in ('hip', 'chest', 'head', 'al', 'ar', 'fl', 'fr')])
    print(f'{name:20s} {kind} {T:5.2f}s {F:3d} frames', info, 'foot y', fr[:, 4].min().round(2), 'hip y', pos[:, 1].min().round(2), pos[:, 1].max().round(2), 'z', fr[:, 5].min().round(2), fr[:, 5].max().round(2))
    return dict(k=kind[0], n=F, T=round(T, 3), **info), np.clip(np.round(fr*8000), -32767, 32767).astype('<i2')


REST_N, REST_P, _, _ = load('rest-pose')
meta, blob, at = {}, [], 0
for kind, L in (('walk', WALK), ('loop', LOOP), ('once', ONCE)):
    for name in L:
        m, f = clip(name, kind); m['at'] = at; at += len(f); meta[name] = m; blob.append(f)
json.dump({'w': 34, 'clips': meta, 'data': base64.b64encode(np.concatenate(blob).tobytes()).decode()}, open(OUT, 'w'), separators=(',', ':'))
print(len(meta), 'clips,', at, 'frames,', os.path.getsize(OUT)//1024, 'KB')
