# python3 toyclothes.py <old folk.json> <old wear.json> <folk.json from toy.py> <folk.json out> <wear.json out> [only these names]
# Cuts every piece of clothing again for the toy bodies of toy.py: round sleeves and trouser legs, smooth tops, skirts like a bell.
import base64, json, struct, sys, re
import numpy as np, scipy.sparse as sp
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
T = {'i1': 'i1', 'u1': 'u1', 'i2': '<i2', 'u2': '<u2'}
class Pack:
    def __init__(s, f): raw = s.raw = base64.b64decode(json.load(open(f))['b']); n = struct.unpack('<I', raw[:4])[0]; s.H = json.loads(raw[4:4 + n]); s.at = 4 + n
    def get(s, q): return np.frombuffer(s.raw, T[q[0]], q[2], s.at + q[1])
    def save(s, f):
        out = bytearray(); done = {}
        def put(q):
            if isinstance(q, np.ndarray): a = q
            elif isinstance(q, list) and len(q) == 3 and isinstance(q[0], str) and q[0] in T:
                if tuple(q) in done: return done[tuple(q)]
                a = s.get(q)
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
        walk(s.H); h = json.dumps(s.H, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); json.dump({'b': base64.b64encode(struct.pack('<I', len(h)) + h + bytes(out)).decode()}, open(f, 'w')); print(f, len(s.raw), '->', 4 + len(h) + len(out))
OF, OW, NF = Pack(sys.argv[1]), Pack(sys.argv[2]), Pack(sys.argv[3]); ONLY = set(sys.argv[6].split(',')) if len(sys.argv) > 6 else None
pos = OF.H['pos']; nb = OF.H['nb']; part = OF.get(OF.H['part']).astype(int); F = OF.get(OF.H['F']).astype(int).reshape(-1, 3); GRP = np.array([0, 3, 4, 3, 4, 1, 2, 1, 2, 5, 5, 5, 5, 1, 2, 3, 4, 0]); TV0, TV1, TVn = OF.H['TV']
sm = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
lerp = lambda a, b, k: a + (b - a) * k
def normals(P, I): N = np.zeros_like(P); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); [np.add.at(N, I[:, c], f) for c in range(3)]; return N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
class Body:
    def __init__(s, K, i): b = K.H['bodies'][i]; s.P = K.get(b['P']).reshape(-1, 3) * pos; s.J = np.array(b['J']).reshape(-1, 3); s.tab = K.get(b['tab']).reshape(-1, 25) / 20000.; s.limb = np.array(b['limb']); s.hy = s.J[0, 1]; s.ub = s.J[21, 1] - s.hy; s.N = normals(s.P, F)
    def v(s, y): return (y - s.hy) / s.ub * .7
    def ring(s, v, a): r = np.clip((v - TV0) / TV1, 0, TVn - 1.001); q = r.astype(int); f = r - q; x = (a / (2 * np.pi) % 1) * 24; j = x.astype(int) % 24; u = x - np.floor(x); g = lambda q, j: s.tab[q, 1 + j % 24]; return (g(q, j) * (1 - u) + g(q, j + 1) * u) * (1 - f) + (g(q + 1, j) * (1 - u) + g(q + 1, j + 1) * u) * f, s.tab[q, 0] * (1 - f) + s.tab[q + 1, 0] * f
    def lim(s, o, t): return np.interp(np.clip(t, 0, 1) * 8, np.arange(9), s.limb[o:o + 9])
def frame(d): e1 = np.cross([0, 0, 1.], d); e1 /= np.linalg.norm(e1); return np.c_[d, e1, np.cross(d, e1)]
# how far a piece may stand off: sleeves and top, legs
EASE = [(r'puffbod|smockbod|strapbod', .042, .03, .007), (r'smock|blouse', .042, .03), (r'puffer|teddy', .036, .03), (r'hood|sweat|cable|cardi|coat|robe|jacket|varsity|field', .025, .03), (r'bag|slack|cargo|jog|flare', .02, .032), (r'jeans|shorts', .018, .02), (r'legging|slim', .012, .01), (r'suit|dinner', .02, .022), (r'boxtee|boxshirt|mtee|longtee|shirt', .02, .02), (r'bib', .02, .02)]
FLARE = {'pencil': .02, 'jeanskirt': .035, 'pleatskirt': .085, 'tierskirt': .095, 'twirlskirt': .125, 'tutuskirt': .16, 'maxiskirt': .1, 'gownskirt': .17, 'ruffledress': .1, 'tierdress': .12, 'mididress': .07, 'gown': .16, 'partydress': .11, 'shift': .05, 'wrapdress': .08, 'robe': .05, 'raincoat': .055}
SHOE = re.compile('sneak|loafer|brogue|fedora|maryj|tbar|dolly|balletb|bootfoot'); ROUGH = re.compile('pleat|tutu|tier|gownskirt|twirlskirt|maxi|cable|puffer|teddy|robe|dress|gown')
used = np.zeros(nb, bool); used[F.ravel()] = True
# where the arm leaves the body, all around it: u = a + b cos + c sin, measured along the arm
def arm_at(P, J, sg):
    sh, el, wr = (5, 7, 13) if sg < 0 else (6, 8, 14); S, M, R_ = J[sh], J[el], J[wr]; l1, l2 = np.linalg.norm(M - S), np.linalg.norm(R_ - M); f1, f2 = frame((M - S) / l1), frame((R_ - M) / l2); u1, u2 = (P - S) @ f1, (P - M) @ f2; q = lerp(u1, u2 + [l1, 0, 0], sm(-.03, .03, u2[:, 0] / l2)[:, None]); return q, l1 + l2
def hole(al, ph, w): X = np.c_[np.ones(len(al)), np.cos(ph), np.sin(ph)]; k = np.linalg.solve(X.T @ (X * w[:, None]) + np.diag([1e-6, 1e-3, 1e-3]), X.T @ (al * w)); return lambda p: k[0] + k[1] * np.cos(p) + k[2] * np.sin(p)
def bodyhole(B, sg):
    g = 1 if sg < 0 else 2; e = np.vstack([F[:, [0, 1]], F[:, [1, 2]]]); e = e[(part[e] == g).any(1) & (part[e] == 0).any(1)]; i = np.unique(e); q, l = arm_at(B.P[i], B.J, sg); return hole(q[:, 0] / l, np.arctan2(q[:, 2], q[:, 1]), np.ones(len(i))), B.P[i, 1].min()
NW = np.zeros((nb, 18)); [np.add.at(NW, (np.arange(nb), NF.get(NF.H['si']).reshape(-1, 4)[:, c]), NF.get(NF.H['sw']).reshape(-1, 4)[:, c] / 255.) for c in range(4)]
def cut(K, name, it):
    men = it.get('men'); i = 9 if men else 3; O, B = Body(OF, i), Body(NF, i); r = K.get(it['r']).astype(int).reshape(-1, 3); w = K.get(it['w']).reshape(-1, 3) / 8000.; o = K.get(it['o']).reshape(-1, 3); n = len(r); m = K.get(it['m']).astype(int); I = m[K.get(it['I']).astype(int)].reshape(-1, 3)
    s = np.array([abs(O.P[q[0], k] - O.P[q[1], k]) / q[2] for k, q in enumerate(it['s'])]); P0 = (O.P[r] * w[:, :, None]).sum(1) + o * s * it['q']; si = K.get(it['si']).reshape(-1, 4); sw = K.get(it['sw']).reshape(-1, 4) / 255.; W = np.zeros((n, 18)); [np.add.at(W, (np.arange(n), si[:, c]), sw[:, c]) for c in range(4)]
    E = np.vstack([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); E = E[E[:, 0] != E[:, 1]]; es = np.sort(E, 1); ue, cnt = np.unique(es, axis=0, return_counts=True); A = sp.coo_matrix((np.ones(len(ue) * 2), (np.r_[ue[:, 0], ue[:, 1]], np.r_[ue[:, 1], ue[:, 0]])), (n, n)).tocsr(); rim = np.zeros(n, bool); rim[ue[cnt == 1].ravel()] = True
    re_ = ue[cnt == 1]; R = sp.coo_matrix((np.ones(len(re_) * 2), (np.r_[re_[:, 0], re_[:, 1]], np.r_[re_[:, 1], re_[:, 0]])), (n, n)).tocsr(); keepr = sp.diags((~rim).astype(float)); L = keepr @ A + R; dg = np.asarray(L.sum(1)).ravel(); L = sp.diags(1 / np.maximum(dg, 1)) @ L; ok = (dg > 0)[:, None]
    def taubin(P, k, w): 
        for g in range(k * 2): P = P + (-.53 if g % 2 else .5) * w[:, None] * ok * (L @ P - P)
        return P
    N0 = normals(P0, I); ez = next((e for e in EASE if re.search(e[0], name)), (0, .018, .022)); y = P0[:, 1]; v = O.v(y); flare = FLARE.get(name)
    cz0 = O.ring(v, v * 0)[1]; dd0 = np.hypot(P0[:, 0], P0[:, 2] - cz0) - O.ring(v, np.arctan2(P0[:, 0], P0[:, 2] - cz0))[0]; aw = np.isin(GRP, (1, 2)); sleeves = (W[:, aw].sum(1) > .9).sum() > 20; q_, l_ = arm_at(P0, O.J, 1); q2_, _ = arm_at(P0, O.J, -1); rmin = np.minimum(np.hypot(q_[:, 1], q_[:, 2]), np.hypot(q2_[:, 1], q2_[:, 2]))
    stray = (v < .44) if not sleeves else (v < .3) & (dd0 < .05) & (rmin > .12); W[np.ix_(stray, aw)] = 0; W[W.sum(1) < .01, 17] = 1; W /= W.sum(1)[:, None]
    ga = [W[:, GRP == g].sum(1) for g in range(6)]; aL, aR, lL, lR = ga[1], ga[2], ga[3], ga[4]
    nc, comp = connected_components(A); vmax, vmin = np.full(nc, -9.), np.full(nc, 9.); np.maximum.at(vmax, comp, v); np.minimum.at(vmin, comp, v); jacket = (vmax[comp] > .3) & (vmin[comp] > -.45); lL, lR = np.where(jacket, 0, lL), np.where(jacket, 0, lR) # the hem of a top or jacket hangs around both legs together
    outer = .013 if re.search('jacket|cardi|coat|varsity|puffer|teddy|ziphood|field|robe', name) else 0 # room for the shirt under it
    soft = lambda e, cap: outer + np.where(e < .009, .009 + .25 * np.maximum(e - .009, -.012), .009 + cap * (1 - np.exp(-(e - .009) / cap)))
    def press(e, key, k): # folds stay, only smaller
        key = np.round(key).astype(int); key -= key.min(); c = np.bincount(key); a = np.bincount(key, e) / np.maximum(c, 1); return a[key] + (e - a[key]) * k
    # raise the armpit: real sleeves are cut low, on short arms that would look like wings
    H0 = {}; dv = np.zeros(n)
    if sleeves:
        for sg, wa in ((-1, aL), (1, aR)):
            q, l = arm_at(P0, O.J, sg); al, ph = q[:, 0] / l, np.arctan2(q[:, 2], q[:, 1]); e = (wa > .3) & (wa < .7) & (al < .75); hb, ylow = bodyhole(B, sg); H0[sg] = (hole(al[e], ph[e], np.ones(e.sum())) if e.sum() > 8 else hb, hb)
            if e.sum() > 8: y0 = np.percentile(y[e], 6); y1 = min(ylow - .01, y0 + .3); dv = np.maximum(dv, np.where((P0[:, 0] * sg > 0) & (y < y0), (y1 - y0) * np.clip((y - y.min()) / max(y0 - y.min(), .05), 0, 1), np.where((P0[:, 0] * sg > 0), (y1 - y0) * sm(y0 + .16, y0, y), 0)) * sm(.35, .85, np.abs(np.sin(np.arctan2(P0[:, 0], P0[:, 2] - cz0))))) if y1 > y0 else dv
    # the middle
    x, z = P0[:, 0], P0[:, 2] - cz0; a = np.arctan2(x, z); d = np.hypot(x, z); Ro = O.ring(v, a)[0]; yn = y + dv; vn = O.v(yn); Rn, cz = B.ring(np.maximum(vn, -.02), a); e = soft(d - Ro, ez[3] if len(ez) > 3 else ez[1]); kn = sm(.72, .6, vn); inn = (N0[:, 0] * np.sin(a) + N0[:, 2] * np.cos(a)) < -.2
    if flare is not None: # a bell from the hips down
        top = min(y.max(), O.hy + .1 * O.ub / .7); f = np.clip((top - y) / (top - y.min()), 0, 1); body = np.maximum(ga[1], ga[2]) < .3; D = d - Ro; bins = np.round(v * 24); key = (bins - bins.min()).astype(int); c = np.bincount(key[body], minlength=key.max() + 1); av = np.bincount(key[body], D[body], key.max() + 1) / np.maximum(c, 1); det = np.clip((D - av[key]) * (.55 if ROUGH.search(name) else .3), -.022, .022); zi = np.zeros(n, bool); zz = K.get(it['z']); zi[m[zz == 0]] = True; zi[m[zz > 0]] = False; zi &= zi.mean() < .6; bell = .013 + flare * f ** .8 + det * sm(0, .25, f) - np.where(inn | zi, .014, 0); e = lerp(e, bell, sm(0, .06, f)); Rl = B.ring(np.full(n, -.02), a)[0]; Rn = np.where(v < 0, np.maximum(Rn, Rl), Rn)
    else: e = lerp(e, press(np.where(ga[1] + ga[2] < .3, e, ez[1] * .6), v * 24, .5 - .4 * sm(.16, .06, v)), sm(.6, .5, v))
    rn = lerp(d, Rn + e, kn); c2 = lerp(cz0, cz, kn); Pt = np.c_[np.sin(a) * rn, yn, c2 + np.cos(a) * rn]
    out = Pt * np.maximum(1 - aL - aR - (0 if flare is not None else lL + lR), 0)[:, None]; tot = np.maximum(1 - aL - aR - (0 if flare is not None else lL + lR), 0)
    for sg, wa, wl, (hp, knee, an, sh, el, wr) in ((-1, aL, lL, (1, 3, 15, 5, 7, 13)), (1, aR, lR, (2, 4, 16, 6, 8, 14))):
        if flare is None and wl.max() > .01: # trouser legs
            J, G = O.J, B.J; ys = [J[an, 1], J[knee, 1], J[hp, 1]]; ax = np.interp(y, ys, [J[an, 0], J[knee, 0], J[hp, 0]]); az = np.interp(y, ys, [J[an, 2], J[knee, 2], J[hp, 2]]); dx, dz = P0[:, 0] - ax, P0[:, 2] - az; l = np.maximum(np.hypot(dx, dz), 1e-5); tt = np.interp(y, ys, [1, .5, 0]); e = soft(l - O.lim(9, tt), ez[2]) + (.045 * sm(.5, 1, tt) if 'flare' in name else 0); e = np.where(wl > .5, press(np.where(wl > .5, e, ez[2] * .6), tt * 20, .5), e); rr = B.lim(9, tt) + e; out += wl[:, None] * np.c_[G[hp, 0] + dx / l * rr, y, G[hp, 2] + dz / l * rr]; tot += wl
        if wa.max() > .01: # sleeves
            S, M, R_ = O.J[sh], O.J[el], O.J[wr]; l1, l2 = np.linalg.norm(M - S), np.linalg.norm(R_ - M); S2 = B.J[sh]; dd = B.J[wr] - S2; dd /= np.linalg.norm(dd); f1, f2, fn = frame((M - S) / l1), frame((R_ - M) / l2), frame(dd); u1, u2 = (P0 - S) @ f1, (P0 - M) @ f2; q = lerp(u1, u2 + [l1, 0, 0], sm(-.03, .03, u2[:, 0] / l2)[:, None]); r0 = np.maximum(np.hypot(q[:, 1], q[:, 2]), 1e-5); al = q[:, 0] / (l1 + l2); ho, hn = H0.get(sg, (None, None)); ph = np.arctan2(q[:, 2], q[:, 1]); al2 = al if ho is None else np.where(al > ho(ph), 1 - (1 - al) * (1 - hn(ph)) / (1 - ho(ph)), al + hn(ph) - ho(ph)); al2 = np.where(al > 1, al, al2); e = soft(r0 - O.lim(0, al), ez[1]); e = np.where(wa > .5, press(np.where(wa > .5, e, ez[1] * .6), al * 18, .5), e)
            rr = B.lim(0, al2) + e; out += wa[:, None] * (S2 + np.c_[al2 * (l1 + l2), q[:, 1] / r0 * rr, q[:, 2] / r0 * rr] @ fn.T); tot += wa
    P = out / np.maximum(tot, 1e-6)[:, None]
    # iron the cloth, most of all around the shoulders and between the legs
    arm = aL + aR; leg = lL + lR; jn = np.clip(1.6 * np.minimum(arm, 1 - arm) * 2, 0, 1); 
    if flare is None: jn = np.maximum(jn, np.clip(np.minimum(leg, 1 - leg) * 3.2, 0, 1))
    for _ in range(3): jn = np.maximum(jn, L @ jn)
    P = taubin(P, 24, jn); P = taubin(P, 4 if ROUGH.search(name) else 14, np.ones(n))
    # nothing pokes through: keep a small distance to the body everywhere
    bodyF = F[((part[F] != 5) | (B.v(B.P[:, 1])[F] < .84)).all(1)]; bv = np.unique(bodyF); gap = .008 + .004 * (not re.search('legging|slim', name)); inside = np.zeros(n, bool)
    tree = cKDTree(B.P[bv]); inc = [[] for _ in range(nb)]
    for fi, tr in enumerate(bodyF):
        for q in tr: inc[q].append(fi)
    K8 = 10; mx = max(len(q) for q in inc); incA = np.full((nb, mx), -1); 
    for q in range(nb): incA[q, :len(inc[q])] = inc[q]
    armness = lambda P: sm(.35, .65, arm)
    fgrp = part[bodyF] % 5; farm = (fgrp == 1).any(1) | (fgrp == 2).any(1); fmid = (fgrp == 0).any(1) | (fgrp > 2).any(1)
    def near(P):
        _, j = tree.query(P, k=K8); c = incA[bv[j]].reshape(n, -1); a_, b_, c_ = [B.P[bodyF[c][:, :, q]] for q in range(3)]; p = P[:, None]; ab, ac, ap = b_ - a_, c_ - a_, p - a_; d1, d2 = (ab * ap).sum(2), (ac * ap).sum(2); bb, cc, bc = (ab * ab).sum(2), (ac * ac).sum(2), (ab * ac).sum(2); den = np.maximum(bb * cc - bc * bc, 1e-16); v_ = (cc * d1 - bc * d2) / den; w_ = (bb * d2 - bc * d1) / den; v_, w_ = np.maximum(v_, 0), np.maximum(w_, 0); sv = np.maximum(v_ + w_, 1); v_, w_ = v_ / sv, w_ / sv; q = a_ + ab * v_[:, :, None] + ac * w_[:, :, None]; dist = np.linalg.norm(q - p, axis=2); dist = np.where(c < 0, 9, dist); dist = dist + np.where((arm[:, None] > .6) & ~farm[c], .5, 0) + np.where((arm[:, None] < .3) & ~fmid[c], .5, 0); g = np.argmin(dist, 1); k = np.arange(n); t = bodyF[c[k, g]]; W3 = np.c_[1 - v_[k, g] - w_[k, g], v_[k, g], w_[k, g]]; Q = q[k, g]; Nn = (B.N[t] * W3[:, :, None]).sum(1); return t, W3, Q, Nn / np.maximum(np.linalg.norm(Nn, axis=1), 1e-9)[:, None]
    for g in range(8):
        t, W3, Q, Nn = near(P); h = ((P - Q) * Nn).sum(1); push = np.maximum(gap - h, 0) * (h > -.09); push = np.maximum(push, .5 * (L @ push)); P = P + Nn * push[:, None]
        if g < 6: P = taubin(P, 1, np.ones(n) * .6)
    if flare is None: # the two trouser legs never go through each other
        for sg, wl in ((-1, lL), (1, lR)): P[:, 0] = np.where((wl > .5) & (B.v(P[:, 1]) < -.02), sg * np.maximum(P[:, 0] * sg, .003), P[:, 0])
    t, W3, Q, Nn = near(P); h = ((P - Q) * Nn).sum(1)
    # the cloth moves the way the skin right under it moves
    Wb = (NW[t] * W3[:, :, None]).sum(1); w0 = Wb if flare is None else None
    if flare is not None: f2 = sm(-.02, -.12, B.v(P[:, 1]))[:, None]; W1 = W.copy(); W1[:, aw] = 0; W1[W1.sum(1) < .01, 17] = 1; W1 /= W1.sum(1)[:, None]; Wb = Wb * (1 - f2) + W1 * f2
    for _ in range(3): Wb = np.where(dg[:, None] > 0, .5 * Wb + .5 * (L @ Wb), Wb)
    W = Wb
    o4 = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, o4, 1); w4 /= w4.sum(1)[:, None]; w4 = np.round(w4 * 255).astype(int); w4[:, 0] = 255 - w4[:, 1:].sum(1)
    # sizes come from the tummy, not from the big head
    S3 = SPAN; val = [abs(B.P[q[0], k] - B.P[q[1], k]) for k, q in enumerate(S3)]; off = P - Q; q = float(np.abs(off).max() / 32000); it['s'] = [[int(q_[0]), int(q_[1]), round(float(v_), 6)] for q_, v_ in zip(S3, val)]; it['q'] = q
    it['r'] = t.astype('<u2').ravel(); W3 = np.round(W3 * 8000).astype(int); W3[:, 0] = 8000 - W3[:, 1:].sum(1); it['w'] = W3.astype('<i2').ravel(); it['o'] = np.round(off / q).astype('<i2').ravel(); it['si'] = o4.astype('u1').ravel(); it['sw'] = w4.astype('u1').ravel(); it['p'] = 1
    ln0 = np.linalg.norm(P0[ue[:, 0]] - P0[ue[:, 1]], axis=1); ln = np.linalg.norm(P[ue[:, 0]] - P[ue[:, 1]], axis=1); print(f'{name:13s} n {n:5d}  under {int((h < .002).sum()):4d}  far {h.max():.3f}  stretch {np.percentile(ln / np.maximum(ln0, .004), 99.5):.2f} {(ln / np.maximum(ln0, .004)).max():.2f}')
    return P, I
B3 = Body(NF, 3); vv = B3.v(B3.P[:, 1]); mid = np.nonzero(used & (part == 0))[0]
pick = lambda x, v, z: int(mid[np.argmin((B3.P[mid, 0] - x) ** 2 + (vv[mid] - v) ** 2 * .3 + (B3.P[mid, 2] - z) ** 2)])
SPAN = [[pick(-.3, .2, .01), pick(.3, .2, .01)], [pick(0, .08, .3), pick(0, .48, .3)], [pick(0, .2, -.3), pick(0, .2, .3)]]; print('sizes from', SPAN, [[B3.P[i].round(3).tolist() for i in q] for q in SPAN])
if __name__ == '__main__':
    NF.H['items'] = {}
    for K, D in ((OF, NF), (OW, OW)):
        for name, it in list(K.H['items'].items()):
            if K is OF: # copy the plain data over
                D.H['items'][name] = it; [it.__setitem__(k, K.get(v).copy()) for k, v in list(it.items()) if False]
            if not SHOE.search(name) and (ONLY is None or name in ONLY):
                it2 = dict(it); cut(K, name, it2); it.update({k: it2[k] for k in ('r', 'w', 'o', 'si', 'sw', 's', 'q', 'p')})
            if K is OF: [it.__setitem__(k, K.get(v).copy()) for k, v in list(it.items()) if isinstance(v, list) and len(v) == 3 and isinstance(v[0], str)]
    NF.save(sys.argv[4]); OW.save(sys.argv[5])
