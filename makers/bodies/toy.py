# python3 toy.py <folk.json from soften.py> <folk.json out>
# Gives everybody the body of a soft toy: a smooth rounded tummy without a waist or hips, straight little legs, round arms and short feet.
# Only the outline changes. The points stay in the same order, so all clothes and hair keep following the body.
import base64, json, struct, sys
import numpy as np, scipy.sparse as sp
T = {'i1': 'i1', 'u1': 'u1', 'i2': '<i2', 'u2': '<u2'}
raw = base64.b64decode(json.load(open(sys.argv[1]))['b']); n = struct.unpack('<I', raw[:4])[0]; H = json.loads(raw[4:4 + n]); at = 4 + n
get = lambda q: np.frombuffer(raw, T[q[0]], q[2], at + q[1])
nb = H['nb']; part = get(H['part']).astype(int); t = get(H['t']) / 20000 - .5; F = get(H['F']).astype(int).reshape(-1, 3); pos = H['pos']
used = np.zeros(nb, bool); used[F.ravel()] = True
E = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); A = sp.coo_matrix((np.ones(len(E) * 2), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (nb, nb)).tocsr(); A.data[:] = 1; deg = np.asarray(A.sum(1)).ravel(); A = sp.diags(1 / np.maximum(deg, 1)) @ A
sm = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
lerp = lambda a, b, k: a + (b - a) * k
# by age: 1.6 5 9 13 18 35 75.  half width of the tummy, thickness of the legs and of the arms
WID = [.128, .148, .162, .172, .186, .196, .2]; LEGR = [.058, .066, .071, .074, .077, .08, .08]; ARMR = [.041, .045, .048, .05, .053, .056, .056]
PV = [-.2, -.05, .05, .15, .25, .35, .45, .53, .6, .66, .72]; PW = [.97, .99, 1, 1, .985, .95, .89, .815, .7, .54, .4] # the outline from the hips to the neck
for i, b in enumerate(H['bodies']):
    k = i % 7; he = i > 6; grown = [0, 0, 0, .3, .7, 1, 1][k]; J = np.array(b['J']).reshape(-1, 3); P0 = get(b['P']).reshape(-1, 3) * pos; P = P0.copy(); hy, ub = J[0, 1], J[21, 1] - J[0, 1]
    W, lr, ar = WID[k], LEGR[k], ARMR[k]; vo = lambda y: (y - hy) / ub * .7; v = vo(P0[:, 1]); mid = (part == 0) | (part == 5) & (v < .75)
    wide = lambda v: W * np.interp(v, PV, PW) * (1 + (.07 * grown * sm(.2, .5, v) if he else -.03 * grown * sm(.0, .12, v) * sm(.5, .3, v))); deep = lambda v: .8 * wide(v) * (1 + .03 * np.exp(-((v - .12) / .16) ** 2)); czn = lambda v: .012 * W / .16 + .006 * np.exp(-((v - .12) / .16) ** 2) + sm(.5, .72, v) * (J[12, 2] - .012)
    tabo = get(b['tab']).reshape(-1, 25) / 20000.; TV0, TV1, TVn = H['TV']; gv = TV0 + TV1 * np.arange(TVn)
    def ring(tab, v, a):
        r = np.clip((v - TV0) / TV1, 0, TVn - 1.001); q = r.astype(int); f = r - q; x = (a / (2 * np.pi) % 1) * 24; j = x.astype(int) % 24; u = x - np.floor(x); g = lambda q, j: tab[q, 1 + j % 24]
        return (g(q, j) * (1 - u) + g(q, j + 1) * u) * (1 - f) + (g(q + 1, j) * (1 - u) + g(q + 1, j + 1) * u) * f, tab[q, 0] * (1 - f) + tab[q + 1, 0] * f
    def rt(v, a): e = 2.25; return ((np.abs(np.sin(a)) / wide(v)) ** e + (np.abs(np.cos(a)) / deep(v)) ** e) ** (-1 / e)
    # the middle
    x, z = P0[mid, 0], P0[mid, 2]; vm = v[mid]; cz = ring(tabo, vm, vm * 0)[1]; a = np.arctan2(x, z - cz); d = np.hypot(x, z - cz); Ro = ring(tabo, vm, a)[0]; q = np.clip(d / np.maximum(Ro, 1e-4), 0, 1.02); Rn = rt(vm, a) * q; kn = sm(.7, .62, vm)
    Rn = lerp(d, Rn, kn); c2 = lerp(cz, czn(vm), kn); P[mid, 0] = np.sin(a) * Rn; P[mid, 2] = c2 + np.cos(a) * Rn
    # the neck is one smooth little pillar
    nm = (part == 5) & (v < .86); x, z = P[nm, 0], P[nm, 2] - J[12, 2]; d = np.maximum(np.hypot(x, z), 1e-5); k_ = (lerp(1, np.minimum(1, W * .42 / d), sm(.62, .69, v[nm]) * sm(.86, .78, v[nm])))[:, None]; P[nm] = np.c_[x * k_[:, 0], P[nm, 1], J[12, 2] + z * k_[:, 0]]
    Jn = J.copy(); lx = W * .5
    for s, (hp, knee, an, sh, el, wr) in {-1: (1, 3, 15, 5, 7, 13), 1: (2, 4, 16, 6, 8, 14)}.items():
        # legs: straight, the same thickness all the way
        m = part == (3 if s < 0 else 4); q = P0[m]; tt = t[m]; y = q[:, 1]; ys = [J[an, 1], J[knee, 1], J[hp, 1]]; ax = np.interp(y, ys, [J[an, 0], J[knee, 0], J[hp, 0]]); az = np.interp(y, ys, [J[an, 2], J[knee, 2], J[hp, 2]]); dx, dz = q[:, 0] - ax, q[:, 2] - az; l = np.maximum(np.hypot(dx, dz), 1e-5); cz0 = float(czn(np.array(0.))); r = lr * np.interp(tt, [0, .1, .5, .9, 1], [1.06, 1.05, 1, .95, .95])
        leg = np.c_[s * lx + dx / l * r, y, cz0 + dz / l * r]; ft = b['foot']; fcx = s * (ft[0] + ft[1]) / 2; hw = (ft[1] - ft[0]) / 2; sx, sz = max(.98, lr * .93 / hw), .8; zc = J[an, 2]
        foot = np.c_[s * (lx + .006) + (q[:, 0] - fcx) * sx, y, cz0 - .004 + (q[:, 2] - zc) * sz]; w = sm(.93, .995, tt)[:, None]; P[m] = lerp(leg, foot, w)
        Jn[hp] = [s * lx, J[hp, 1], cz0]; Jn[knee] = [s * lx, J[knee, 1], cz0 + .004]; Jn[an] = [s * lx, J[an, 1], cz0]
        # arms: round tubes that start inside the shoulder
        m = part == (1 if s < 0 else 2); q = P0[m]; tt = t[m]; S, L, R = J[sh], J[el], J[wr]; vs = float(vo(S[1])); S2 = np.array([s * (float(wide(np.array(vs))) - ar * .35), S[1] - .012 * ub, float(czn(np.array(vs)))]); l1, l2 = np.linalg.norm(L - S), np.linalg.norm(R - L); dd = (R - S) / np.linalg.norm(R - S); dd = np.array([dd[0], dd[1], dd[2] * .35]); dd /= np.linalg.norm(dd); L2 = S2 + dd * l1; R2 = L2 + dd * l2
        def frame(d): e1 = np.cross([0, 0, 1.], d); e1 /= np.linalg.norm(e1); return np.c_[d, e1, np.cross(d, e1)]
        d1, d2 = (L - S) / l1, (R - L) / l2; f1, f2, fn = frame(d1), frame(d2), frame(dd); u1, u2 = (q - S) @ f1, (q - L) @ f2; wl = sm(-.03, .03, u2[:, 0] / l2)[:, None]; c1 = np.c_[np.minimum(u1[:, 0], l1 + 9), u1[:, 1:]]; c = lerp(c1, u2 + [l1, 0, 0], wl); r0 = np.maximum(np.hypot(c[:, 1], c[:, 2]), 1e-5); al = c[:, 0] / (l1 + l2); rr = ar * np.interp(al, [-.1, .1, .5, .85, 1], [1.12, 1.1, 1, .9, .84]); hand = sm(.97, 1.03, al); rr = lerp(np.minimum(rr, r0 * 1.6), r0, hand)
        P[m] = S2 + np.c_[c[:, 0], c[:, 1] / r0 * rr, c[:, 2] / r0 * rr] @ fn.T; Jn[sh], Jn[el], Jn[wr] = S2, L2, R2
    # melt the joins together
    w = np.zeros(nb); w[mid] = .35 * sm(.7, .6, v[mid]) + .65 * np.maximum(sm(.36, .5, v[mid]) * sm(.7, .62, v[mid]), sm(.1, -.02, v[mid])); arm = (part == 1) | (part == 2); w[arm] = sm(.34, .1, t[arm]) + .3 * sm(1, .9, t[arm]) * sm(.1, .34, t[arm]); limb = (part == 3) | (part == 4); w[limb] = sm(.3, .05, t[limb]) + .35 * sm(.97, .9, t[limb]) * sm(.05, .3, t[limb]); w = np.clip(w, 0, 1) * (deg > 0)
    for g in range(46):
        for l in (.6, -.52 if g > 9 else 0): P += l * w[:, None] * (A @ P - P)
    # points that no face uses follow the nearest one that is
    near = get(H['near']).astype(int); un = ~used & (near < nb); P[un] = P[near[un]] + (P0[un] - P0[near[un]])
    b['J'] = [round(float(q), 4) for q in Jn.ravel()]
    # the outline around the middle, for skirts and coats
    al = np.arange(24) / 24 * 2 * np.pi; tab = np.zeros((TVn, 25)); body = used & ((part == 0) | (part > 2) & (part < 5)); vn = vo(P[:, 1])
    for r, g in enumerate(gv):
        if g > .62: tab[r] = tabo[r]; continue
        cz = float(czn(np.array(g))) if g > -.02 else cz0; tab[r, 0] = cz; near_ = body & (np.abs(vn - g) < .04); x, z = P[near_, 0], P[near_, 2] - cz; aa = np.arctan2(x, z); dd_ = np.hypot(x, z)
        for j, a in enumerate(al): e = np.abs((aa - a + np.pi) % (2 * np.pi) - np.pi); s_ = e < .2; tab[r, 1 + j] = np.percentile(dd_[s_], 92) if s_.sum() > 1 else float(rt(np.array(max(g, -.05)), np.array(a)))
    if i in (2, 5, 12): print(i, 'old', tabo[[2, 5, 8, 11], :][:, [0, 1, 7, 13]].round(3).tolist(), 'new', tab[[2, 5, 8, 11], :][:, [0, 1, 7, 13]].round(3).tolist())
    b['tab'] = np.clip(np.round(tab * 20000), -32767, 32767).astype('<i2').ravel()
    b['limb'] = [round(float(ar * q), 4) for q in np.interp(np.arange(9) / 8, [-.1, .1, .5, .85, 1], [1.12, 1.1, 1, .9, .84])] + [round(float(lr * q), 4) for q in np.interp(np.arange(9) / 8, [0, .1, .5, .9, 1], [1.06, 1.05, 1, .95, .95])]
    fm = used & (part == 4) & (t > .97); b['foot'] = [round(float(q), 4) for q in (P[fm, 0].min(), P[fm, 0].max(), P[fm, 2].min(), P[fm, 2].max(), b['foot'][4])]
    b['P'] = np.clip(np.round(P / pos), -32767, 32767).astype('<i2').ravel()
# some grown-ups are a bit rounder: a bigger soft tummy, arms and legs, nothing else
for q, i in (('heavyf', 5), ('heavym', 12)):
    b = H['bodies'][i]; P = b['P'].reshape(-1, 3) * pos; J = np.array(b['J']).reshape(-1, 3); v = (P[:, 1] - J[0, 1]) / (J[21, 1] - J[0, 1]) * .7; D = np.zeros_like(P); m = (part == 0) & used; r = np.maximum(np.hypot(P[:, 0], P[:, 2] - .015), 1e-5); k = .034 * np.exp(-((v - .14) / .26) ** 2) * sm(.62, .45, v); D[m] = (np.c_[P[:, 0] / r, 0 * r, (P[:, 2] - .015) / r * 1.15] * k[:, None])[m]
    for g in range(30): D = np.where((m & (v > -.02))[:, None], D, .5 * D + .5 * (A @ D)) if g < 12 else D + .5 * (A @ D - D)
    D[~used] = D[near[~used]] if len(near) == nb else 0; D[part == 5] = 0; mx = float(np.abs(D).max()); H['shape'][q] = [mx, np.round(D / mx * 127).astype('i1').ravel()]
# which bones pull at the skin around the arms: the shoulder follows gently, the tummy stays where it is
b = H['bodies'][2]; P = b['P'].reshape(-1, 3) * pos; J = np.array(b['J']).reshape(-1, 3); si = get(H['si']).reshape(-1, 4); sw = get(H['sw']).reshape(-1, 4) / 255.; GRP = np.array([0, 3, 4, 3, 4, 1, 2, 1, 2, 5, 5, 5, 5, 1, 2, 3, 4, 0]); W4 = np.zeros((nb, 18))
for c in range(4): W4[np.arange(nb), si[:, c]] += sw[:, c]
keep = part == 5
v5 = (P[:, 1] - J[0, 1]) / (J[21, 1] - J[0, 1]) * .7; mv = (sm(.86, .78, v5) * keep)[:, None] * W4[:, 9:12]; W4[:, 9:12] -= mv; W4[:, 12] += mv.sum(1) # the neck does not grow along with the big head
for L, g, up, lo_, hd in ((True, 1, 5, 7, 13), (False, 2, 6, 8, 14)):
    side = (P[:, 0] < 0) == L; A_, B_ = J[up], J[hd]; d = B_ - A_; u = (P - A_) @ d / (d @ d); on = np.where(part == g, sm(-.12, .14, u), 0.)
    for _ in range(5): on = np.where(keep, 0, .5 * on + .5 * (A @ on))
    on = np.where((part == g) & (u > .3), 1, on) * side; rest = W4.copy(); rest[:, GRP == g] = 0; t0 = rest.sum(1); rest[t0 < .01, 17] = 1; rest /= rest.sum(1)[:, None]; f = sm(.4, .6, u); h = sm(.97, 1.04, u); new = rest * (1 - on)[:, None]; new[:, up] += on * (1 - f); new[:, lo_] += on * f * (1 - h); new[:, hd] += on * f * h; W4 = np.where((side & ~keep & ((part == g) | (on > .002)))[:, None], new, W4)
o4 = np.argsort(-W4, 1)[:, :4]; w4 = np.take_along_axis(W4, o4, 1); w4 /= w4.sum(1)[:, None]; w4 = np.round(w4 * 255).astype(int); w4[:, 0] = 255 - w4[:, 1:].sum(1); H['si'] = o4.astype('u1').ravel(); H['sw'] = w4.astype('u1').ravel()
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
