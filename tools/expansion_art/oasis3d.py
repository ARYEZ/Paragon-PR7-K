# OASIS' pictures in 3D (1.74.0, the owner's theme: Ready Player One). Built in depth (neon3d.py), the two worlds: on
# the left the Stacks, towers of trailers piled on scaffolding, a few windows lit; in the middle the OASIS opening over
# them, floating worlds with rings, the Distracted Globe (the zero-gravity club, a vast wireframe sphere) with dancers
# floating weightless round it, and the Easter egg glowing on the horizon; on THE GRID a racing car with its light trail
# heading for it. Our own design, not from any frame of the film.
#
#   python3 -I tools/expansion_art/oasis3d.py <fonts folder> <out folder> [tall|wide]
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS, OUT = sys.argv[1], sys.argv[2]
MODE = sys.argv[3] if len(sys.argv) > 3 else 'tall'
src = open(os.path.join(HERE, 'art.py')).read()
src = src[:src.index("for name, fn in BATCH6")]
g = {'__file__': os.path.join(HERE, 'art.py')}
sys.argv = ['art.py', FONTS, OUT]
exec(compile(src, 'art.py', 'exec'), g)
sys.path.insert(0, HERE)
from neon3d import View
mix, dim, WHITE = g['mix'], g['dim'], g['WHITE']
PINK, RED, ORANGE, GRIDC = g['PINK'], g['RED'], g['ORANGE'], g['GRIDC']

CAM, TARGET = (0.0, -30.0, 7.0), (0.0, 100.0, 18.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 640, 550, 760)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 470, 2130, 330, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
hz = v.hz * S
R = random.Random(74)

def dot(p, r, col, layer=None):
    (layer or gd).ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)

# ---- the sky: the OASIS' night, a magenta glow low down, black above, stars ----
for y in range(int(hz) + 1):
    t = max(0.0, min(1.0, (hz - y) / max(1, hz)))
    ad.line([(0, y), (WS, y)], fill=mix((120, 26, 60), (5, 1, 6), t ** 0.5))
ad.rectangle([0, hz, WS, HS], fill=(8, 2, 6))
for k in range(320):
    x = R.uniform(0, WS); y = R.uniform(0, hz * 0.75)
    dot((x, y), S * R.uniform(0.5, 1.3), mix(PINK, WHITE, R.uniform(0.3, 0.8)))

# ---- floating worlds: planets with rings, high over everything ----
def planet(c, r, col, ring=True, tilt=0.25):
    hd.ellipse([c[0] - r * 2.2, c[1] - r * 2.2, c[0] + r * 2.2, c[1] + r * 2.2], fill=dim(col, 0.35))
    ad.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=(14, 3, 8)); gd.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=(0, 0, 0))
    pts = [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 60)]
    v.tube(pts, col, 1.2, 7)
    for k in range(3):                                                  # its continents as arcs
        a0 = R.uniform(0, 2 * math.pi)
        arc = [(c[0] + r * 0.7 * math.cos(a0 + t) * (0.6 + 0.3 * k / 3), c[1] + r * 0.5 * math.sin(a0 + t)) for t in np.linspace(0, 1.4, 12)]
        v.tube(arc, dim(col, 0.4), 0.6, 3)
    if ring:
        rx, ry = r * 1.9, r * 1.9 * tilt
        front = [(c[0] + rx * math.cos(a), c[1] + ry * math.sin(a)) for a in np.linspace(0, math.pi, 40)]
        back = [(c[0] + rx * math.cos(a), c[1] + ry * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 40)]
        v.tube(back, dim(col, 0.35), 0.7, 4)
        v.tube(front, dim(col, 0.9), 1.1, 6)

if MODE == 'tall':
    planet((WS * 0.78, HS * 0.13), 58 * S, ORANGE)
    planet((WS * 0.22, HS * 0.09), 26 * S, PINK, tilt=0.35)
    planet((WS * 0.55, HS * 0.05), 14 * S, RED, ring=False)
else:
    planet((WS * 0.70, HS * 0.20), 44 * S, ORANGE)
    planet((WS * 0.93, HS * 0.15), 22 * S, RED, tilt=0.35)
    planet((WS * 0.52, HS * 0.10), 12 * S, PINK, ring=False)

# ---- the Easter egg, glowing on the horizon straight ahead ----
egg = P((0, 600, 32))
er = 30 * S if MODE == 'tall' else 22 * S
hd.ellipse([egg[0] - er * 4, egg[1] - er * 4, egg[0] + er * 4, egg[1] + er * 3], fill=(200, 110, 40))
pts = [(egg[0] + er * 0.78 * math.cos(a) * (1.0 - 0.18 * math.sin(a)), egg[1] + er * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 60)]
ad.polygon(pts, fill=(60, 26, 10)); gd.polygon(pts, fill=(0, 0, 0))
v.tube(pts, mix(ORANGE, WHITE, 0.4), 1.6, 12)
for k in range(12):                                                     # its rays
    a = 2 * math.pi * k / 12
    v.tube([(egg[0] + er * 1.3 * math.cos(a), egg[1] + er * 1.3 * math.sin(a)), (egg[0] + er * 2.4 * math.cos(a), egg[1] + er * 2.4 * math.sin(a))],
           dim(ORANGE, 0.5), 0.6, 4)

# ---- the Distracted Globe: a vast wireframe sphere floating over the OASIS, dancers weightless round it ----
GC = (150, 420, 150) if MODE == 'tall' else (230, 420, 120)
GR = 70 if MODE == 'tall' else 60
c2 = P(GC)
rp = v.px(GR, GC)
hd.ellipse([c2[0] - rp * 1.6, c2[1] - rp * 1.6, c2[0] + rp * 1.6, c2[1] + rp * 1.6], fill=(110, 26, 60))
ad.ellipse([c2[0] - rp, c2[1] - rp, c2[0] + rp, c2[1] + rp], fill=(12, 2, 8)); gd.ellipse([c2[0] - rp, c2[1] - rp, c2[0] + rp, c2[1] + rp], fill=(0, 0, 0))
for k in range(1, 6):                                                   # its latitudes
    lat = -math.pi / 2 + math.pi * k / 6
    y_ = c2[1] - rp * math.sin(lat); rx = rp * math.cos(lat)
    v.tube([(c2[0] + rx * math.cos(a), y_ + rx * 0.18 * math.sin(a)) for a in np.linspace(0, math.pi, 30)], dim(PINK, 0.75), 0.8, 5)
for k in range(7):                                                      # its longitudes
    ph = math.pi * k / 7
    v.tube([(c2[0] + rp * math.sin(t) * math.cos(ph), c2[1] - rp * math.cos(t)) for t in np.linspace(0, math.pi, 30)], dim(RED, 0.7), 0.8, 5)
v.tube([(c2[0] + rp * math.cos(a), c2[1] + rp * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 70)], PINK, 1.4, 9)

def dancer(p, size, col, turn):
    # a figure floating weightless, arms and legs spread, turned at an angle
    x, y = p
    rot = lambda dx, dy: (x + dx * math.cos(turn) - dy * math.sin(turn), y + dx * math.sin(turn) + dy * math.cos(turn))
    head = rot(0, -size * 0.75)
    hd_r = size * 0.16
    gd.ellipse([head[0] - hd_r, head[1] - hd_r, head[0] + hd_r, head[1] + hd_r], fill=dim(col, 0.9))
    hip = rot(0, size * 0.3)
    v.tube([rot(0, -size * 0.55), hip], col, 0.9, 4)
    for side in (-1, 1):
        v.tube([rot(0, -size * 0.35), rot(side * size * 0.55, -size * 0.75)], col, 0.8, 3)
        v.tube([hip, rot(side * size * 0.4, size * 0.85)], col, 0.8, 3)

for k in range(14):
    a = 2 * math.pi * k / 14 + R.uniform(-0.15, 0.15)
    rr = rp * R.uniform(1.15, 1.55)
    p = (c2[0] + rr * math.cos(a), c2[1] + rr * math.sin(a) * 0.8)
    dancer(p, S * R.uniform(7, 12), mix(PINK, ORANGE, R.uniform(0, 1)), R.uniform(-1.5, 1.5))

# ---- the Stacks on the left: towers of trailers piled on scaffolding, a few windows lit ----
def stack(x, y, levels, w=14.0, h=4.2):
    for k in range(levels):
        z = k * (h + 0.8)
        off = R.uniform(-2.5, 2.5)
        box = [P((x - w / 2 + off, y, z)), P((x + w / 2 + off, y, z)), P((x + w / 2 + off, y, z + h)), P((x - w / 2 + off, y, z + h))]
        ad.polygon(box, fill=(16, 4, 9)); gd.polygon(box, fill=(0, 0, 0))
        v.tube(box + [box[0]], dim(PINK, 0.55 + 0.35 * (k % 2)), 0.7, 3)
        for j in range(3):                                              # windows, a few lit
            if R.random() < 0.35:
                q = P((x - w / 2 + off + 2.5 + j * 4.2, y - 0.2, z + h * 0.55))
                gd.rectangle([q[0] - 1.1 * S, q[1] - 0.8 * S, q[0] + 1.1 * S, q[1] + 0.8 * S], fill=mix(ORANGE, WHITE, 0.35))
    # the scaffolding's poles either side
    for side in (-1, 1):
        v.line3d((x + side * w * 0.6, y, 0), (x + side * w * 0.6, y, levels * (h + 0.8)), dim(RED, 0.6), 0.6, 3)
    for k in range(0, levels, 2):
        z = k * (h + 0.8)
        v.line3d((x - w * 0.6, y, z), (x + w * 0.6, y, z + h + 0.8), dim(RED, 0.4), 0.5, 2)

stacks = [(-70, 110, 14), (-52, 150, 18), (-92, 180, 20), (-36, 210, 12), (-110, 260, 24), (-70, 300, 22)]
if MODE == 'wide':
    stacks += [(-150, 140, 16), (-190, 200, 22), (-240, 260, 18), (-130, 330, 26)]
for x, y, n in sorted(stacks, key=lambda s: -s[1]):
    stack(x, y, n)

# ---- THE GRID: the road into the OASIS ----
for k in range(-60, 61):
    v.line3d((k * 6.0, -24.0, 0), (k * 6.0, 600, 0), dim(GRIDC, 0.45), 0.8, 3, steps=30, dimGlow=0.35)
yy = -24.0
while yy < 600:
    v.line3d((-400, yy, 0), (400, yy, 0), dim(GRIDC, 0.45), 0.8, 3, steps=30, dimGlow=0.35); yy += 3.0 * (1 + max(0.0, yy) / 25)

# ---- a racing car on the grid, its light trail streaming back towards us ----
CY_ = 24.0
CXc = 4.5
for side, col in ((-1, PINK), (1, ORANGE)):                             # the trail from its tail lights
    v.line3d((CXc + side * 2.0, CY_ - 3.2, 1.0), (CXc + side * 2.0 - 4.0, -26, 1.0), col, 2.2, 12, steps=40)
# the body: a low wedge, its nose dipping away from us, a cabin of glass on top
y0, y1 = CY_ - 3.2, CY_ + 5.5
body = [(CXc - 2.6, y0, 0.3), (CXc + 2.6, y0, 0.3), (CXc + 2.6, y0, 1.6), (CXc - 2.6, y0, 1.6)]
nose = [(CXc - 2.4, y1, 0.3), (CXc + 2.4, y1, 0.3), (CXc + 2.4, y1, 0.8), (CXc - 2.4, y1, 0.8)]
v.face(1, body, (0, -1, 0))
v.face(1, [body[3], body[2], nose[2], nose[3]], (0, -0.3, 1))
v.face(1, [body[1], nose[1], nose[2], body[2]], (1, 0, 0))
v.face(1, [nose[0], body[0], body[3], nose[3]], (-1, 0, 0))
cab = [(CXc - 1.7, y0 + 1.2, 1.55), (CXc + 1.7, y0 + 1.2, 1.55), (CXc + 1.3, y0 + 3.0, 2.5), (CXc - 1.3, y0 + 3.0, 2.5)]
v.face(1, cab, (0, -1, 0.6))
v.face(1, [cab[3], cab[2], (CXc + 1.2, y0 + 5.0, 1.2), (CXc - 1.2, y0 + 5.0, 1.2)], (0, 0.3, 1))
v.render_faces()
for side in (-1, 1):
    q = P((CXc + side * 2.0, y0 - 0.05, 1.0)); dot(q, 3.0 * S, mix(RED, WHITE, 0.4))

out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('OASIS', 'Audiowide-Regular.ttf', 150, 96, 'stripe', spacing=18)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_OA.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'OA')
