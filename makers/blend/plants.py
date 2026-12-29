# The round crowns of trees and bushes, modelled in Blender: one soft cloud with big clay leaves lying on it like scales.
#   python makers/blend/plants.py [only,these]  ->  adds cr_* to island-game/furni.json   (cr_name_l is the light version for far away)
import bpy, bmesh, json, math, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import furni as F
from furni import mesh, put, make, pi, cos, sin, Vector
LEAF = [(0, 0, .3), (.34, .22, .62), (.5, .5, .4), (.36, .8, .15), (0, 1.04, -.1)]  # half of a leaf: (side, along, lift)
def cloud(balls, c, vox, faces, t=12):
    b = bmesh.new()
    for x, y, z, r in balls: bmesh.ops.create_icosphere(b, subdivisions=3, radius=r, matrix=F.Matrix.Translation((x, y, z)))
    m = bpy.data.meshes.new('m'); b.to_mesh(m); b.free(); o = F.obj(m)
    q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = vox; q.use_smooth_shade = True; q = o.modifiers.new('s', 'SMOOTH'); q.factor = .6; q.iterations = 6; q = o.modifiers.new('d', 'DECIMATE'); q.ratio = 1
    bpy.context.view_layer.update(); n = len(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().polygons)*2; q.ratio = min(1, faces/n); return put(o, c, t, smooth=0)
def leaves(balls, cols, n, size, seed=1, out=1.0, t=12):
    R = random.Random(seed); C = Vector((0, sum(b[1] for b in balls)/len(balls), 0)); A = sum(b[3]**2 for b in balls); L = {c: ([], []) for c in cols}
    for x, y, z, r in balls:
        k = round(n*r*r/A)
        for i in range(k):
            u = 1-1.86*(i+.5)/k; a = i*2.39996+seed; q = math.sqrt(1-u*u); d = Vector((q*cos(a), u, q*sin(a))); p = Vector((x, y, z))+d*r*out
            if any((p-Vector(b[:3])).length < b[3]*.93 for b in balls if b[:3] != (x, y, z)): continue
            dn = (Vector((0, -1, 0))+Vector((R.uniform(-.5, .5), R.uniform(-.2, .2), R.uniform(-.5, .5)))); T = (dn-d*dn.dot(d)); T = T.normalized() if T.length > .05 else Vector((1, 0, 0)); S = T.cross(d); s = size*R.uniform(.8, 1.2)
            V, Fc = L[cols[(R.random() < .42)+(R.random() < .2) if len(cols) > 2 else R.random() < .4]]; o = len(V); lift = .13*s; pt = lambda sx, l, h: tuple(p+S*sx*s+T*(l-.45)*s+d*(h*s*.42+.03*s))
            mid = [pt(0, l, h+.18) for _, l, h in LEAF]; V += mid; V += [pt(w, l, h-.12) for w, l, h in LEAF[1:4]]; V += [pt(-w, l, h-.12) for w, l, h in LEAF[1:4]]
            for e in (5, 8): Q = [(o, o+e, o+1), (o+1, o+e, o+e+1, o+2), (o+2, o+e+1, o+e+2, o+3), (o+3, o+e+2, o+4)]; Fc += [f if e == 5 else f[::-1] for f in Q]
    for c, (V, Fc) in L.items():
        if V: put(mesh(V, Fc), c, t, smooth=0)
def tone(balls, lo=.66): a, b = min(q[1]-q[3] for q in balls), max(q[1]+q[3] for q in balls); F.TONE[0] = lambda v: lo+(1.06-lo)*max(0, min(1, (v[1]-a)/(b-a)))**.8
P = {
 'round': ([(0, 4.35, 0, 1.75), (1.25, 3.6, .3, 1.2), (-1.25, 3.7, .2, 1.25), (.2, 3.5, 1.2, 1.15), (-.2, 3.7, -1.2, 1.2), (.3, 5.4, .1, 1.15)], '#3f9e4b', ['#4fb556', '#68c85f', '#8fdc6a'], 300, .56),
 'oak': ([(0, 4.9, 0, 1.8), (1.7, 4.2, .2, 1.25), (-1.7, 4.3, -.1, 1.3), (.2, 4.1, 1.6, 1.25), (-.2, 4.3, -1.6, 1.25), (.8, 5.7, -.3, 1.15), (-.8, 5.6, .5, 1.1)], '#2f8a4c', ['#3a9e55', '#4fb35c', '#79c95f'], 340, .58),
 'blossom': ([(0, 4.4, 0, 1.6), (1.5, 3.7, .2, 1.2), (-1.4, 3.7, .2, 1.3), (.2, 3.6, 1.2, 1.1), (0, 3.8, -1.2, 1.25), (.4, 5.3, .1, 1.05)], '#f07fae', ['#f795bd', '#ffb3d0', '#ffd9e8'], 300, .5),
 'bush': ([(0, .52, 0, .58), (.5, .38, .14, .42), (-.46, .42, -.08, .44), (.05, .4, .42, .38), (-.1, .4, -.42, .38)], '#3a9a4c', ['#4bb157', '#63c45f', '#8bd96c'], 230, .205),
 'hibis': ([(0, 2.4, 0, 1.25), (.85, 2, .2, .85), (-.85, 2, .1, .9), (.1, 1.9, .8, .8), (0, 2, -.8, .8)], '#2f8f56', ['#3fa75f', '#58bb62', '#83d36c'], 280, .4),
 'jacar': ([(0, 4.5, 0, 1.6), (1.55, 3.8, .2, 1.2), (-1.5, 3.8, .2, 1.3), (.2, 3.7, 1.3, 1.15), (0, 3.9, -1.3, 1.25), (.4, 5.4, .1, 1.05)], '#8a63d6', ['#9b78e6', '#b596f2', '#d6c4fb'], 300, .5),
 'fruit': ([(0, 3, 0, 1.25), (.95, 2.55, .2, .95), (-.95, 2.6, -.1, .95), (.1, 2.5, .95, .9), (-.1, 2.6, -.95, .9)], '#3a9a4c', ['#4bb157', '#66c55f', '#8fdc6a'], 280, .42),
}
def item(k, far):
    balls, base, cols, n, s = P[k]
    def fn():
        tone(balls); big = balls[0][3]; cloud([(x, y, z, r*(.95 if not far else 1.02)) for x, y, z, r in balls], base if not far else cols[0], big*.09, 1500 if not far else 420)
        if not far: leaves(balls, cols, n, s, 3, .99)
        else: leaves(balls, cols[1:], n//4, s*1.6, 3, 1.05)
    fn.__name__ = 'cr_'+k+('_l' if far else ''); return fn
ITEMS = [item(k, far) for k in P for far in (0, 1)]
if __name__ == '__main__':
    only = sys.argv[1].split(',') if len(sys.argv) > 1 else None; D = json.load(open(F.OUT))
    for fn in ITEMS:
        if not only or fn.__name__ in only: D[fn.__name__] = make(fn)
    json.dump(D, open(F.OUT, 'w'), separators=(',', ':')); print(os.path.getsize(F.OUT)//1024, 'KB')
