# The furniture of the houses and shops, modelled in Blender (pip install bpy numpy), with the soft light in every corner worked out and saved per point.
#   python makers/blend/furni.py [only,these]  ->  island-game/furni.json
# x is right, y is up, z is to the front, in the game's meters. A color is '#rrggbb', or 'c' for the color the player picks: 'c+.2' lighter, 'c-.2' darker.
import base64, json, math, os, sys
import bpy, bmesh, numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree
pi, cos, sin = math.pi, math.cos, math.sin
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '../../island-game/furni.json')
WOOD, WOOD2, WHITE, GOLD, STEEL = '#b9783f', '#8f5529', '#fff4e4', '#ffc52e', '#c9d3e2'
P = []  # the pieces of the item that is being made: (object, color, material, glow)

def put(o, c, t=0, at=(0, 0, 0), rot=(0, 0, 0), smooth=None, glow=0, sub=0, sc=(1, 1, 1)):
    if sub: m = o.modifiers.new('s', 'SUBSURF'); m.levels = sub
    o.matrix_world = Matrix.Translation(at) @ Euler(rot, 'YXZ').to_matrix().to_4x4() @ Matrix.Diagonal((*sc, 1))
    for f in o.data.polygons if o.type == 'MESH' else []: f.use_smooth = True
    if smooth != 0 and o.type == 'MESH': m = o.modifiers.new('n', 'WEIGHTED_NORMAL'); m.keep_sharp = False
    P.append((o, c, t, glow)); return o
def obj(d): o = bpy.data.objects.new('o', d); bpy.context.collection.objects.link(o); return o
def mesh(v, f): m = bpy.data.meshes.new('m'); m.from_pydata([tuple(map(float, q)) for q in v], [], f); m.update(); return obj(m)

def box(x, y, z, w, h, d, c, r=.06, t=0, puff=0, cut=.42, seg=3, rot=(0, 0, 0), glow=0, fn=None):
    """a block with round edges; y is its bottom. puff: how far soft sides swell. fn moves its points"""
    r = min(r, w/2-1e-3, h/2-1e-3, d/2-1e-3); ax = []
    for s in (w, h, d):
        a = s/2-r; e = [a+r*sin(q*pi/2/seg) for q in range(1, seg+1)]; n = max(1, round(2*a/cut)); ax.append([-q for q in e[::-1]]+[a*(2*q/n-1) for q in range(n+1)]+e)
    V, F, ids = [], [], {}
    def vid(i, j, k):
        if (i, j, k) not in ids:
            p = np.array([ax[0][i], ax[1][j], ax[2][k]]); H = np.array([w, h, d])/2; q = np.clip(p, -(H-r), H-r); u = p-q; n = np.linalg.norm(u); p = q+u/n*r
            if puff: b = [1-abs(p[a]/H[a])**3 for a in range(3)]; p = p+np.array([np.sign(p[a])*b[(a+1) % 3]*b[(a+2) % 3]*(abs(p[a]) > H[a]-r-1e-6) for a in range(3)])*puff
            if fn: p = np.array(fn(*p))
            ids[i, j, k] = len(V); V.append(p)
        return ids[i, j, k]
    for a in range(3):
        b, e = (a+1) % 3, (a+2) % 3
        for s in (0, len(ax[a])-1):
            for i in range(len(ax[b])-1):
                for j in range(len(ax[e])-1):
                    q = []
                    for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)): k = [0, 0, 0]; k[a] = s; k[b] = i+di; k[e] = j+dj; q.append(vid(*k))
                    F.append(q if s else q[::-1])
    return put(mesh(V, F), c, t, (x, y+h/2, z), rot, glow=glow, smooth=0 if puff or fn else None)
def turn(x, y, z, pts, c, t=0, seg=18, rot=(0, 0, 0), sc=(1, 1, 1), glow=0, sub=0):
    """a round thing, turned on a lathe: pts are (radius, height) from the bottom up"""
    V = [(p[0]*cos(a), p[1], p[0]*sin(a)) for p in pts for a in [q/seg*2*pi for q in range(seg)]]; F = [(i*seg+j, (i+1)*seg+j, (i+1)*seg+(j+1) % seg, i*seg+(j+1) % seg) for i in range(len(pts)-1) for j in range(seg)]
    o = mesh(V, F); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-4); b.to_mesh(o.data); b.free(); return put(o, c, t, (x, y, z), rot, glow=glow, sc=sc, sub=sub, smooth=0)
def plate(pts, d, c, at, bev=.04, t=0, rot=(0, 0, 0), res=5, glow=0, hole=None, bres=2):
    """a flat board with a soft edge, cut along a curve. pts: (x, y) or (x, y, 'v') for a corner"""
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = max(0, d/2-bev); cu.bevel_depth = bev; cu.bevel_resolution = bres; cu.offset = -bev; cu.resolution_u = res
    for L in [pts]+(hole or []):
        s = cu.splines.new('BEZIER'); s.bezier_points.add(len(L)-1); s.use_cyclic_u = True
        for q, p in zip(s.bezier_points, L): q.co = (p[0], p[1], 0); q.handle_left_type = q.handle_right_type = 'VECTOR' if len(p) > 2 else 'AUTO'
    return put(obj(cu), c, t, at, rot, glow=glow)
def tube(pts, r, c, t=0, at=(0, 0, 0), close=False, bres=2, res=5):
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = bres; cu.use_fill_caps = True; cu.resolution_u = res; s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1); s.use_cyclic_u = close
    for q, p in zip(s.bezier_points, pts): q.co = p; q.handle_left_type = q.handle_right_type = 'AUTO'
    return put(obj(cu), c, t, at)
def ball(x, y, z, r, c, sc=(1, 1, 1), t=0, seg=14, glow=0): return turn(x, y, z, [(r*sin(q/8*pi), -r*cos(q/8*pi)) for q in range(9)], c, t, seg, sc=sc, glow=glow)
HEART = lambda s: [(0, -s, 'v'), (-s*.95, .12*s), (-s*.52, .82*s), (0, .42*s, 'v'), (s*.52, .82*s), (s*.95, .12*s)]
heart = lambda x, y, z, s, c, d=.06, t=0, rot=(0, 0, 0): plate(HEART(s), d, c, (x, y, z), min(.03, d*.45), t, rot, 4)
def pillow(x, y, z, w, h, d, c, rot=(0, 0, 0), t=3, n=8):
    """a stuffed pillow with four little corners"""
    V, F = [], []; g = lambda u: 1-abs(u)**2.6
    for s in (1, -1):
        for i in range(n+1):
            for j in range(n+1): u, v = (sin((q/n*2-1)*pi/2) for q in (i, j)); k = 1-.09*(g(u)*abs(v)**4+g(v)*abs(u)**4); V.append((u*w/2*(1-.1*g(v)*abs(u)**3), v*h/2*(1-.1*g(u)*abs(v)**3), s*(d/2*(g(u)*g(v))**.55+.004)*k))
    m = (n+1)**2
    for i in range(n):
        for j in range(n): q = [i*(n+1)+j, (i+1)*(n+1)+j, (i+1)*(n+1)+j+1, i*(n+1)+j+1]; F += [q, [m+k for k in q[::-1]]]
    o = mesh(V, F); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.009); b.to_mesh(o.data); b.free(); return put(o, c, t, (x, y, z), rot, smooth=0)
bun = lambda x, z, c=WOOD2, h=.16, r=.1: turn(x, 0, z, [(0, 0), (r*.62, 0), (r, h*.35), (r*.95, h*.7), (r*.6, h), (0, h)], c, 1, 12)
knob = lambda x, y, z, c=GOLD, r=.055: ball(x, y, z, r, c, t=11, seg=10)
def door(x, y, z, w, h, c, c2, t=0, d=.07):
    """a cupboard door with a raised frame"""
    box(x, y, z, w, h, d, c, .03, t); k = min(.11, w*.16); box(x, y+k, z+d*.42, w-2*k, h-2*k, .03, c2, .014, t, seg=2)
def cloud(w, h, n, top, y0=0):
    """the outline of a board whose top edge is n soft bumps, the middle one highest"""
    L = [(-w/2, y0, 'v'), (-w/2, h*.86)]
    for i in range(n): a, b = (q/n*2-1 for q in (i, i+1)); m = (a+b)/2; L += [(m*w/2, h+top*(1-m*m))]+([(b*w/2, h*.93+top*(1-b*b)*.86, 'v')] if i < n-1 else [])
    return (L+[(w/2, h*.86), (w/2, y0, 'v')])[::-1]

def seat(w, two, arm=.46):
    a = w/2-arm/2; box(0, .13, 0, w-.12, .34, 1.14, 'c-.16', .09, 3)
    for s in (-1, 1):
        box(s*a, .14, .05, arm*.82, .74, 1.2, 'c+.03', .13, 3, .03); turn(s*a, .86, .62, [(0, 0), (.17, .0), (.235, .04), (.24, .12), (.235, 1.08), (.17, 1.13), (0, 1.13)], 'c+.08', 3, 18, (-pi/2, 0, 0)); plate([(.13*cos(q/8*2*pi), .13*sin(q/8*2*pi)) for q in range(8)], .04, 'c-.12', (s*a, .86, .635), .015, 3)
        for z in (-.42, .46): bun(s*(a-.02), z)
    i = w-2*arm+.1; box(0, .36, -.42, w-arm*.7, 1.02, .4, 'c-.02', .17, 3, .03)
    for s in (-.5, .5) if two else (0,): q = i/2 if two else i; box(s*q, .44, .14, q-.015, .32, .98, 'c+.12', .13, 3, .05, .22); box(s*q, .7, -.27, q-.03, .74, .34, 'c+.07', .15, 3, .07, .22, rot=(-.12, 0, 0))
def sofa(): seat(3.3, 1); pillow(-.95, 1.0, .09, .62, .62, .3, GOLD, (-.3, .25, .2)); heart(.98, 1.02, .1, .33, WHITE, .2, 3, (-.3, -.2, -.12))
def armchair(): seat(1.72, 0, .42); pillow(0, .98, .09, .5, .5, .26, WHITE, (-.3, 0, .78))
def chair():
    box(0, .62, .02, .92, .13, .86, 'c', .06, 1); box(0, .72, .03, .8, .12, .74, 'c+.3', .055, 3, .035, .2); plate(cloud(.94, .62, 3, .12), .1, 'c', (0, 1.0, -.38), .04, 1); heart(0, 1.36, -.33, .12, WHITE, .04)
    for x in (-.36, .36): turn(x, 0, .34, [(0, 0), (.045, 0), (.05, .1), (.075, .42), (.055, .5), (.07, .56), (.06, .64), (0, .64)], 'c-.12', 1, 10); turn(x, 0, -.37, [(0, 0), (.045, 0), (.065, .4), (.055, 1.12), (0, 1.12)], 'c-.12', 1, 10)
def stool(): turn(0, .73, 0, [(0, 0), (.38, 0), (.45, .05), (.46, .12), (.41, .2), (.25, .245), (0, .25)], 'c+.06', 3, 24); ball(0, .98, 0, .045, 'c-.12', (1, .5, 1), 3, 10); turn(0, .69, 0, [(.34, 0), (.42, .02), (.42, .07), (.34, .09)], GOLD, 11, 24); turn(0, 0, 0, [(0, 0), (.33, 0), (.33, .04), (.12, .1), (.065, .2), (.065, .7), (0, .7)], STEEL, 11, 18)
def beanbag():
    turn(0, 0, 0, [(0, .02), (.55, .0), (.78, .1), (.88, .28), (.82, .48), (.66, .66), (.5, .84), (.34, 1.0), (.15, 1.1), (0, 1.12)], 'c', 3, 24, sub=1); o = P[-1][0]
    for v in o.data.vertices: x, y, z = v.co; k = max(0, min(1, (y-.4)/.7)); dent = max(0, 1-math.hypot(x*.9, z-.3)/.6)*(y > .2); v.co = (x*(1+.025*sin(5*math.atan2(z, x))), y-.3*dent**.8, z-.26*k)
    ball(0, 1.12, -.27, .075, 'c-.18', t=3)
def quilt(w, l, h, c, z, y, cut=.17, wave=.05, t=3):
    """a thick blanket that hangs over the sides of the bed"""
    def f(x, yy, zz): e = max(0, abs(x)/(w/2)-.86)/.14; dr = max(0, zz/(l/2)-.9)/.1; q = .028*abs(sin(x*pi/.5))*abs(sin(zz*pi/.5)) if yy > 0 else 0; return (x*(1+.012*sin(zz*7)*e), yy+q-.02*e-(.05*sin(zz*5.2)*e if yy < 0 else 0), zz)
    return box(0, y, z, w, h, l, c, .13, t, wave, cut, fn=f)
def bed():
    box(0, .16, 0, 2.12, .3, 3.3, WOOD, .07, 1); plate(cloud(2.34, 1.42, 5, .34), .2, WOOD, (0, .1, -1.68), .07, 1, res=6); plate(cloud(1.92, .9, 5, .28, .2), .1, 'c+.25', (0, .42, -1.62), .04, 3, res=6); heart(0, 1.42, -1.55, .2, WHITE, .07)
    plate(cloud(2.34, .7, 3, .12), .18, WOOD, (0, .1, 1.7), .065, 1, res=6)
    for x in (-1.12, 1.12):
        for z, h in ((-1.68, 1.5), (1.7, .8)): turn(x, 0, z, [(0, 0), (.09, 0), (.11, .06), (.1, h-.08), (.13, h-.03), (.1, h+.02), (0, h+.02)], WOOD2, 1, 12); ball(x, h+.12, z, .125, GOLD, t=11)
    box(0, .44, 0, 1.98, .4, 3.16, WHITE, .14, 3, .02); quilt(2.2, 2.2, .46, 'c', .5, .52); box(0, .86, -.58, 2.16, .16, .46, 'c+.5', .075, 3, .02, .2)
    for x in (-.5, .5): pillow(x, 1.0, -1.18, .92, .62, .34, WHITE, (-.95, 0, x*.1))
def bunk():
    for i, y in enumerate((0, 1.7)): box(0, .3+y, 0, 2, .2, 3.2, WOOD, .06, 1); box(0, .44+y, 0, 1.8, .28, 3, WHITE, .11, 3, .02); quilt(1.94, 2, .34, 'c' if i else GOLD, .5, .53+y); box(0, .78+y, -.5, 1.92, .12, .38, 'c+.5' if i else '#fff0b8', .055, 3, .02, .2); pillow(0, .88+y, -1.12, 1.1, .56, .3, WHITE, (-1.1, 0, 0))
    for x in (-1, 1):
        for z in (-1.6, 1.6): turn(x, 0, z, [(0, 0), (.1, 0), (.11, .05), (.09, .12), (.09, 2.92), (.12, 2.96), (.08, 3.02), (0, 3.02)], WOOD2, 1, 12); ball(x, 3.1, z, .11, GOLD, t=11)
        if x > 0: box(x, 2.52, -.5, .09, .12, 2.1, WOOD, .04, 1)
    for z in (-1.6, 1.6): [box(0, y, z, 1.96, .5, .1, WOOD, .045, 1) for y in (.3, 2.1)]
    for z in (.62, 1.38): turn(1.12, .1, z, [(0, 0), (.05, 0), (.05, 2.3), (0, 2.34)], WHITE, 11, 10)
    for i in range(5): turn(1.12, .5+i*.42, .62, [(.04, 0), (.04, .76)], WHITE, 11, 10, (pi/2, 0, 0))
def table():
    box(0, .95, 0, 2.8, .17, 1.56, 'c+.12', .08, 1); box(0, .8, 0, 2.4, .18, 1.2, 'c-.06', .04, 1); box(0, 1.105, 0, .74, .03, 1.62, WHITE, .013, 3, cut=.3, seg=1); [box(0, 1.108, s*.71, .74, .034, .07, GOLD, .012, 3, seg=1) for s in (-1, 1)]
    for x in (-1.12, 1.12):
        for z in (-.52, .52): turn(x, 0, z, [(0, 0), (.06, 0), (.085, .05), (.06, .12), (.075, .34), (.115, .5), (.075, .64), (.1, .7), (.1, .86), (0, .86)], 'c-.1', 1, 12)
    turn(0, 1.13, 0, [(0, .01), (.2, 0), (.24, .02), (.4, .2), (.44, .24), (.4, .25), (.24, .08), (0, .06)], '#3fb6d6', 11, 22)
    for x, y, z, r, c in ((-.17, 1.36, .08, .15, '#f0433a'), (.16, 1.36, .1, .15, '#ffb01f'), (0, 1.37, -.15, .15, '#58b947'), (.02, 1.53, .02, .14, '#f0433a')): ball(x, y, z, r, c, t=11); tube([(x, y+r*.9, z), (x+.02, y+r*1.3, z)], .012, WOOD2, bres=1, res=1)
    turn(.95, 1.115, .25, [(0, 0), (.09, 0), (.11, .03), (.12, .26), (.105, .26), (.095, .05), (0, .04)], '#ff6f9f', 11, 16); tube([(1.06, 1.33, .25), (1.17, 1.3, .25), (1.16, 1.2, .25), (1.06, 1.17, .25)], .018, '#ff6f9f', 11)
def drawers(x, w, z, ys, h, c, r=.055):
    for y in ys: box(x, y, z, w, h, .08, c, .035); box(x, y+.05, z+.035, w-.1, h-.1, .03, c, .014, seg=2); [knob(x+s, y+h/2, z+.09, r=r) for s in ((-w*.24, w*.24) if w > 1 else (0,))]
def desk():
    box(0, 1.0, 0, 2.4, .13, 1.16, 'c+.1', .06, 1); box(-.8, .1, 0, .62, .9, .98, 'c-.05', .05, 1); drawers(-.8, .52, .5, (.17, .58), .36, 'c+.22'); [bun(x, z, 'c-.2', .12, .08) for x in (-1.0, -.6) for z in (-.38, .38)]
    for z in (-.42, .42): turn(1.04, 0, z, [(0, 0), (.05, 0), (.08, .3), (.06, .84), (.09, .9), (.09, 1.0), (0, 1.0)], 'c-.12', 1, 10)
    box(.95, .62, 0, .08, .3, .8, 'c-.05', .03, 1); turn(.1, 1.12, -.25, [(0, 0), (.24, 0), (.26, .03), (.06, .06), (.045, .2), (0, .24)], WHITE, 11, 18); box(.1, 1.32, -.25, 1.34, .84, .12, WHITE, .06, 11); box(.1, 1.4, -.19, 1.18, .66, .03, '#59cdeb', .012, glow=1, seg=1); box(.1, 1.12, .22, .92, .05, .32, WHITE, .022, 11); [box(-.26+i*.103, 1.155, .12+j*.1, .085, .03, .08, 'c+.4' if (i+j) % 3 else GOLD, .012, 11, seg=1) for i in range(8) for j in range(3)]; ball(.76, 1.15, .24, .07, 'c', (1, .55, 1.3), 11)
def tv():
    box(0, .12, 0, 2.6, .5, .82, WOOD, .07, 1); [door(x, .18, .41, .78, .38, WOOD2, WOOD, 1) for x in (-.84, .84)]; box(0, .2, .42, .76, .34, .03, '#4a2c1a', .012, 1); [knob(s*.54, .37, .48, r=.045) for s in (-1, 1)]; [turn(x, 0, z, [(0, 0), (.04, 0), (.075, .14), (0, .14)], WOOD2, 1, 10) for x in (-1.1, 1.1) for z in (-.28, .28)]
    box(0, .6, 0, .9, .07, .36, '#2c2740', .03, 11); box(0, .64, 0, .2, .14, .12, '#2c2740', .04, 11); box(0, .74, 0, 2.64, 1.56, .16, '#2c2740', .08, 11); box(0, .84, .065, 2.42, 1.34, .05, '#4fc3ee', .02, glow=1, seg=1)
    turn(.72, 1.82, .1, [(0, 0), (.17, 0), (0, .02)], GOLD, 0, 18, (pi/2, 0, 0), glow=1); plate([(-1.2, .06, 'v'), (-.95, .3), (-.55, .42), (-.1, .24), (.4, .32), (.9, .2), (1.2, .28), (1.2, .06, 'v')][::-1], .02, '#43b955', (0, .8, .1), .004, glow=1, bres=0)
    [plate([(x-.16, 0), (x-.1, .1), (x, .15), (x+.12, .09), (x+.17, 0)][::-1], .02, '#ffffff', (0, y, .1), .004, glow=1, bres=0) for x, y in ((-.6, 1.72), (.1, 1.9))]
def dresser():
    box(0, .14, 0, 1.96, 1.14, .9, 'c', .09); box(0, 1.26, 0, 2.08, .1, 1.0, 'c+.3', .048); drawers(0, 1.72, .43, (.22, .57, .92), .3, 'c+.24'); [turn(x, 0, z, [(0, 0), (.05, 0), (.06, .03), (.1, .12), (.08, .18), (0, .18)], 'c-.2', 0, 12) for x in (-.8, .8) for z in (-.3, .32)]
    n = 10; plate([(q[0]*(.66+k*.12), q[1]*(.74+k*.12)) for i in range(2*n) for k in (i % 2,) for q in ((cos(i/n*pi+.16), sin(i/n*pi+.16)),)], .13, 'c+.45', (0, 2.14, -.27), .05, 0, res=4); plate([(.6*cos(q/10*pi), .68*sin(q/10*pi)) for q in range(20)], .03, '#9fe2f4', (0, 2.14, -.2), .005, glow=1, res=2, bres=0)
    [plate([(-.3+o, -.42), (-.1+o, .5), (.02+o, .5), (-.18+o, -.42)][::-1], .012, '#e8fbff', (0, 2.14, -.175), .002, glow=1, res=1, bres=0) for o in (0, .24)]; heart(0, 2.95, -.2, .12, GOLD, .06, 11)
    turn(.62, 1.36, .1, [(0, 0), (.09, 0), (.12, .06), (.11, .18), (.05, .22), (.05, .26), (0, .26)], '#ff6f9f', 11, 14); ball(.62, 1.68, .1, .08, GOLD, t=11); turn(-.6, 1.36, .12, [(0, 0), (.16, 0), (.17, .05), (.17, .12), (.14, .14), (0, .15)], '#8a5be0', 11, 16); ball(-.6, 1.53, .12, .04, GOLD, t=11)
def wardrobe():
    box(0, .14, 0, 2.12, 2.72, 1.0, 'c', .08, 1); box(0, .1, .02, 2.22, .16, 1.06, 'c-.1', .05, 1); box(0, 2.8, .02, 2.26, .14, 1.12, 'c-.08', .06, 1); plate(cloud(1.7, .14, 3, .22), .16, 'c+.08', (0, 2.92, .42), .06, 1); heart(0, 3.08, .52, .11, GOLD, .05, 11)
    for s in (-1, 1): door(s*.5, .32, .5, .94, 2.4, 'c+.18', 'c+.34', 1); heart(s*.5, 1.95, .56, .2, WHITE, .06); tube([(s*.12, 1.34, .55), (s*.12, 1.4, .62), (s*.12, 1.6, .62), (s*.12, 1.66, .55)], .028, GOLD, 11); [bun(s*.9, z, 'c-.2', .14, .11) for z in (-.34, .4)]
def fridge():
    box(0, .12, 0, 1.42, 2.66, 1.02, 'c', .24, 11, .02, seg=5); box(0, .06, 0, 1.3, .16, .9, '#4b4668', .05, 11)
    for y, h in ((.24, 1.42), (1.74, .92)): box(0, y, .47, 1.3, h, .18, 'c+.08', .085, 11, .03, .3, 4)
    tube([(.5, 1.86, .56), (.5, 1.9, .68), (.5, 2.16, .68), (.5, 2.2, .56)], .036, STEEL, 11); tube([(.5, 1.04, .56), (.5, 1.08, .68), (.5, 1.46, .68), (.5, 1.5, .56)], .036, STEEL, 11); box(-.38, 2.44, .56, .34, .07, .04, STEEL, .02, 11)
    box(-.2, .98, .585, .36, .42, .02, WHITE, .008, 3, rot=(0, 0, .06), seg=1); heart(-.2, 1.2, .605, .1, '#ff4f7f', .02); ball(-.18, 1.42, .6, .045, '#ff5a4e', (1, 1, .5), 11); plate([((.05 if i % 2 else .1)*sin(i*pi/5), (.05 if i % 2 else .1)*cos(i*pi/5), 'v') for i in range(10)], .04, GOLD, (.1, 2.1, .605), .012, 11)
def worktop(w=2.1): box(0, .12, 0, w-.06, .92, 1.06, 'c', .05); box(0, .03, -.04, w-.16, .14, .92, 'c-.35', .03); box(0, 1.03, .02, w+.04, .13, 1.18, WHITE, .06, 11)
def sink():
    worktop(); [door(s*.5, .2, .54, .92, .74, 'c+.14', 'c+.28') for s in (-1, 1)]; [knob(s*.13, .72, .63) for s in (-1, 1)]
    box(0, 1.12, .06, 1.06, .07, .78, STEEL, .03, 11); box(0, 1.165, .06, .92, .035, .64, '#6fd3ee', .012, glow=1, seg=1); tube([(0, 1.12, -.4), (0, 1.62, -.4), (0, 1.78, -.24), (0, 1.62, -.06), (0, 1.52, -.05)], .05, STEEL, 11); [ball(s*.2, 1.24, -.42, .065, c, t=11) for s, c in ((-1, '#ff5a4e'), (1, '#3d8fe0'))]
    turn(.8, 1.16, -.05, [(0, 0), (.1, 0), (.11, .05), (.1, .22), (.05, .27), (.05, .33), (0, .33)], '#ff6f9f', 11, 14); [ball(-.3+i*.15, 1.21+.03*(i % 2), .08+.12*(i % 3), .08+.02*(i % 2), '#ffffff', t=11, seg=10) for i in range(4)]
def counterk():
    worktop(); [door(s*.5, .2, .54, .92, .5, 'c+.14', 'c+.28') for s in (-1, 1)]; [knob(s*.13, .56, .63) for s in (-1, 1)]; [(box(s*.5, .75, .54, .92, .22, .07, 'c+.2', .03), knob(s*.5, .86, .6)) for s in (-1, 1)]
    box(-.42, 1.16, .05, .8, .06, .5, WOOD, .028, 1); box(-.42, 1.2, .05, .6, .26, .28, '#e09a45', .12, 0, .03, .2); [tube([(-.58+i*.16, 1.45, -.03), (-.54+i*.16, 1.47, .05), (-.58+i*.16, 1.44, .13)], .016, '#f8d08a', bres=1, res=3) for i in range(3)]
    turn(.52, 1.16, 0, [(0, 0), (.17, 0), (.21, .06), (.21, .34), (.17, .38), (0, .38)], '#f0433a', 11, 18); turn(.52, 1.54, 0, [(0, 0), (.19, 0), (.2, .03), (.16, .07), (0, .08)], WHITE, 11, 18); ball(.52, 1.66, 0, .05, GOLD, t=11)
def stove():
    box(0, .08, 0, 1.54, .98, 1.1, 'c', .09, 11); box(0, .02, 0, 1.4, .1, .98, '#4b4668', .03, 11); box(0, 1.04, 0, 1.6, .11, 1.16, '#3d3852', .05, 11); box(0, 1.1, -.5, 1.56, .34, .12, 'c', .055, 11); box(0, .2, .53, 1.26, .62, .1, 'c+.12', .06, 11); box(0, .3, .575, .92, .36, .03, '#ffb04a', .012, glow=1, seg=1); tube([(-.5, .75, .57), (-.5, .76, .66), (.5, .76, .66), (.5, .75, .57)], .032, STEEL, 11)
    [turn(x, .94, .56, [(0, 0), (.075, 0), (.07, .06), (0, .07)], '#ff5a4e', 11, 14, (pi/2, 0, 0)) for x in (-.54, -.18, .18, .54)]; [turn(x, 1.145, z, [(.13, 0), (.2, 0), (.2, .03), (.13, .03)], '#6a6484', 11, 18) for x in (-.38, .4) for z in (-.22, .28)]
    turn(-.38, 1.18, .02, [(0, 0), (.3, 0), (.34, .05), (.34, .34), (.37, .37), (.3, .38), (0, .38)], '#19a9c0', 11, 22); turn(-.38, 1.56, .02, [(.35, 0), (.33, .05), (.18, .11), (0, .13)], '#2cc0d6', 11, 22); ball(-.38, 1.74, .02, .055, GOLD, t=11); [tube([(-.38+s*.34, 1.44, .1), (-.38+s*.45, 1.45, .08), (-.38+s*.45, 1.45, -.04), (-.38+s*.34, 1.44, -.06)], .025, '#128ba0', 11) for s in (-1, 1)]
    turn(.42, 1.18, .1, [(0, 0), (.22, 0), (.29, .1), (.27, .1), (.2, .03), (0, .03)], '#4a4560', 11, 20); turn(.42, 1.215, .1, [(.17, 0), (.15, .018), (0, .022)], '#ffffff', 0, 14); ball(.44, 1.235, .1, .07, '#ffb01f', (1, .5, 1), 11, 10); tube([(.42, 1.26, .38), (.42, 1.3, .55), (.42, 1.31, .82)], .036, WOOD2, 1)
def shelf():
    box(0, .06, -.25, 2, 2.9, .08, 'c-.2', .02, 1); [box(s*1.0, 0, 0, .14, 3.0, .66, 'c', .06, 1) for s in (-1, 1)]; [box(0, y, 0, 1.92, .1, .6, 'c+.06', .04, 1) for y in (.04, .72, 1.44, 2.16)]; box(0, 2.94, 0, 2.24, .13, .74, 'c-.06', .06, 1); plate(cloud(1.5, .1, 3, .2), .14, 'c+.1', (0, 3.04, .2), .05, 1)

def bath():
    turn(0, 0, 0, [(0, .16), (.5, .17), (.78, .28), (.93, .55), (.99, .86), (1.08, .9), (1.09, .97), (1.03, 1.0), (.95, .96), (.9, .7), (.6, .4), (0, .36)], 'c+.05', 11, 30, sc=(1.5, 1, .85)); turn(0, .74, 0, [(0, 0), (.91, 0)], '#79d6ef', 11, 30, sc=(1.5, 1, .85), glow=1)
    for i in range(20): a, r = i*2.4, math.sqrt(i/20); ball(cos(a)*r*1.18, .8+.05*(i % 3), sin(a)*r*.62, .2-(i % 4)*.03, '#ffffff', t=11, seg=10)
    ball(.62, 1.05, .12, .17, GOLD, (1.25, .85, 1), 11); ball(.74, 1.25, .12, .12, GOLD, t=11); ball(.86, 1.23, .12, .045, '#ff8a1f', (1.3, .6, 1), 11, 8); [ball(.81, 1.29, .12+s*.06, .02, '#2c2740', t=11, seg=8) for s in (-1, 1)]
    [(turn(x*1.02, 0, z*.52, [(0, 0), (.1, 0), (.14, .06), (.1, .16), (.13, .3), (0, .32)], GOLD, 11, 12)) for x in (-1, 1) for z in (-1, 1)]; tube([(-1.62, 0, 0), (-1.62, 1.35, 0), (-1.5, 1.58, 0), (-1.28, 1.58, 0), (-1.18, 1.36, 0)], .055, GOLD, 11); [ball(-1.62, 1.2, s*.14, .07, WHITE, t=11) for s in (-1, 1)]
def crib():
    box(0, .32, 0, 1.6, .14, 1.02, 'c+.4', .05, 1); box(0, .42, 0, 1.46, .22, .88, WHITE, .09, 3, .02); box(.22, .56, 0, .98, .14, .9, 'c+.3', .065, 3, .025, .2); pillow(-.5, .72, 0, .6, .4, .2, WHITE, (-1.4, pi/2, 0))
    for z in (-.52, .52): box(0, 1.14, z, 1.62, .1, .1, 'c', .045, 1); [turn(-.7+i*.2, .3, z, [(.032, 0), (.032, .3), (.05, .42), (.032, .54), (.032, .86)], WHITE, 0, 10) for i in range(8)]
    for s in (-1, 1): plate(cloud(1.2, 1.12, 3, .24, .22), .11, 'c', (s*.82, 0, 0), .045, 1, (0, pi/2, 0)); heart(s*.89, 1.02, 0, .16, WHITE, .05, 0, (0, s*pi/2, 0)); [bun(s*.82, z, 'c-.2', .26, .08) for z in (-.44, .44)]
    ball(.4, .84, 0, .15, '#b9783f', t=3); ball(.4, 1.05, 0, .12, '#b9783f', t=3); [ball(.4+s*.09, 1.15, 0, .05, '#b9783f', t=3, seg=8) for s in (-1, 1)]; ball(.4, 1.03, .1, .05, '#f0d0a0', (1, .8, .7), 3, 8)
def piano():
    box(0, .1, -.22, 2.7, 1.86, .66, 'c', .08, 11); box(0, 1.94, -.2, 2.82, .1, .8, 'c-.1', .045, 11); box(0, .92, .3, 2.62, .2, .7, 'c+.06', .06, 11); box(0, 1.1, .4, 2.36, .06, .44, WHITE, .015, 11, cut=.169, seg=1); [box(-1.18+i*.169, 1.12, .4, .008, .046, .445, '#8f7f86', .003, seg=1) for i in range(1, 14)]
    [box(-1.18+i*.169, 1.14, .31, .085, .07, .26, '#2a2033', .02, 11, seg=1) for i in range(1, 14) if i % 7 not in (0, 3)]; [box(s*1.26, 1.02, .38, .14, .18, .54, 'c', .05, 11) for s in (-1, 1)]; [turn(s*1.2, .02, .54, [(0, 0), (.06, 0), (.09, .1), (.06, .24), (.11, .5), (.07, .7), (.1, .84), (.1, .92), (0, .92)], 'c-.1', 11, 12) for s in (-1, 1)]
    box(0, 1.3, .16, 1.1, .56, .05, WHITE, .02, 3, rot=(-.14, 0, 0)); [box(0, 1.38+i*.1, .2-i*.014, .9, .014, .012, '#8b7f92', .004, rot=(-.14, 0, 0), seg=1) for i in range(4)]; heart(0, .6, .13, .2, GOLD, .05, 11); box(0, .5, 1.28, 1.12, .2, .52, '#f0433a', .09, 3, .04, .2); [turn(x, 0, z, [(0, 0), (.05, 0), (.07, .3), (.06, .52), (0, .52)], WOOD2, 1, 10) for x in (-.44, .44) for z in (1.1, 1.46)]
def toybox():
    box(0, .08, 0, 1.72, .8, 1.0, 'c', .09, 1); box(0, .04, 0, 1.8, .14, 1.08, 'c-.12', .05, 1); [box(s*.86, .1, 0, .09, .76, 1.06, 'c+.18', .035, 1) for s in (-1, 1)]; box(0, .84, .5, 1.84, .1, .12, 'c+.2', .045, 1); box(0, .84, -.5, 1.84, .1, .12, 'c+.2', .045, 1); box(0, .98, -.66, 1.84, .92, .11, 'c+.08', .05, 1, rot=(-.28, 0, 0)); plate([((.13 if i % 2 else .27)*sin(i*pi/5), (.13 if i % 2 else .27)*cos(i*pi/5), 'v') for i in range(10)][::-1], .08, GOLD, (0, .5, .52), .03, 11)
    ball(-.46, 1.0, .1, .33, GOLD, t=11, seg=18); turn(-.46, .94, .1, [(.335, 0), (.345, .06), (.335, .12)], '#f0433a', 11, 18); box(.42, .82, .14, .44, .44, .44, '#8a5be0', .07, 1, rot=(.1, .45, .15)); ball(.02, .98, -.2, .22, '#b9783f', t=3); ball(.02, 1.26, -.2, .19, '#b9783f', t=3); [ball(.02+s*.14, 1.42, -.2, .075, '#b9783f', t=3, seg=10) for s in (-1, 1)]; ball(.02, 1.22, -.04, .08, '#f0d0a0', (1, .8, .7), 3, 10); [ball(.02+s*.07, 1.3, -.02, .022, '#2c2740', t=11, seg=8) for s in (-1, 1)]; ball(.02, 1.25, .025, .025, '#2c2740', t=11, seg=8)

ITEMS = [sofa, armchair, chair, stool, beanbag, bed, bunk, table, desk, tv, dresser, wardrobe, fridge, sink, counterk, stove, shelf, bath, crib, piano, toybox]
G = [((1-2*(i+.5)/40), i*2.399963) for i in range(40)]; RAYS = [Vector((math.sqrt(1-a*a)*cos(b), a, math.sqrt(1-a*a)*sin(b))) for a, b in G]
TONE = [lambda v: 1]  # extra light or shade for a point, for example lighter tops of trees
def make(fn):
    P.clear(); bpy.ops.wm.read_factory_settings(use_empty=True); fn(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); parts = {}; tv_, tf = [Vector(q) for q in ((-9, 0, -9), (9, 0, -9), (9, 0, 9), (-9, 0, 9))], [(0, 1, 2, 3)]; raw = []
    for o, c, t, gl in P:
        e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); M = o.matrix_world; N = M.inverted_safe().transposed().to_3x3(); ids, V, F = {}, [], []
        for tr in m.loop_triangles:
            f = []
            for l in tr.loops: vi = m.loops[l].vertex_index; n = (N @ Vector(m.corner_normals[l].vector)).normalized(); k = (vi, *(round(q, 1) for q in n)); f.append(ids.setdefault(k, len(V))); (len(V) == ids[k]) and V.append((M @ m.vertices[vi].co, n))
            F.append(f)
        b = len(tv_); tv_ += [v for v, _ in V]; tf += [tuple(b+q for q in f) for f in F]; raw.append((c, t, gl, V, F)); e.to_mesh_clear()
    tree = BVHTree.FromPolygons(tv_, tf); nv = 0
    for c, t, gl, V, F in raw:
        sh = []
        for v, n in V:  # how much of the room this point can see
            s = w = 0
            if gl: sh.append(255); continue
            for r in RAYS:
                k = r.dot(n)
                if k > .05: h = tree.ray_cast(v+n*.012, r, .9); w += k; s += k*(1 if h[0] is None else min(1, h[3]/.9)**.8)
            a = s/w if w else 1; sh.append(round(255*min(1, (.44+.56*min(1, a*1.12)**.95)*TONE[0](v))))
        q = parts.setdefault((c, t, gl), [[], [], [], []]); b = len(q[0]); q[0] += [[round(x*1000) for x in v] for v, _ in V]; q[1] += [[round(x*127) for x in n] for _, n in V]; q[2] += sh; q[3] += [[b+x for x in f] for f in F]; nv += len(V)
    out = []
    for (c, t, gl), (v, n, s, f) in parts.items(): out.append({'c': c, 't': t, 'g': gl, 'n': len(v), 'i': len(f)*3, 'd': base64.b64encode(np.array(v, '<i2').tobytes()+np.array(f, '<u2').tobytes()+np.array(n, 'i1').tobytes()+np.array(s, 'u1').tobytes()).decode()})
    a = np.array([v for v in tv_[4:]]); print(f'{fn.__name__:10} {nv:6} points {sum(p["i"] for p in out)//3:6} faces {len(out):3} parts  size {np.ptp(a, 0).round(2)} low {a[:, 1].min():.2f}', flush=True); return out
if __name__ == '__main__':
    only = sys.argv[1].split(',') if len(sys.argv) > 1 else None; D = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for fn in ITEMS:
        if not only or fn.__name__ in only: D[fn.__name__] = make(fn)
    json.dump(D, open(OUT, 'w'), separators=(',', ':')); print(os.path.getsize(OUT)//1024, 'KB')
