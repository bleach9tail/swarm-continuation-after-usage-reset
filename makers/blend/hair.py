# Every hairstyle, sculpted out of thick locks that are combed over the round head and then fall, with the soft light between them worked out in Blender.
#   python makers/blend/hair.py [only,these]  ->  island-game/hair.json
# Everything is measured in half-head-widths, from the middle of the head: x right, y up, z to the face. Angles: a goes around the head (0 is the face, 90 the right ear), h is how high (90 top, 0 ear level).
import base64, json, math, os, sys
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
pi, cos, sin, rad = math.pi, math.cos, math.sin, math.radians
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '../../island-game/hair.json')
nrm = lambda v: v/(np.linalg.norm(v)+1e-9)
D = lambda a, h: np.array([sin(rad(a))*cos(rad(h)), sin(rad(h)), cos(rad(a))*cos(rad(h))])
def U(d):  # how far out the head is in a direction (the same shape as in face.js)
    q = abs(d[0])**2.24+(abs(d[1])/(.93 if d[1] > 0 else .893))**2.24+(abs(d[2])/(.9 if d[2] > 0 else .954))**2.24; return q**(-1/2.24)
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(max(0., min(1., (x-a)/(b-a))))
rnd = np.random.RandomState(5); J = lambda k=1.: (rnd.rand()*2-1)*k
M = {}  # the piece that is being made
def start(): M.update(P=[], N=[], T=[], S=[], G=[], F=[], K=[]); rnd.seed(5)
def center(p): return np.array([0, min(p[1], 0.), -.02])

def lock(path, w, h, tone=0, col=0, side=None, tip=2.6, root=.45, m=7, flat=0, groove=.1, shine=1, blunt=0, edge=.6):
    """one lock of hair along a path. w: half its width, h: how thick, tip: how late it gets thin. side: which way its back faces, if not the middle of the head"""
    path = np.array(path, float); n = len(path); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; s = L/L[-1]; T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9
    b0 = len(M['P']); vs = np.linspace(-1, 1, m); ins = [.82, 0, -.82]; pr = 1+J(.05)+tone
    for i in range(n):
        p, t = path[i], T[i]; c = center(p) if side is None else np.array(side(s[i], p), float); o = nrm(p-c); N = nrm(o-t*o.dot(t)); B = np.cross(t, N); r = np.linalg.norm(p-c)
        k = (root+(1-root)*sm(0, .3, s[i]))*(1-s[i]**tip*(1-blunt))**edge; W = w*k; H = h*(.5+.5*sm(0, .25, s[i]))*max(.12, k)
        for j in range(m+3):
            v = vs[j] if j < m else ins[j-m]; e = max(0., 1-abs(v)**2.3)**.62; q = p+B*v*W
            if side is None and r > .3: q = c+(q-c)*(r/np.linalg.norm(q-c))
            nn = nrm(q-c) if side is None else N; gr = 1+groove*cos(v*3*pi); up = H*e*gr if j < m else -.22*H
            M['P'].append(q+nn*up); lift = v*1.05 if j < m else 0; M['N'].append(nrm(nn*(1 if j < m else -1)*(1-.55*abs(v)**2)+B*lift*(.9 if not flat else .5)+t*(.25*sm(.8, 1, s[i])))); M['T'].append(t); M['G'].append(s[i])
            y = q[1]/max(.6, np.linalg.norm(q)); band = shine*math.exp(-((y-.6-.05*tone*8-.05*abs(v))/.085)**2)*(1-abs(v)**2)*(1 if j < m else 0)
            M['S'].append(pr*((.6+.4*e**.8)*(1+.06*cos(v*3*pi)*(j < m)) if j < m else .5)*(1+.5*band)*(.86+.14*sm(0, .35, s[i]))); M['K'].append(col)
        if i:
            a, d = b0+(i-1)*(m+3), b0+i*(m+3)
            for j in range(m-1): M['F'] += [(a+j, d+j+1, d+j), (a+j, a+j+1, d+j+1)]
            M['F'] += [(a+m-1, a+m, d+m), (a+m-1, d+m, d+m-1), (a+m+2, a, d), (a+m+2, d, d+m+2)]
            for j in range(m, m+2): M['F'] += [(a+j, a+j+1, d+j+1), (a+j, d+j+1, d+j)]
def ball(c, r, col=0, sc=(1, 1, 1), tone=0, n=10, sh=1.):
    b = len(M['P'])
    for i in range(n+1):
        for j in range(2*n): a, f = i/n*pi, j/n*pi; d = np.array([sin(a)*sin(f), cos(a), sin(a)*cos(f)]); M['P'].append(np.array(c)+d*r*np.array(sc)); M['N'].append(nrm(d/np.array(sc))); M['T'].append(nrm(np.array([cos(f), -.4, -sin(f)]))); M['S'].append(sh+tone); M['G'].append(.4); M['K'].append(col)
    for i in range(n):
        for j in range(2*n): k = (j+1) % (2*n); a, d = b+i*2*n, b+(i+1)*2*n; M['F'] += [(a+j, d+j, d+k), (a+j, d+k, a+k)]
def ring(c, ax, R, r, col=1, n=18, m=8):
    b = len(M['P']); ax = nrm(np.array(ax, float)); e = nrm(np.cross(ax, [.3, 1, .2])); f = np.cross(ax, e)
    for i in range(n):
        o = e*cos(i/n*2*pi)+f*sin(i/n*2*pi)
        for j in range(m): d = o*cos(j/m*2*pi)+ax*sin(j/m*2*pi); M['P'].append(np.array(c)+o*R+d*r); M['N'].append(d); M['T'].append(np.cross(ax, o)); M['S'].append(1.); M['G'].append(0.); M['K'].append(col)
    for i in range(n):
        for j in range(m): a, d, k = b+i*m, b+(i+1) % n*m, (j+1) % m; M['F'] += [(a+j, a+k, d+k), (a+j, d+k, d+j)]
def over(A, B, off, n=9):
    """from one direction to another, over the head. off: how far away from the head at the start, middle and end"""
    A, B = nrm(np.array(A, float)), nrm(np.array(B, float)); w = math.acos(max(-1, min(1, A.dot(B)))); o = []
    for i in range(n): u = i/(n-1); d = nrm(A*sin((1-u)*w)+B*sin(u*w)) if w > 1e-3 else A; f = off[0]*(1-u)*(1-2*u)+off[1]*4*u*(1-u)+off[2]*u*(2*u-1); o.append(d*U(d)*(1+f))
    return o
def fall(p, L, out=0., tuck=0., wave=(0, 0), curl=(0, 0), g=5., ph=0., keep=.06, n=None):
    """lets a combed lock hang down from its last point. tuck: how far the end rolls in (minus: flicks out)"""
    p = [np.array(q) for q in p]; n = n or max(5, int(L*7)); t = nrm(p[-1]-p[-2]); q = p[-1].copy(); st = L/n; base = []
    for i in range(n):
        u = (i+1)/n; o = nrm(np.array([q[0], 0, q[2]+.02])); t = nrm(t+np.array([0, -g*st, 0])+o*out*st*(1-u)*3); e = tuck*sm(.45, 1, u)*st*5; t = nrm(t-o*e); q = q+t*st; r = np.linalg.norm(q); d = q/r; R = U(d)*(1+keep)
        if r < R and q[1] > -.8: q = d*R
        base.append(q.copy())
    for i, q in enumerate(base):
        u = (i+1)/n; o = nrm(np.array([q[0], 0, q[2]+.02])); b = np.cross([0, 1, 0], o); s = u*L
        if wave[0]: q = q+(b*sin(s*wave[1]+ph)+o*.5*cos(s*wave[1]+ph))*wave[0]*sm(0, .3, u)
        if curl[0]: q = q+(b*cos(s*curl[1]+ph)+o*(sin(s*curl[1]+ph)+1))*curl[0]*sm(0, .2, u)
        p.append(q)
    return p

# ---- the parts that hairstyles are made of ----
CROWN = D(180, 72)
def part(a, x=0.): return nrm(D(0, 58)*(1-sm(35, 150, abs(a)))+CROWN*sm(35, 150, abs(a))+np.array([x, 0, 0]))
def back(L, n=13, a0=58, w=.27, h=.13, x=0., off=(.05, .13, .09), layers=2, lo=8, front=None, **k):
    """long hair all around the back, from the part down. L: how far it hangs below ear level; front: how much longer it is near the face"""
    tip = k.pop('tip', 5); blunt = k.pop('blunt', 0)
    for ly in range(layers):
        m = n-ly
        for i in range(m):
            a = a0+(360-2*a0)*(i+.5*ly)/(n-1); a = a if a < 180 else a-360; f = 1-abs(a)/180; l = L*(1-.12*(layers-1-ly))*(1+J(.05)*(0 if blunt else 1))+(front or 0)*sm(.35, .72, f)
            o = [q+.05*ly for q in off]; p = over(part(a, x), D(a, lo), o); p = fall(p, l, ph=i*2.4+ly, **k); lock(p, w*(1+J(.08)), h, tone=.05*ly-.03, tip=tip, blunt=blunt)
def cropped(n=15, lo=-14, back_=-30, w=.23, h=.1, x=0., off=(.05, .1, .05), flick=.05, a0=62, tip=2.6, top=1):
    """short hair at the sides and the back"""
    for ly in range(2):
        for i in range(n-ly):
            a = a0+(360-2*a0)*(i+.5*ly)/(n-1); a = a if a < 180 else a-360; e = abs(a)/180; end = (lo+(back_-lo)*sm(.5, .85, e))*(1 if ly == 0 else .35)+(18 if ly else 0)*(1-sm(.5, .8, e))
            lock(over(part(a, x), D(a+J(4), end+J(3)), (off[0]+.05*ly, off[1]+.05*ly, off[2]+flick*(1+ly*.6))), w*(1+J(.1)), h, tone=.05*ly-.03, tip=tip)
def fringe(n=7, y=17, spread=52, w=.155, h=.085, off=(.06, .15, .09), layers=2, ragged=3, tip=4.2):
    """straight bangs over the forehead"""
    for ly in range(layers):
        for i in range(n-ly):
            u = ((i+.5*ly)/(n-1)*2-1); a = u*spread; lock(over(D(u*42, 66-4*abs(u)), D(a, y+J(ragged)-9*sm(.7, 1, abs(u))+(5 if ly else 0)), (off[0]+.04*ly, off[1]+.05*ly, off[2]+.045*ly)), w*(1+J(.08)), h, tone=.05*ly-.02, tip=tip)
def sweep(x=.42, dirn=-1, y=22, n=6, w=.18, h=.11, vol=.17, to=66, low=4, start=30):
    """a fringe combed to one side from a side part"""
    r = D(math.degrees(math.atan2(x, .62))*1., 56)
    for i in range(n):
        u = i/(n-1); a = dirn*(to-(to+start*dirn*0-6)*u*.86); lock(over(nrm(r+np.array([0, 0, -.55*(1-u)])), D(a, low+(y-low)*u**.8+J(1.5)), (.06, vol*(1.1-.25*u), .07+.02*u)), w*(1.1-.2*u), h, tone=.03*(i % 2), tip=3.4)
    for i in range(3): lock(over(nrm(r+np.array([0, 0, -.3*i])), D(-dirn*(58+i*9), 6+i*4), (.06, .12, .06)), w*.95, h*.9, tone=.02*i, tip=3)
def curtain(y=2, n=4, w=.17, h=.1, vol=.16, x=0., L=0, tuck=0.):
    """a middle part that frames the face on both sides"""
    for s in (-1, 1):
        for i in range(n):
            u = i/(n-1); p = over(nrm(D(s*3, 57+u*12)+np.array([x, 0, 0])), D(s*(66-15*(1-u)), y+14*u), (.06, vol, .085+.03*u))
            if L: p = fall(p, L*(1-.25*(1-u)), tuck=tuck)
            lock(p, w*(1+J(.06)), h, tone=.035*(i % 2), tip=4 if L else 3)
def wisps(L=.75, w=.085, a=70, tuck=.5):
    for s in (-1, 1): lock(fall(over(D(s*40, 50), D(s*a, 6), (.07, .13, .1)), L, tuck=tuck), w, .07, tone=.05, tip=2.4); lock(fall(over(D(s*48, 48), D(s*(a+11), 8), (.07, .13, .1)), L*.7, tuck=tuck), w*.8, .06, tip=2.4)
def up(tie, n=24, w=.2, h=.075, vol=.11, line=None, only=None):
    """all the hair combed up to one spot. line: where the hair starts, for an angle"""
    hl = line or (lambda a: 48-34*sm(35, 80, abs(a))-46*sm(85, 165, abs(a)))
    for ly in range(2):
        for i in range(n):
            a = (i+.5*ly)/n*360-180
            if only and not only(a): continue
            lock(over(D(a, hl(a)+(5 if ly else 0)), tie, (.0, vol+.02*ly, .06)), w, h, tone=.03*(i % 2)+.02*ly, tip=9, root=.75, shine=1.1)
def tail(tie, d, L, n=9, w=.2, h=.17, r=.2, out=.3, col=1, band=.19, **k):
    """a ponytail. d: which way it leaves the head"""
    tie, d = np.array(tie, float), nrm(np.array(d, float)); c = tie*U(tie)*1.06; e = nrm(np.cross(d, [0, 1, .3])); f = np.cross(d, e); g = k.pop('g', 3.2); tuck = k.pop('tuck', .15); wave = k.pop('wave', (0, 0)); curl = k.pop('curl', (0, 0))
    for i in range(n+3):
        inner = i >= n; a = i*2*pi/n+(.4 if inner else 0); o = e*cos(a)+f*sin(a); q = r*(.35 if inner else 1.); st = .09; nn = max(9, int(L*8)); t = nrm(d+o*.75); p = [c-d*.05+o*q*.35]; l = L*(1-.16*(i % 3)*.5+J(.04))
        for j in range(nn): u = (j+1)/nn; t = nrm(t+np.array([0, -g*l/nn*(.35+u), 0])-o*(.9*l/nn)*(1.4-u)-(nrm(np.array([p[-1][0]-c[0], 0, p[-1][2]-c[2]+1e-3]))*tuck*sm(.6, 1, u)*.5)); p.append(p[-1]+t*l/nn)
        ax = [np.array(x) for x in p]; P = []
        for j, x in enumerate(ax):
            u = j/nn; s = u*l; y = x+(e*sin(s*wave[1])*wave[0]+(e*cos(s*curl[1]+a)+f*sin(s*curl[1]+a))*curl[0])*sm(0, .3, u); rr = np.linalg.norm(y); dd = y/rr
            if rr < U(dd)*1.09: y = dd*U(dd)*1.09
            P.append(y)
        mid = c+d*.2; lock(P, w*(1+J(.1)), h, tone=.04*(i % 2), side=lambda s, p, o=o: p-o*.5-np.array([0, 0, 0]), tip=2.8, root=.5, shine=.0, groove=.12)
    ring(c+d*.02, d, band, .075, col)
def bun(c, r, n=6, tw=2.4, up_=(0, 1, 0), col=1, base=True, tieR=.62):
    c = np.array(c, float); ax = nrm(np.array(up_, float)); e = nrm(np.cross(ax, [.2, .1, 1])); f = np.cross(ax, e)
    ball(c, r*.86, 0, tone=-.35)
    for k in range(n):
        P = []
        for j in range(13): u = j/12; pol = 2.25*(1-u)+.16*u; a = k/n*2*pi+tw*u; P.append(c+(ax*cos(pol)+(e*cos(a)+f*sin(a))*sin(pol))*r*.9)
        lock(P, r*.5, r*.24, tone=.035*(k % 2), side=lambda s, p: c, tip=5, root=.8, shine=0)
    if tieR: ring(c-ax*r*.78, ax, r*tieR, r*.17, col)
def braid(P, A, w=None, per=.5, taper=.45, tuft=.3, col=1):
    """three strands that go over and under each other along a path"""
    P = np.array(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; tot = L[-1]; n = int(tot/per*7); S = np.linspace(0, tot, n); Q = np.stack([np.interp(S, L, P[:, k]) for k in range(3)], 1); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    fr = []
    for q, t in zip(Q, T): o = nrm(q-center(q)); N = nrm(o-t*o.dot(t)); fr.append((N, np.cross(t, N)))
    for k in range(3):
        pp = []
        for i in range(n): a = S[i]/per*pi*1.333+k*2*pi/3; z = 1-taper*(S[i]/tot); pp.append(Q[i]+fr[i][1]*A*z*sin(a)+fr[i][0]*A*z*.55*sin(2*a))
        lock(pp, (w or A*.78), A*.62, tone=.03*k, side=lambda s, p, Q=Q, fr=fr, n=n: (lambda i: Q[i]-fr[i][0]*A*1.6)(min(n-1, int(round(s*(n-1))))), tip=14, root=.8, shine=0, m=5)
    e, t = Q[-1], T[-1]
    if tuft: ring(e, t, A*.42, A*.26, col)
    if tuft:
        for i in range(5): a = i*2*pi/5; N, B = fr[-1]; o = N*cos(a)+B*sin(a); lock([e+o*A*.15, e+t*tuft*.35+o*A*.5, e+t*tuft*.7+o*A*.5, e+t*tuft*1.05+o*A*.12], A*.42, A*.4, side=lambda s, p, o=o: p-o, tip=2, shine=0, m=5)
def swirl(c, nn, r, turns=1.5, w=.45, tone=0, flip=1, h=.55):
    """one round curl, like a snail"""
    c, nn = np.array(c, float), nrm(np.array(nn, float)); e = nrm(np.cross(nn, [.1, 1, .25])); f = np.cross(nn, e)*flip; P = []
    a0 = J(pi)
    for j in range(12): u = j/11; q = r*(1-.8*u); a = a0+turns*2*pi*u; P.append(c+(e*cos(a)+f*sin(a))*q+nn*r*(.05+.55*u))
    lock(P, r*w, r*h, tone=tone, side=lambda s, p: p-nn-(p-c)*.35, tip=6, root=.6, shine=0, m=5)
line = lambda a: 40-30*sm(35, 80, abs(a))-46*sm(85, 165, abs(a))  # where curls begin
def curls(n, r, off, ok, big=.0):
    for i in range(n):
        y = 1-2*(i+.5)/n; q = math.sqrt(1-y*y); a = i*2.39996; d = np.array([sin(a)*q, y, cos(a)*q])
        if ok(d, math.degrees(math.atan2(d[0], d[2])), math.degrees(math.asin(d[1]))): a, h = math.degrees(math.atan2(d[0], d[2])), math.degrees(math.asin(d[1])); e = sm(-2, 26, h-line(a)); swirl(d*(U(d)*(1+.05+(off-.05)*e)+big*e*max(0, .3+d[1])), nrm(d+np.array([0, .1, 0])), r*(.62+.38*e)*(1+J(.16)), tone=J(.05), flip=1 if i % 2 else -1)
def spikes(L, spec, w=.2, h=.17):
    for a, hh, l, ta, th in spec: o = D(a, hh); t = D(ta, th); b = o*U(o); P = [b*.97, b*1.06+t*l*.25, b*1.05+t*l*.6, b*1.02+t*l]; P = [np.array(p)+np.array([0, .0, 0]) for p in P]; Q = [P[0]*(1-u)**3+P[1]*3*u*(1-u)**2+P[2]*3*u*u*(1-u)+P[3]*u**3 for u in np.linspace(0, 1, 8)]; lock(Q, w, h, tone=J(.05), side=lambda s, p, o=o: p-o, tip=1.9, root=.95, shine=.4)

def shell(off, ok, tone=-.4, n=22):
    """a dark layer right on the head under curls, only where hair grows"""
    b = len(M['P']); g = {}
    for i in range(n+1):
        for j in range(2*n): d = np.array([sin(i/n*pi)*sin(j/n*pi), cos(i/n*pi), sin(i/n*pi)*cos(j/n*pi)]); d = nrm(d); a, h = math.degrees(math.atan2(d[0], d[2])), math.degrees(math.asin(max(-1, min(1, d[1])))); g[i, j] = ok(d, a, h); q = d*U(d); M['P'].append(q*(1+(off(d) if callable(off) else off))); M['N'].append(d); M['T'].append(np.array([0, -1., 0])); M['S'].append(1+tone); M['G'].append(.3); M['K'].append(0)
    for i in range(n):
        for j in range(2*n):
            k = (j+1) % (2*n); c = [(i, j), (i+1, j), (i+1, k), (i, k)]
            if all(g[x] for x in c): o = [b+x*2*n+y for x, y in c]; M['F'] += [(o[0], o[1], o[2]), (o[0], o[2], o[3])]
# ---- the pieces. Which pieces make a hairstyle stands in hair.js ----
hair_ok = lambda a, h, d=0: h > 46-34*sm(35, 80, abs(a))-46*sm(85, 165, abs(a))+d
HIGH, MID, LOW = D(180, 62), D(180, 28), D(180, -4)
def pig(s): return D(s*112, 24)
def pigs(L=1.35, **k): [tail(pig(s), (s*1., .35, -.25), L, n=7, w=.17, h=.15, r=.17, band=.17, **k) for s in (-1, 1)]
def two_up(tie):
    """a part down the middle, from the forehead to the neck, and each half combed to its own side"""
    hl = lambda a: 48-34*sm(35, 80, abs(a))-46*sm(85, 165, abs(a))
    for s in (-1, 1):
        t = tie(s)
        for i in range(17): u = i/16; ph = rad(50+(180+36-50)*u); d = nrm(np.array([s*.035, sin(ph), cos(ph)])); lock(over(d, t, (.01, .1, .06)), .15, .075, tone=.035*(i % 2), tip=9, root=.8, shine=1.1)
        for i in range(14): a = s*(4+172*i/13); lock(over(D(a, hl(a)), t, (0., .085, .06)), .15, .07, tone=.03*(i % 2), tip=9, root=.75, shine=1.1)
def b_long(): back(1.75, tuck=.25, front=-.1)
def b_wavy(): back(1.7, n=12, w=.28, h=.15, wave=(.13, 5.2), out=.35, off=(.06, .16, .13), tip=3.4)
def b_bob(): back(.8, w=.27, h=.16, tuck=1.7, off=(.05, .16, .14), out=.25, tip=6)
def b_blunt(): back(.82, w=.27, h=.12, tuck=.12, blunt=.8, tip=12)
def b_flip(): back(.86, w=.26, h=.14, tuck=-1.5, out=-.1, off=(.05, .15, .11), tip=3)
def b_inv(): back(.42, w=.26, h=.14, tuck=.6, front=.75, off=(.05, .16, .12), tip=5)
def b_short(): cropped()
def b_messy(): cropped(n=14, w=.24, h=.13, off=(.06, .13, .06), flick=.13, lo=-10)
def b_sleek(): back(.72, w=.27, h=.12, x=.4, tuck=.7, off=(.045, .1, .07), tip=7)
def b_sweepb(): back(.8, w=.27, h=.15, x=.4, tuck=1.3, off=(.05, .15, .13), tip=5)
def b_ring(): [back(1.45, n=12-ly, a0=60, w=.125, h=.14, curl=(.115, 8.5), layers=1, off=(.06+.05*ly, .15+.05*ly, .12+.05*ly), tip=7) for ly in (0, 1)]
def b_locs(): [back(l, n=17-ly, a0=54, w=.085, h=.13, layers=1, off=(.05+.045*ly, .1+.05*ly, .08+.05*ly), tip=16, tuck=.1, wave=(.018, 9)) for ly, l in ((0, 1.25), (1, 1.05))]
def f_full(): fringe()
def f_side(): sweep()
def f_curtain(): curtain()
def f_long(): curtain(n=4, L=.95, tuck=.5)
def f_wisps(): wisps()
def f_crop(): fringe(n=8, y=33, spread=50, w=.13, h=.1, ragged=5, tip=2.6, off=(.05, .12, .1))
def f_quiff():
    for i in range(7): u = i/6*2-1; o = over(D(u*46-10, 47), D(u*70+30, 74), (.02, .3-.07*abs(u), .12), 10); lock(o, .19, .17, tone=.03*(i % 2), tip=3.4, root=.8)
    for i in range(6): u = i/5*2-1; lock(over(D(u*70+20, 66), D(180-u*50, 58), (.12, .17, .07)), .22, .12, tone=.03*(i % 2), tip=4)
def f_messy():
    for i in range(9): u = i/8*2-1; lock(over(D(20+u*35, 72), D(u*58-6+J(4), 27+J(5)-6*abs(u)), (.08, .22, .14+J(.03))), .16, .13, tone=.04*(i % 2), tip=2.3)
    for a, h in ((-50, 60), (60, 58), (150, 60), (-140, 62), (0, 84)): lock(over(D(a, 84), D(a+20, h-18), (.1, .2, .2)), .19, .13, tone=.03, tip=2.2)
def f_spiky():
    S = [(-34, 50, .5, -30, 40), (-12, 52, .56, -6, 48), (12, 52, .55, 18, 48), (34, 50, .5, 40, 40)]+[(a, 66, .6, a*1.05, 62) for a in (-60, -25, 8, 42, 76)]+[(a, 72, .62, a, 66) for a in (110, 160, -160, -110)]+[(0, 88, .62, 0, 86)]+[(a, 40, .42, a, 26) for a in (82, 112, 140, 170, -168, -138, -110, -82)]
    spikes(.5, S, .23, .19)
def f_mohawk():
    S = [(0, 50, .55, 0, 52), (0, 62, .68, 0, 64), (0, 74, .76, 0, 78), (0, 86, .78, 180, 86), (180, 76, .74, 180, 72), (180, 62, .66, 180, 56), (180, 46, .56, 180, 38), (180, 30, .44, 180, 18)]
    [spikes(1, [(a+dx*8, h, l*(1-.12*abs(dx)), ta+dx*14, th)], .17, .2) for a, h, l, ta, th in S for dx in (-1, 0, 1)]
def f_fade():
    for ly in range(2):
        for i in range(8): u = i/7*2-1; lock(over(D(180+u*30, 60), D(u*44, 45+J(3)-6*abs(u)), (.05+.04*ly, .14+.05*ly, .09+.04*ly)), .15, .12, tone=.04*((i+ly) % 2), tip=3)
def f_cut(): sweep(x=.5, y=16, n=8, w=.19, h=.13, vol=.24, to=84, low=-12)
def c_short(): grown(.05, .14); curls(170, .19, .07, lambda d, a, h: h > line(a), .12); curls(150, .12, .03, lambda d, a, h: line(a)-3 < h < line(a)+9)
def c_top(): curls(150, .16, .09, lambda d, a, h: h > 34 and abs(a) < 75, .05)
def c_afro():
    grown(.2, .22); curls(250, .215, .24, lambda d, a, h: h > line(a), .2); curls(170, .125, .03, lambda d, a, h: line(a)-3 < h < line(a)+10)
def grown(o, b): shell(lambda d: (lambda e: .015+(o+b*max(0, .3+d[1]))*e)(sm(-2, 26, math.degrees(math.asin(max(-1, min(1, d[1]))))-line(math.degrees(math.atan2(d[0], d[2]))))), lambda d, a, h: h > line(a)-1, n=30)
def f_edge(): curls(60, .085, .04, lambda d, a, h: abs(a) < 80 and abs(h-(48-34*sm(35, 80, abs(a)))) < 7)
def f_tuft():
    for i, (a, l) in enumerate(((0, .5), (28, .42), (-28, .42), (60, .34), (-60, .34))): t = nrm(np.array([sin(rad(a)), .9, .35])); o = D(0, 76); b = o*U(o)*.97; P = [b+t*l*u+np.array([sin(rad(a))*.12, -.25*u, .34*u])*u*l*1.6 for u in np.linspace(0, 1, 9)]; lock(P, .13, .11, tone=.04*(i % 2), side=lambda s, p: p-np.array([0, .7, .7]), tip=2.1, root=.7, shine=.3)
def t_puffs():
    for s in (-1, 1):
        c = np.array([s*.95, .82, -.12]); ball(c, .43, 0, tone=-.4); ring(c*.8, (s*1., .8, 0), .2, .075, 1)
        for i in range(46): y = 1-2*(i+.5)/46; q = math.sqrt(1-y*y); a = i*2.39996; d = np.array([sin(a)*q, y, cos(a)*q]); swirl(c+d*.42, d, .19*(1+J(.12)), tone=J(.05), flip=1 if i % 2 else -1)
def t_low(): tail(LOW, (0, -.1, -1), 1.25, tuck=.4)
def t_lowbun(): bun(LOW*1.3, .34, up_=(0, .1, -1))
def t_lowpuffs():
    for s in (-1, 1):
        c = np.array([s*.95, -.42, -.42]); ball(c, .36, 0, tone=-.4)
        for i in range(34): y = 1-2*(i+.5)/34; q = math.sqrt(1-y*y); a = i*2.39996; d = np.array([sin(a)*q, y, cos(a)*q]); swirl(c+d*.35, d, .19*(1+J(.12)), tone=J(.05), flip=1 if i % 2 else -1)
def u_mid(): up(MID)
def u_low(): up(LOW)
def u_high(): up(HIGH)
def u_two(): two_up(pig)
def u_side(): up(D(118, 16))
def t_mid(): tail(MID, (0, .35, -1), 1.55, tuck=.3)
def t_high(): tail(HIGH, (0, .9, -.75), 1.95, n=10, w=.22, tuck=-.3)
def t_side(): tail(D(118, 16), (1, .25, -.2), 1.5, wave=(.08, 5))
def t_pigs(): pigs(tuck=-.35)
def t_bub():
    for s in (-1, 1):
        c = pig(s)*U(pig(s))*1.12
        for i in range(4): q = c+np.array([s*(.16+.07*i), -.05-.4*i, -.03]); r = .27-.025*i; ball(q, r*.93, 0, tone=-.3); [lock([q+(np.array([cos(a)*sin(t), cos(t), sin(a)*sin(t)]))*r for t in np.linspace(.12, pi-.12, 8)], r*.62, r*.26, tone=.04*(k % 2), side=lambda s_, p, q=q: q, tip=30, root=.7, shine=0, m=5) for k in range(6) for a in (k*pi/3,)]; ring(q+np.array([0, r*.95, 0]), (s*.12, 1, 0), .1, .055, 1+i % 2)
def t_braids(): [braid(fall(over(pig(s), D(s*110, 2), (.12, .16, .2), 4), 1.45, g=6), .15) for s in (-1, 1)]
def t_braid1(): braid(fall(over(MID, D(180, 5), (.12, .16, .2), 4), 1.6, g=6), .19)
def t_sideb(): braid(fall(over(D(118, 14), D(88, -14), (.1, .16, .24), 5), 1.25, g=6), .18)
def t_half(): up(D(180, 58), n=11, w=.2, only=lambda a: abs(a) < 118, line=lambda a: 50-36*sm(35, 95, abs(a))); bun(D(180, 58)*1.24, .27, up_=(0, .8, -.6))
def t_bun(): bun(D(180, 64)*1.28, .44, up_=(0, .88, -.5))
def t_space(): [bun(D(s*62+s*28, 52)*1.3, .37, up_=(s*.6, .8, 0)) for s in (-1, 1)]
def u_space(): two_up(lambda s: D(s*90, 52))
def t_updo(): c = D(180, 48)*1.2; [swirl(c+np.array([x, y, z]), (x*1.4, y+.5, -.8), .27, turns=1.3, w=.55, h=.7, tone=.03*(i % 2)) for i, (x, y, z) in enumerate(((0, .2, .0), (-.3, .08, .03), (.3, .08, .03), (-.17, -.2, -.02), (.17, -.2, -.02), (0, -.02, -.12), (-.38, .3, .14), (.38, .3, .14)))]; ball(c, .36, 0, tone=-.35)
def t_crown(): P = [D(a, 40+8*cos(rad(a)))*U(D(a, 40+8*cos(rad(a))))*1.12 for a in np.linspace(-180, 180, 60)]; braid(P, .15, per=.42, taper=0, tuft=0, col=0)
PARTS = {k: v for k, v in list(globals().items()) if k[:2] in ('b_', 'f_', 'c_', 'u_', 't_') and callable(v)}
RAYS = [Vector((math.sqrt(1-a*a)*cos(b), a, math.sqrt(1-a*a)*sin(b))) for a, b in (((1-2*(i+.5)/48), i*2.399963) for i in range(48))]
def make(name, fn):
    start(); fn(); P, N, T, S, G, K = (np.array(M[k], float) for k in 'PNTSGK'); F = np.array(M['F'])
    hv = []; hf = []; n = 16  # the head itself also stands in the light
    for i in range(n+1):
        for j in range(2*n): d = np.array([sin(i/n*pi)*sin(j/n*pi), cos(i/n*pi), sin(i/n*pi)*cos(j/n*pi)]); hv.append(d*U(nrm(d))*.99)
    for i in range(n):
        for j in range(2*n): k = (j+1) % (2*n); hf.append((i*2*n+j, (i+1)*2*n+j, (i+1)*2*n+k, i*2*n+k))
    b = len(hv); tree = BVHTree.FromPolygons([Vector(v) for v in hv]+[Vector(p) for p in P], hf+[tuple(int(x)+b for x in f) for f in F]); ao = np.zeros(len(P))
    for i, (p, q) in enumerate(zip(P, N)):
        q = Vector(nrm(q)); v = Vector(p)+q*.035; s = w = 0.
        for r in RAYS:
            k = r.dot(q)
            if k > .08: h = tree.ray_cast(v, r, .6); k *= 1.3 if r.y > 0 else .7; w += k; s += k*(1 if h[0] is None else min(1, h[3]/.6)**.7)
        ao[i] = s/w if w else 1
    S = np.clip(S*(.5+.5*np.clip(ao*1.15, 0, 1)), 0, 1.5); N /= np.linalg.norm(N, axis=1)[:, None]+1e-9
    A, B, C = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; ok = np.linalg.norm(np.cross(B-A, C-A), axis=1) > 1e-7; F = F[ok]; good = (np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]])*(N[F].sum(1))).sum(1); flip = (good < 0).mean()
    raw = P.__mul__(8000).round().astype('<i2').tobytes()+F.astype('<u2').tobytes()+(N*127).round().astype('i1').tobytes()+(T*127).round().astype('i1').tobytes()+(S/1.5*255).round().astype('u1').tobytes()+(np.clip(G, 0, 1)*255).round().astype('u1').tobytes()+K.astype('u1').tobytes()
    print(f'{name:9} {len(P):6} points {len(F):6} faces  low {P[:, 1].min():.2f} high {P[:, 1].max():.2f} wide {np.abs(P[:, 0]).max():.2f}  turned {flip:.2f}', flush=True); return {'n': len(P), 'i': int(F.size), 'd': base64.b64encode(raw).decode()}
if __name__ == '__main__':
    only = sys.argv[1].split(',') if len(sys.argv) > 1 else None; old = json.load(open(OUT))['parts'] if os.path.exists(OUT) else {}; todo = [k for k in PARTS if not only or k in only]
    from multiprocessing import Pool
    with Pool(3) as pool: res = pool.starmap(make, [(k, PARTS[k]) for k in todo])
    old = {k: v for k, v in old.items() if k in PARTS}; old.update(zip(todo, res)); json.dump({'parts': old}, open(OUT, 'w'), separators=(',', ':')); print(os.path.getsize(OUT)//1024, 'KB')
