# The cars of the town, modelled in Blender as chubby toy cars with round lamps and a small smile.
#   python makers/blend/cars.py [only,these]  ->  adds car_* to island-game/furni.json
# Same rules as furni.py. The front looks to +z. Color 'glass' is see-through. The wheels are a piece of their own, because they turn.
import bpy, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import furni as F
from furni import box, turn, tube, ball, plate, put, mesh, heart, make, pi, cos, sin
CREAM, DARK, RED, LAMP, GOLD = '#fff1dc', '#3b3654', '#ff4f4f', '#fff6cf', '#ffc52e'
FRONT, BACK = (pi/2, 0, 0), (-pi/2, 0, 0)
clamp = lambda v, a, b: max(a, min(b, v))
ease = lambda v, a, b: (lambda t: t*t*(3-2*t))(clamp((v-a)/(b-a), 0, 1))

def cut(o, cutter):  # takes the shape of the cutter out of o, with a crisp edge
    m = o.modifiers.new('b', 'BOOLEAN'); m.object = cutter; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'
    e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(38); cutter.hide_render = True
def blank(fn, *a, **k):  # makes a piece that is only used for cutting
    o = fn(*a, **k); F.P.pop(); return o
def wells(o, zs, half, r=.56, deep=.44):
    for z in zs:
        for s in (-1, 1): cut(o, blank(turn, s*(half-deep), .46, z, [(0, 0), (r, 0), (r, deep+.4), (0, deep+.4)], DARK, seg=28, rot=(0, 0, -s*pi/2)))
def arches(zs, half, c, r=.56):  # soft fenders around the wheels
    for z in zs:
        for s in (-1, 1): tube([(s*half, .46+(r+.035)*sin(a), z+(r+.035)*cos(a)) for a in [(.09+i/10*.82)*pi for i in range(11)]], .075, c, 11, bres=3, res=3)
def lamps(x, y, z, r=.2, back=-9, by=None, c='c-.1'):
    for s in (-1, 1):
        turn(s*x, y, z-.08, [(0, 0), (r+.05, 0), (r+.07, .07), (r+.03, .14), (r-.01, .15)], c, 11, 22, FRONT); turn(s*x, y, z, [(r, .02), (r*.86, .09), (r*.5, .14), (0, .16)], LAMP, 11, 20, FRONT, glow=1)
        if back > -9: turn(s*x, by or y, back+.05, [(0, 0), (r*.8, 0), (r*.84, .06), (r*.6, .1), (0, .12)], RED, 11, 18, BACK)
def smile(y, z, w=.3, d=.1): tube([(-w, y+d, z-.02), (-w*.55, y+.02, z+.012), (0, y-.02, z+.02), (w*.55, y+.02, z+.012), (w, y+d, z-.02)], .034, DARK, 11, res=4)
def blush(x, y, z): [ball(s*x, y, z, .1, '#ff8fa3', (1.25, .8, .35), 11, 12) for s in (-1, 1)]
def bumper(y, z, w, c=CREAM, h=.2): box(0, y, z, w, h, .24, c, .1, 11, .02, .3, 4)
def handles(x, L, y=.98): [box(s*x, y, z, .06, .06, .24, CREAM, .028, 11) for s in (-1, 1) for z in L]
def seams(x, L, y0=.42, y1=1.0): [tube([(s*(x+.002), y0, z), (s*(x+.006), (y0+y1)/2, z), (s*(x+.002), y1, z)], .013, 'c-.3', 11, bres=1, res=2) for s in (-1, 1) for z in L]
def mirrors(x, y, z, c='c'): [(tube([(s*(x-.1), y-.05, z), (s*(x+.06), y+.02, z)], .035, c, 11, bres=1), ball(s*(x+.12), y+.06, z, .115, c, (.9, .85, .7), 11, 12)) for s in (-1, 1)]
def body(z, w, h, l, y=.24, c='c', r=.36, nose=(9, 10, 0), tail=(-9, -10, 0), half=None, zs=()):
    """a puffed block; nose = (from z, to z, how much lower), the same for the tail"""
    def fn(x, q, k):
        t = (q+h/2)/h; dn = nose[2]*ease(k+z, nose[0], nose[1])+tail[2]*ease(-(k+z), -tail[0], -tail[1]); e = abs(k)/(l/2)
        return x*(1-.09*e**4)*(1+.035*sin(clamp(t, 0, 1)*pi)), q-dn*ease(t, .35, 1), k
    o = box(0, y, z, w, h, l, c, r, 11, .05, .2, 5, fn=fn); half and wells(o, zs, half); return o
def cab(z, w, l, y0, y1, c, roof, tp=.14, tz=(.16, .26), mid=(0,), glass='glass'):
    """windows all around with chubby posts and a pillow of a roof. tz: how far the back and the front lean in"""
    h = y1-y0; L = lambda k, t: k-t*(tz[1] if k > 0 else -tz[0]); fn = lambda x, q, k: (x*(1-tp*(q/h+.5)), q, L(k, (q/h+.5)*min(1, abs(k)/(l/2))))
    box(0, y0-.03, z, w-.05, h+.06, l-.05, glass, .16, 11, 0, .4, 4, fn=fn); a, b = w/2-.06, l/2-.07
    for s in (-1, 1): [tube([(s*a, y0-.06, z+k), (s*a*(1-tp*.5), (y0+y1)/2, z+L(k, .5*abs(k)/(l/2))), (s*a*(1-tp), y1+.04, z+L(k, abs(k)/(l/2)))], .068, c, 11, bres=3, res=3) for k in (-b, b, *mid)]
    box(0, y1-.02, z+(tz[0]-tz[1])/2, w*(1-tp)+.1, .24, l-tz[0]-tz[1]+.16, roof, .12, 11, .05, .3, 4)
def wheel(z, y, x=.38, r=.17): turn(x, y, z, [(r-.03, -.03), (r+.03, -.01), (r+.03, .02), (r-.03, .035), (r-.03, -.03)], DARK, 11, 18, (.95, 0, 0)); box(x, y-.02, z, r*1.8, .05, .06, DARK, .02, 11, rot=(.95, 0, 0))

def car_wheel():  # lies along x
    turn(0, 0, 0, [(.27, -.17), (.38, -.19), (.44, -.15), (.46, -.07), (.46, .07), (.44, .15), (.38, .19), (.27, .17)], '#4a4560', 0, 26, (0, 0, -pi/2))
    for s in (-1, 1):
        R = (0, 0, -s*pi/2); turn(s*.1, 0, 0, [(0, 0), (.27, 0), (.31, .06), (.29, .1), (.25, .09), (.22, .05), (0, .05)], CREAM, 11, 24, R); turn(s*.15, 0, 0, [(0, 0), (.1, 0), (.1, .03), (.07, .06), (0, .07)], GOLD, 11, 16, R)
        for i in range(5): a = i/5*2*pi; ball(s*.155, .165*cos(a), .165*sin(a), .034, '#ff8f6b', (.6, 1, 1), 11, 8)
Z = (1.22, -1.2)
def car_mini():
    body(0, 1.8, .86, 3.86, nose=(.6, 1.9, .16), tail=(-1.2, -1.95, .1), half=.88, zs=Z); arches(Z, .87, 'c+.12'); cab(-.42, 1.62, 2.2, 1.04, 1.66, 'c', 'c+.5', tz=(.24, .36))
    lamps(.6, .76, 1.86, .2, -1.88, .8); smile(.54, 1.965, .22); blush(.36, .66, 1.955); bumper(.24, 1.86, 1.6); bumper(.26, -1.88, 1.6); handles(.92, (-.62, .16), .9); seams(.915, (-.36, .66, -1.12), .5, .98); mirrors(.88, 1.12, .62); wheel(.4, 1.12); heart(0, .98, 1.72, .1, CREAM, .04, 11)
def car_taxi():
    body(0, 1.8, .86, 3.86, nose=(.7, 1.9, .14), tail=(-1.25, -1.95, .06), half=.88, zs=Z); arches(Z, .87, 'c+.12'); cab(-.24, 1.62, 1.86, 1.04, 1.66, 'c', 'c', tz=(.3, .34))
    for s in (-1, 1): [box(s*.93, .66+.1*(j % 2 == i % 2), -.7+i*.1+.05, .02, .09, .098, DARK if (i+j) % 2 else CREAM, .006, 11, seg=1) for i in range(14) for j in (0,)]; [box(s*.93, .66, -.7+i*.1+.05, .018, .19, .099, CREAM, .006, 11, seg=1) for i in range(14)]
    box(0, 1.84, -.24, .74, .24, .3, GOLD, .09, 11, glow=1); lamps(.6, .76, 1.86, .2, -1.88, .8); smile(.54, 1.965, .22); blush(.36, .66, 1.955); bumper(.24, 1.86, 1.6); bumper(.26, -1.88, 1.6); handles(.92, (-.62, .16), .92); mirrors(.88, 1.12, .62); wheel(.4, 1.12)
V = (1.5, -1.42)
def vanbody(side='c'):
    body(1.0, 1.92, .92, 2.6, r=.38, nose=(1.2, 2.3, .18), half=.94, zs=(V[0],)); body(-.86, 2.0, 2.16, 2.9, r=.4, c=side, half=.98, zs=(V[1],)); arches(V, .94, 'c+.12'); cab(.92, 1.8, 1.26, 1.1, 2.02, 'c', 'c', .08, (0, .34), ())
    lamps(.64, .78, 2.2, .22); [turn(s*.8, .7, -2.25, [(0, 0), (.13, 0), (.14, .06), (.09, .1), (0, .12)], RED, 11, 16, BACK) for s in (-1, 1)]; smile(.54, 2.335, .24); blush(.38, .67, 2.325); bumper(.24, 2.18, 1.72); bumper(.24, -2.26, 1.8); mirrors(.94, 1.3, 1.3); wheel(1.16, 1.2)
def awn(x, y, z, l, a, b, s, d=.5, n=7):  # a striped awning along the side s, with round ends
    for i in range(n): k = z+(i+.5-n/2)*l/n; c = a if i % 2 else b; box(x+s*d*.42, y-.1, k, d, .07, l/n-.004, c, .03, 3, rot=(0, 0, -s*.42)); ball(x+s*d*.86, y-.2, k, l/n/2-.004, c, (.32, .9, 1), 3, 12)
def bloom(x, y, z, r, c, m=GOLD): [ball(x+cos(a)*r*.72, y, z+sin(a)*r*.72, r*.52, c, (1, .5, 1), 0, 10) for a in [i/5*2*pi for i in range(5)]]; ball(x, y+r*.16, z, r*.36, m, seg=8)
def car_flower():
    vanbody('c+.35'); box(0, 2.4, -.86, 1.9, .16, 2.5, '#c98a55', .07, 1)
    for i, (x, z, r, c) in enumerate([(-.6, -1.8, .3, '#ff6f9f'), (.1, -1.75, .34, '#ffffff'), (.65, -1.5, .3, '#ffb01f'), (-.25, -1.2, .33, '#8a5be0'), (.4, -.9, .34, '#ff5a4e'), (-.65, -.75, .3, '#ffd84d'), (0, -.4, .32, '#ff8fc0'), (.62, -.2, .28, '#5fb8ff'), (-.55, .0, .3, '#ffffff')]):
        ball(x, 2.62, z, .28, ('#3fae5c', '#2f9a52')[i % 2], (1, .75, 1), 0, 10); bloom(x, 2.83+.03*(i % 3), z, r*.78, c, '#ff9d2e' if c != '#ffb01f' else '#8f5529')
    for s in (-1, 1): box(s*1.075, 1.28, -.95, .06, .74, 1.7, CREAM, .024, 11); [bloom_side(s, 1.42+.32*(i % 2), -1.55+i*.3, .17, ('#ff6f9f', '#ffb01f', '#8a5be0')[i % 3]) for i in range(5)]; awn(s*1.05, 2.24, -.95, 1.86, '#ffffff', '#ff8fb0', s, .42)
def bloom_side(s, y, z, r, c): [ball(s*1.115, y+sin(a)*r*.6, z+cos(a)*r*.6, r*.46, c, (.35, 1, 1), 0, 8) for a in [i/5*2*pi for i in range(5)]]; ball(s*1.135, y, z, r*.32, GOLD, (.6, 1, 1), 0, 8)
def car_ice():
    vanbody('c+.45'); pass
    for s in (-1, 1): box(s*1.07, 1.2, -.86, .06, .74, 1.74, CREAM, .025, 11); box(s*1.09, 1.26, -.86, .05, .62, 1.6, '#8fdcf0', .02, 11, glow=1); box(s*1.16, 1.12, -.86, .32, .09, 1.9, CREAM, .04, 11); awn(s*1.05, 2.2, -.86, 1.96, '#ffffff', '#ff6f9f', s, .5); [(turn(s*1.2, 1.2, -1.5+i*.42, [(0, 0), (.06, 0), (.1, .2), (0, .2)], '#e0a458', 0, 10), ball(s*1.2, 1.49, -1.5+i*.42, .115, ('#ff9ec4', '#fff4dc', '#7fd8b8', '#b98bff')[i], seg=10)) for i in range(4)]
    turn(0, 2.36, -.86, [(0, 0), (.12, .02), (.46, .92), (.5, .94), (.5, 1.04), (.42, 1.06), (0, 1.06)], '#e6a44e', 0, 20); [turn(0, 2.36+.18*i, -.86, [(.13+.068*i, .0), (.165+.068*i, .03), (.14+.074*i, .06)], '#c9823a', 0, 20) for i in range(1, 5)]
    ball(0, 3.62, -.86, .5, '#ff9ec4', (1, .9, 1), 0, 20); turn(0, 3.4, -.86, [(.44, 0), (.55, .03), (.57, .1), (.5, .16)], '#ff9ec4', 0, 20); ball(0, 4.06, -.86, .38, '#fff4dc', (1, .85, 1), 0, 18); ball(.03, 4.44, -.86, .12, RED, t=11); tube([(.03, 4.52, -.86), (.08, 4.66, -.86), (.18, 4.72, -.84)], .016, '#6a9a3a', bres=1)
    for i in range(18): a = i*2.4; q = .35+.5*((i*7) % 10)/10; ball(.5*sin(q*1.7)*cos(a), 3.62+.45*cos(q*1.7), -.86+.5*sin(q*1.7)*sin(a), .035, ('#19b5c9', '#ffd84d', '#ffffff', '#8a5be0')[i % 4], (1, 1, 1.6), 0, 6)
B = (2.1, -1.85)
def car_bus():
    body(-.5, 2.1, 1.08, 5.1, r=.36, half=1.03, zs=(B[1],)); body(2.0, 1.94, .98, 2.2, r=.4, nose=(2.2, 3.1, .16), half=.95, zs=(B[0],)); arches(B, .98, 'c+.12')
    cab(-.62, 2.04, 4.9, 1.26, 2.24, 'c', 'c', .07, (.06, .16), (-1.75, -1.05, -.35, .35, 1.05, 1.75)); box(0, 2.42, -.68, 1.5, .12, 3.6, CREAM, .06, 11); [box(s*1.13, .58, -.1, .04, .1, 2.2, DARK, .02, 11) for s in (-1, 1)]
    lamps(.64, .8, 2.98, .22); [turn(s*.8, .8, -3.0, [(0, 0), (.14, 0), (.15, .06), (.1, .1), (0, .12)], RED, 11, 16, BACK) for s in (-1, 1)]; smile(.56, 3.135, .24); blush(.38, .69, 3.125); bumper(.24, 2.94, 1.76); bumper(.24, -3.04, 1.9); mirrors(1.0, 1.5, 1.62); wheel(1.45, 1.36)
    for i in range(4):
        for s in (-1, 1): kid(s*.56, 1.2, 1.0-i*.95-.2*(s > 0), (i*2+(s > 0)) % 6)
    turn(0, 2.3, 1.7, [(0, 0), (.12, 0), (.12, .1), (.06, .16), (0, .17)], '#ff9d2e', 11, 14, glow=1); turn(1.12, 1.0, 1.2, [(0, 0), (.2, 0), (.2, .05), (0, .06)], RED, 11, 8, (0, 0, -pi/2)); 
SK, HA = ('#f3c6a0', '#8a5636', '#c98a60', '#ffd9b8', '#6e4329', '#e0a878'), ('#5a3320', '#241712', '#c9702e', '#f0b84d', '#1d1412', '#8a4a2a')
def kid(x, y, z, i): ball(x, y+.02, z, .2, ('#ff6f9f', '#19b5c9', '#ffc52e', '#8a5be0', '#5fc36a', '#ff7f50')[i], (1, 1.1, .8), 3, 12); ball(x, y+.42, z, .25, SK[i], (1, .94, .96), 0, 16); ball(x, y+.49, z-.045, .265, HA[i], (1, .92, .95), 0, 16); [ball(x+s*.09, y+.4, z+.232, .03, '#2c2740', (.8, 1.3, .5), 11, 8) for s in (-1, 1)]; [ball(x+s*.14, y+.33, z+.205, .035, '#ff8fa3', (1.2, .8, .4), 0, 8) for s in (-1, 1)]; [ball(x+s*.26, y+.52, z-.06, .1, HA[i], seg=10) for s in (-1, 1) if i % 2]
R = (1.9, -1.6)
def car_fire():
    body(1.86, 2.08, 1.16, 2.24, r=.38, half=1.02, zs=(R[0],)); body(-1.05, 2.12, 1.62, 3.9, r=.32, half=1.04, zs=(R[1],)); arches(R, 1.01, CREAM); cab(1.72, 2.0, 1.72, 1.32, 2.2, 'c', 'c', .08, (.02, .2), (0,))
    [box(s*1.135, .98, -1.05, .05, .13, 3.4, GOLD, .024, 11) for s in (-1, 1)]; [box(s*1.13, 1.2, z, .06, .5, .86, '#e8edf6', .028, 11) for s in (-1, 1) for z in (-2.3, -1.3, -.3)]; [box(s*1.17, 1.42, z, .05, .07, .3, DARK, .022, 11) for s in (-1, 1) for z in (-2.3, -1.3, -.3)]
    box(0, 1.84, -1.05, 1.8, .1, 3.5, '#d8dfec', .04, 11); turn(0, 1.9, -2.3, [(0, 0), (.5, 0), (.5, .1), (.34, .2), (0, .2)], RED, 11, 22)
    for s in (-1, 1): tube([(s*.3, 2.2, -2.7), (s*.3, 2.5, -.6), (s*.3, 2.82, 1.6)], .06, CREAM, 11)
    [tube([(-.3, 2.24+i*.058, -2.45+i*.4), (.3, 2.24+i*.058, -2.45+i*.4)], .04, CREAM, 11, bres=1) for i in range(10)]; box(0, 2.02, -.7, .5, .44, .3, RED, .08, 11)
    for s, c in ((-1, '#ff4f4f'), (1, '#4f9dff')): turn(s*.42, 2.38, 1.5, [(0, 0), (.17, 0), (.17, .14), (.11, .24), (0, .27)], c, 11, 16, glow=1)
    turn(0, 1.0, -3.0, [(.1, 0), (.42, 0), (.46, .06), (.46, .16), (.4, .2), (.1, .2)], '#ffd9a0', 3, 22, BACK); turn(0, 1.0, -3.02, [(0, 0), (.12, 0), (.12, .24), (0, .26)], GOLD, 11, 14, BACK); [turn(s*.82, .66, -2.98, [(0, 0), (.13, 0), (.14, .06), (.1, .1), (0, .12)], RED, 11, 16, BACK) for s in (-1, 1)]
    lamps(.7, .86, 2.86, .22, c=CREAM); smile(.62, 3.015, .26); blush(.42, .75, 3.0); bumper(.24, 2.86, 2.0, CREAM, .24); bumper(.24, -3.02, 2.0); mirrors(1.04, 1.5, 2.3); wheel(2.1, 1.42); ball(0, 1.24, 2.9, .13, GOLD, (1, 1, .5), 11)
def car_fam():  # open, so everybody can see the family. Seats at x -+.46, z .42 and -.98
    b = body(0, 2.04, .98, 4.56, r=.4, nose=(1.0, 2.25, .16), tail=(-1.7, -2.3, .1), half=1.0, zs=(1.42, -1.42)); cut(b, blank(box, 0, .5, -.36, 1.62, 1.4, 2.6, DARK, .22, seg=4)); arches((1.42, -1.42), .99, 'c+.12')
    box(0, .46, -.36, 1.6, .08, 2.56, '#8a6a58', .03, 3); rim = [(-.84, 1.17, .86), (-.86, 1.18, -.4), (-.84, 1.17, -1.6), (0, 1.18, -1.72), (.84, 1.17, -1.6), (.86, 1.18, -.4), (.84, 1.17, .86)]; tube(rim, .075, CREAM, 3, bres=3, res=6)
    for z in (.42, -.98):
        for x in (-.46, .46): box(x, .54, z+.02, .7, .5, .6, CREAM, .15, 3, .04, .2, 4); box(x, .8, z-.3, .7, .66, .2, CREAM, .1, 3, .04, .2, 4, rot=(-.14, 0, 0)); [tube([(x+k, .92, z-.18), (x+k, 1.2, z-.225), (x+k, 1.4, z-.255)], .012, '#f0d0a8', 3, bres=1, res=2) for k in (-.18, 0, .18)]
    box(0, .84, .92, 1.6, .3, .34, 'c+.2', .12, 11); box(0, .5, -1.1, .3, .84, .7, CREAM, .1, 3, .02); box(0, .5, .3, .24, .4, .8, CREAM, .1, 3, .02); wheel(.72, 1.22, .46, .18); [ball(x, 1.06, .74, .055, c, (1, 1, .5), 11, 10) for x, c in ((-.5, GOLD), (-.3, '#ff6f9f'), (-.1, '#19b5c9'))]
    box(0, 1.1, 1.0, 1.66, .56, .06, 'glass', .025, 11, rot=(-.42, 0, 0)); tube([(-.86, 1.1, 1.08), (-.84, 1.4, .95), (-.7, 1.66, .84), (0, 1.7, .82), (.7, 1.66, .84), (.84, 1.4, .95), (.86, 1.1, 1.08)], .055, 'c+.12', 11, bres=3)
    box(0, 1.14, -1.95, 1.5, .16, .42, CREAM, .08, 3, .02); lamps(.7, .86, 2.2, .24, -2.24, .84); smile(.58, 2.315, .26); blush(.42, .71, 2.3); bumper(.24, 2.18, 1.9); bumper(.24, -2.24, 1.9); handles(1.04, (-.5, .7), .94); seams(1.03, (-.32, .92), .5, 1.08); mirrors(1.0, 1.28, .98); heart(0, 1.06, 2.02, .12, GOLD, .05, 11)
ITEMS = [car_wheel, car_mini, car_taxi, car_flower, car_ice, car_bus, car_fire, car_fam]
if __name__ == '__main__':
    only = sys.argv[1].split(',') if len(sys.argv) > 1 else None; D = json.load(open(F.OUT))
    for fn in ITEMS:
        if not only or fn.__name__ in only: D[fn.__name__] = make(fn)
    json.dump(D, open(F.OUT, 'w'), separators=(',', ':')); print(os.path.getsize(F.OUT)//1024, 'KB')
