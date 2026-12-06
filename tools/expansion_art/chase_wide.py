# CHROMEFURY's wide faceplate picture (1.46.0, the owner's design: "take the picture you just did and now use the tron lines and colors
# but keep the shapes"): a war convoy's truck built from 3D boxes and cylinders, projected from a low camera so its
# perspective is true, drawn as black gloss surfaces with neon edges (pink -> red -> orange), a storm wall, pursuers,
# sand spray, sparks and fire from chase_fx.py. Our own design: nothing from any film.
#
#   python3 -I tools/expansion_art/chase_wide.py <fonts folder> <out folder>
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS, OUT = sys.argv[1], sys.argv[2]
src = open(os.path.join(HERE, 'art.py')).read()
src = src[:src.index("for name, fn in BATCH6")]
g = {'__file__': os.path.join(HERE, 'art.py')}
sys.argv = ['art.py', FONTS, OUT]
exec(compile(src, 'art.py', 'exec'), g)
W, H = 2840, 570
K = 0.68
PINK, RED, ORANGE = g['PINK'], g['RED'], g['ORANGE']

S = 2
WS, HS = W * S, H * S
INK = (20, 12, 12)
rnd = random.Random(7)

# ---- palette: the family's hues, flattened and muted as print colour ----
SKY = (205, 78, 66)          # a flat dusty red sky (the reference's flat teal, in our hues)
SKY_LOW = (226, 112, 76)
SAND = (238, 170, 92)
SAND_D = (214, 138, 70)
ROAD = (120, 102, 98)
ROAD_D = (98, 82, 80)
DUST = (250, 226, 190)
DUST_D = (240, 196, 150)
DUST_LINE = (160, 96, 62)
STEEL = [(60, 30, 36), (24, 12, 16), (14, 8, 10)]      # light, mid, shadow
IRON = [(132, 124, 120), (96, 90, 88), (60, 56, 56)]
RUBBER = [(78, 72, 72), (56, 52, 52), (36, 33, 34)]
GLASS = [(150, 30, 70), (46, 6, 20), (30, 4, 14)]
CHROME = [(236, 214, 204), (170, 160, 158), (92, 86, 88)]


# ---- the sky: flat, a lighter band low down, a little print grain ----

# ---- camera ----
C = np.array([19.0, -14.0, 0.3])
T = np.array([0.5, 0.0, 2.6])
f = T - C; f /= np.linalg.norm(f)
rgt = np.cross(f, [0, 0, 1.0]); rgt /= np.linalg.norm(rgt)
up = np.cross(rgt, f)
FOC = 2150 * K * S
CX, CY = 2300 * S, 370 * S
def proj(p):
    v = np.asarray(p, float) - C
    z = v @ f
    return (CX + FOC * (v @ rgt) / z, CY - FOC * (v @ up) / z)
LIGHT = np.array([0.55, -0.35, 0.76]); LIGHT /= np.linalg.norm(LIGHT)

faces = []                     # (group, pts3d, normal, palette, detail)
smooth = set()
def quad(group, pts, pal, detail=None, normal=None):
    pts = [np.asarray(p, float) for p in pts]
    n = normal if normal is not None else np.cross(pts[1] - pts[0], pts[2] - pts[0])
    n = n / (np.linalg.norm(n) + 1e-9)
    faces.append((group, pts, n, pal, detail))
def box(group, x0, x1, y0, y1, z0, z1, pal, details=None):
    details = details or {}
    P = lambda x, y, z: (x, y, z)
    quad(group, [P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], pal, details.get('front'), np.array([1, 0, 0.]))
    quad(group, [P(x0, y1, z0), P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1)], pal, details.get('back'), np.array([-1, 0, 0.]))
    quad(group, [P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], pal, details.get('side'), np.array([0, -1, 0.]))
    quad(group, [P(x1, y1, z0), P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1)], pal, details.get('far'), np.array([0, 1, 0.]))
    quad(group, [P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], pal, details.get('top'), np.array([0, 0, 1.]))
    quad(group, [P(x0, y1, z0), P(x1, y1, z0), P(x1, y0, z0), P(x0, y0, z0)], pal, None, np.array([0, 0, -1.]))
def cyl(group, a, b, radius, n, pal, caps=True, cap_detail=None, ring=None):
    a = np.asarray(a, float); b = np.asarray(b, float)
    ax = b - a; ax /= np.linalg.norm(ax)
    e1 = np.cross(ax, [0, 0, 1.0])
    if np.linalg.norm(e1) < 1e-6: e1 = np.cross(ax, [1.0, 0, 0])
    e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
    pts = lambda c, k: c + radius * (math.cos(2 * math.pi * k / n) * e1 + math.sin(2 * math.pi * k / n) * e2)
    for k in range(n):
        nn = math.cos(2 * math.pi * (k + 0.5) / n) * e1 + math.sin(2 * math.pi * (k + 0.5) / n) * e2
        quad(group, [pts(a, k), pts(b, k), pts(b, k + 1), pts(a, k + 1)], pal, ring, nn); smooth.add(len(faces) - 1)
    if caps:
        faces.append((group, [pts(b, k) for k in range(n)], ax, pal, cap_detail))
        faces.append((group, [pts(a, k) for k in range(n)][::-1], -ax, pal, None))

def uv(face, u, v):            # a point on a quad face, u along its first edge, v up its side
    p = face[1]
    return proj(p[0] + (p[1] - p[0]) * u + (p[3] - p[0]) * v)

hdir = np.array([1.0, 0.6, 0.0]); hdir /= np.linalg.norm(hdir)
hz = (CY - FOC * (hdir @ up) / (hdir @ f)) / S
img = Image.new('RGB', (WS, HS), SKY)
d = ImageDraw.Draw(img)
for y in range(int(hz) - 260, int(hz)):
    t = (y - (hz - 260)) / 260
    c = tuple(int(SKY[i] + (SKY_LOW[i] - SKY[i]) * t) for i in range(3))
    d.line([(0, y * S), (WS, y * S)], fill=c)
# ---- details drawn on faces ----
def grille(fc, dr):
    for i in range(1, 12):
        u = i / 12
        dr.line([uv(fc, u, 0.08), uv(fc, u, 0.92)], fill=INK, width=3 * S)
    dr.line([uv(fc, 0, 0.08), uv(fc, 1, 0.08)], fill=INK, width=3 * S)
    dr.line([uv(fc, 0, 0.92), uv(fc, 1, 0.92)], fill=INK, width=3 * S)
def door(fc, dr):              # the cab's side: windows, a door, rivets
    def poly(pts, fill=None, w=3):
        q = [uv(fc, u, v) for u, v in pts]
        if fill: dr.polygon(q, fill=fill)
        dr.line(q + [q[0]], fill=INK, width=w * S, joint='curve')
    poly([(0.06, 0.55), (0.42, 0.55), (0.42, 0.9), (0.06, 0.9)], GLASS[1])
    poly([(0.5, 0.55), (0.9, 0.55), (0.88, 0.9), (0.5, 0.9)], GLASS[1])
    poly([(0.46, 0.05), (0.95, 0.05), (0.95, 0.93), (0.46, 0.93)], None, 2)
    for k in range(10):
        p = uv(fc, 0.03, 0.1 + 0.08 * k); dr.ellipse([p[0] - 3 * S, p[1] - 3 * S, p[0] + 3 * S, p[1] + 3 * S], fill=INK)
    # glare strokes on the glass
    dr.line([uv(fc, 0.12, 0.62), uv(fc, 0.22, 0.86)], fill=GLASS[0], width=4 * S)
    dr.line([uv(fc, 0.58, 0.62), uv(fc, 0.66, 0.84)], fill=GLASS[0], width=4 * S)
def windscreen(fc, dr):
    q = [uv(fc, u, v) for u, v in [(0.08, 0.5), (0.92, 0.5), (0.9, 0.9), (0.1, 0.9)]]
    dr.polygon(q, fill=GLASS[1]); dr.line(q + [q[0]], fill=INK, width=3 * S, joint='curve')
    m = [uv(fc, 0.5, 0.5), uv(fc, 0.5, 0.9)]; dr.line(m, fill=INK, width=3 * S)
    dr.line([uv(fc, 0.2, 0.56), uv(fc, 0.3, 0.84)], fill=GLASS[0], width=5 * S)
def panels(n, w=2):
    def fn(fc, dr):
        for i in range(1, n):
            dr.line([uv(fc, i / n, 0.0), uv(fc, i / n, 1.0)], fill=INK, width=w * S)
    return fn
def louvres(fc, dr):
    for i in range(8):
        v = 0.25 + 0.06 * i
        dr.line([uv(fc, 0.15, v), uv(fc, 0.55, v)], fill=INK, width=2 * S)
def plowslat(fc, dr):
    for v in (0.15, 0.5, 0.85):
        p = uv(fc, 0.5, v); dr.ellipse([p[0] - 4 * S, p[1] - 4 * S, p[0] + 4 * S, p[1] + 4 * S], fill=INK)

# ---- the rig (x forward towards the viewer's right, y away, z up) ----
# tanker
cyl(1, (-11.5, 0, 3.15), (-0.6, 0, 3.15), 1.45, 28, CHROME, caps=True)
box(1, -11.5, -0.6, -1.0, 1.0, 1.45, 1.9, IRON)                    # its cradle
for x in (-10.5, -7.5, -4.5, -1.6):                                 # bands round it
    cyl(1, (x, 0, 3.15), (x + 0.22, 0, 3.15), 1.5, 28, IRON, caps=False)
box(1, -11.0, -1.0, -0.25, 0.25, 4.6, 4.75, IRON)                   # catwalk on top
# chassis
box(2, -11.8, 6.4, -1.05, 1.05, 0.95, 1.45, IRON)
# stacks behind the cab
for y in (-1.05, 1.05):
    cyl(3, (-0.25, y, 1.45), (-0.25, y, 5.9), 0.2, 14, CHROME, caps=True)
# cab
box(4, -0.2, 3.2, -1.3, 1.3, 1.45, 4.0, STEEL, {'side': door, 'front': windscreen})
box(4, -0.1, 3.0, -1.1, 1.1, 4.0, 4.25, STEEL)                      # roof
# side fuel tank
cyl(5, (0.2, -1.45, 1.25), (2.6, -1.45, 1.25), 0.42, 18, CHROME, caps=True)
# hood and engine
box(6, 3.2, 6.2, -1.05, 1.05, 1.45, 2.85, STEEL, {'side': louvres, 'front': grille, 'top': panels(3)})
box(7, 4.0, 5.3, -0.55, 0.55, 2.85, 3.35, IRON)                     # the blower
box(7, 4.2, 5.1, -0.4, 0.4, 3.35, 3.55, CHROME)                     # its scoop
for y in (-0.3, 0.0, 0.3):
    cyl(7, (4.95, y, 3.55), (5.35, y, 3.95), 0.11, 10, CHROME, caps=True)
for y in (-0.9, 0.9):                                               # headlamps
    cyl(8, (6.2, y, 2.55), (6.38, y, 2.55), 0.2, 14, CHROME, caps=True)
# wheels (only the near ones show)
def tread(fc, dr):
    pass
def hub(x, y, rad):
    def fn(fc, dr):
        def ring(rr, fill=None, w=2):
            q = [proj((x + rr * math.cos(a), y, rad + rr * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 40)]
            if fill: dr.polygon(q, fill=fill)
            dr.line(q, fill=INK, width=int(w * S), joint='curve')
        for k in range(30):        # tread blocks round the sidewall's edge
            a = 2 * math.pi * k / 30
            dr.line([proj((x + rad * 0.86 * math.cos(a), y, rad + rad * 0.86 * math.sin(a))),
                     proj((x + rad * math.cos(a + 0.05), y, rad + rad * math.sin(a + 0.05)))], fill=INK, width=2 * S)
        ring(rad * 0.62, STEEL[1], 3)
        ring(rad * 0.48, None, 2)
        ring(rad * 0.2, STEEL[0], 2)
        for k in range(8):
            a = 2 * math.pi * k / 8 + 0.2
            p = proj((x + rad * 0.34 * math.cos(a), y, rad + rad * 0.34 * math.sin(a)))
            dr.ellipse([p[0] - 3 * S, p[1] - 3 * S, p[0] + 3 * S, p[1] + 3 * S], fill=INK)
        q = [proj((x + rad * 0.55 * math.cos(a), y, rad + rad * 0.55 * math.sin(a))) for a in np.linspace(2.0, 3.0, 8)]
        dr.line(q, fill=STEEL[0], width=3 * S)
    return fn
for x in (4.6, 0.9, -5.0, -6.6, -9.2, -10.8):
    rad = 1.0 if x > 0 else 0.92
    cyl(9 if x > 2 else 8.5, (x, -1.0, rad), (x, -1.55, rad), rad, 30, RUBBER, caps=True, ring=tread, cap_detail=hub(x, -1.55, rad))
    if x > 0:                      # a fender arch over the front wheels
        arch = [(x + 1.25 * math.cos(a), -1.62, 1.0 + 1.25 * math.sin(a)) for a in np.linspace(0.1, math.pi - 0.1, 12)]
        for k in range(len(arch) - 1):
            a0, a1 = np.array(arch[k]), np.array(arch[k + 1])
            quad(9.5, [a0, a1, a1 + [0, 0.75, 0], a0 + [0, 0.75, 0]], STEEL, None,
                 np.array([0.2 * (a0[0] + a1[0]) / 2 - 0.2 * x, -0.2, 1.0]))
            quad(9.5, [a0 + [0, 0, 0], a0 + [0, 0, 0.12], a1 + [0, 0, 0.12], a1], STEEL, None, np.array([0, -1.0, 0]))
box(8, 6.2, 6.5, -1.3, 1.3, 1.25, 1.6, IRON)                       # bumper
box(4, 2.9, 3.25, -1.4, 1.4, 3.95, 4.1, IRON)                       # visor
box(4, 1.6, 1.75, -1.75, -1.3, 2.9, 3.0, IRON)                      # mirror arm
box(4, 1.5, 1.85, -1.85, -1.75, 2.6, 3.3, CHROME)                   # mirror
box(5, 0.4, 2.4, -1.5, -1.3, 0.9, 1.0, IRON)                        # step
# the plow: slanted slats on arms
for i in range(7):
    y0 = -1.7 + i * 0.5
    prof = [(8.3, 0.15), (7.95, 0.7), (7.4, 1.4), (7.05, 2.3)]
    for k in range(3):
        (xa, za), (xb, zb) = prof[k], prof[k + 1]
        quad(10, [(xa, y0, za), (xa, y0 + 0.44, za), (xb, y0 + 0.44, zb), (xb, y0, zb)], IRON, plowslat if k == 1 else None,
             np.array([zb - za, 0, xa - xb]))
        quad(10, [(xa, y0, za), (xb, y0, zb), (xb - 0.1, y0, zb), (xa - 0.1, y0, za)], IRON, None, np.array([0, -1.0, 0]))
box(10, 6.2, 7.2, -0.9, -0.7, 0.9, 1.3, IRON)                       # arms
box(10, 6.2, 7.2, 0.7, 0.9, 0.9, 1.3, IRON)
box(10, 6.8, 7.1, -1.8, 1.8, 2.3, 2.5, IRON)                       # top bar
for i in range(8):                                                  # spikes along it
    y = -1.6 + i * 0.46
    b = [(7.0, y - 0.1, 2.5), (7.0, y + 0.1, 2.5), (7.0, y + 0.1, 2.7), (7.0, y - 0.1, 2.7)]
    tip = (7.5, y, 3.4)
    faces.append((11, [np.array(b[0]), np.array(b[1]), np.array(tip)], np.array([0.3, 0, -1.]), CHROME, None))
    faces.append((11, [np.array(b[0]), np.array(tip), np.array(b[3])], np.array([0.3, -1, 0.]), CHROME, None))
    faces.append((11, [np.array(b[3]), np.array(tip), np.array(b[2])], np.array([0.3, 0, 1.]), CHROME, None))
# poles on the tanker
pole_tops = []
for x, h in ((-9.8, 9.3), (-3.2, 8.4)):
    cyl(0.5, (x, 0.3, 4.4), (x, 0.3, h), 0.05, 6, IRON, caps=False)
    pole_tops.append((x, 0.3, h))


# ======== the Tron rendering: black gloss surfaces, neon edges, glow, the grid ========
from PIL import ImageChops
mix, hue, dim, WHITE, GRIDC = g['mix'], g['hue'], g['dim'], g['WHITE'], g['GRIDC']
def neon(x):                   # pink -> red -> orange across the chase's part of the panel
    return hue(min(1.0, max(0.0, (x - 0.52 * WS) / (0.48 * WS))))
art = Image.new('RGB', (WS, HS)); ad = ImageDraw.Draw(art)
glow = Image.new('RGB', (WS, HS)); gd = ImageDraw.Draw(glow)
halo = Image.new('RGB', (WS, HS)); hd = ImageDraw.Draw(halo)

# sky: near black at the top, a deep red haze down to the horizon, a few stars
hzS = int(hz * S)
for y in range(hzS):
    ad.line([(0, y), (WS, y)], fill=mix((6, 0, 4), (80, 8, 24), (y / hzS) ** 3))
rs = random.Random(4)
for _ in range(900):
    x, y, b = rs.randint(0, WS), rs.randint(0, hzS - 60), rs.random()
    c = mix((0, 0, 0), mix(WHITE, neon(x), 0.5), 0.25 + 0.75 * b * b)
    ad.ellipse([x - S, y - S, x + S, y + S], fill=c)
# the floor: dark, the grid in the camera's own perspective
for y in range(hzS, HS):
    ad.line([(0, y), (WS, y)], fill=mix((26, 0, 9), (5, 0, 2), (y - hzS) / (HS - hzS)))
def gline(p0, p1, col, w):
    a, b = np.array(p0, float), np.array(p1, float)
    pts = [proj(a + (b - a) * t) for t in np.linspace(0, 1, 80) if (a + (b - a) * t - C) @ f > 1.0]
    if len(pts) > 1: ad.line(pts, fill=col, width=w)
for k in range(-30, 9):
    x = k * 3.0
    gline((x, -40, 0), (x, 200, 0), GRIDC, 3 * S)
for k in range(-14, 60):
    y = k * 3.0
    dist = abs(y + 14) + 1
    gline((-300, y, 0), (17, y, 0), dim(GRIDC, max(0.45, min(1, 40 / dist))), 3 * S)
gd.line([(0, hzS), (WS, hzS)], fill=PINK, width=8 * S)

def scallops(cx, cy, w, h, n, seed):
    rr = random.Random(seed); m = Image.new('L', (WS, HS)); md = ImageDraw.Draw(m)
    circles = []
    for _ in range(n):
        x = cx + rr.uniform(-w / 2, w / 2); top = cy - h * (1 - ((x - cx) / (w / 2)) ** 2) ** 0.5 * rr.uniform(0.7, 1.0)
        rad = rr.uniform(0.11, 0.2) * h
        y = rr.uniform(top + rad, cy)
        circles.append((x, y, rad))
    for x, y, rad in circles:
        md.ellipse([(x - rad) * S, (y - rad) * S, (x + rad) * S, (y + rad) * S], fill=255)
    ImageDraw.Draw(m).rectangle([0, int((hz + 18) * S), WS, HS], fill=0)
    return m, circles
# lightning in the sky, as the bank's picture has
rb = random.Random(9)
for x0, y0, x1, y1 in ((1660, 16, 1720, 210), (2240, 8, 2190, 170), (2670, 12, 2710, 200)):
    pts = [(x0 * S, y0 * S)]
    for k in range(1, 10):
        t = k / 9; pts.append(((x0 + (x1 - x0) * t + rb.uniform(-28, 28)) * S, (y0 + (y1 - y0) * t) * S))
    c = neon(pts[0][0])
    gd.line(pts, fill=c, width=7 * S, joint='curve'); ad.line(pts, fill=mix(c, WHITE, 0.6), width=2 * S, joint='curve')
    k = rb.randint(3, 5); fork = [pts[k], (pts[k][0] + rb.uniform(-90, 90) * S, pts[k][1] + 80 * S)]
    gd.line(fork, fill=dim(c, 0.7), width=5 * S); ad.line(fork, fill=mix(c, WHITE, 0.4), width=S)
    hd.ellipse([(x0 - 100) * S, (y0 - 60) * S, (x0 + 100) * S, (y0 + 140) * S], fill=dim(c, 0.25))
exec(open(os.path.join(HERE, 'chase_fx.py')).read())
fx_storm(1640, 2860, 6)
# the dust cloud, as glowing outlines over a dark maroon body
cm, circles = scallops(2600, hz + 24, 520, 512, 110, 3)
art.paste(Image.new('RGB', (WS, HS), (40, 6, 14)), (0, 0), cm)
sm = Image.new('L', (WS, HS)); smd = ImageDraw.Draw(sm)
for x, y, rad in circles:
    if y > hz - 56:
        rr = rad * 0.85; smd.ellipse([(x - rr) * S, (y - rr + 24) * S, (x + rr) * S, (y + rr + 24) * S], fill=255)
sm = Image.fromarray(np.minimum(np.asarray(sm), np.asarray(cm)))
art.paste(Image.new('RGB', (WS, HS), (22, 3, 8)), (0, 0), sm)
edge = np.asarray(cm.filter(ImageFilter.MaxFilter(5)), np.int16) - np.asarray(cm, np.int16)
em = Image.fromarray(np.clip(edge, 0, 255).astype(np.uint8))
art.paste(Image.new('RGB', (WS, HS), mix(ORANGE, WHITE, 0.25)), (0, 0), em)
glow.paste(Image.new('RGB', (WS, HS), ORANGE), (0, 0), em.filter(ImageFilter.MaxFilter(5)))
for x, y, rad in circles[::3]:
    box_ = [(x - rad) * S, (y - rad) * S, (x + rad) * S, (y + rad) * S]
    ad.arc(box_, 200, 290, fill=dim(ORANGE, 0.75), width=2 * S)
    gd.arc(box_, 200, 290, fill=dim(ORANGE, 0.5), width=4 * S)
hd.ellipse([2360 * S, (hz - 400) * S, 2840 * S, (hz + 60) * S], fill=(90, 26, 10))
# the convoy far off: dark shapes lit at the edge
for i in range(9):
    x = 2480 + i * 26; y = hz + 4 + i * 1.2; s_ = 7 + i * 0.4
    r_ = [(x - s_) * S, (y - s_ * 0.7) * S, (x + s_) * S, (y + s_ * 0.2) * S]
    ad.rounded_rectangle(r_, radius=3 * S, fill=(8, 2, 4), outline=neon(x * S), width=S)

fx_streaks()
fx_pursuer(-10.9, -3.8, -15, 'buggy')
fx_pursuer(-24.2, -4.9, -15, 'spiker')
fx_pursuer(-53.7, 5.9, -15, 'bike')
fx_pursuer(-47.5, -5.8, -15, 'buggy')
fx_pursuer(-97.7, 5.8, -15, 'spiker')
# the rig: each face black gloss (a little light by how it faces), its edges a neon tube
rig = Image.new('RGBA', (WS, HS), (0, 0, 0, 0)); rd = ImageDraw.Draw(rig)
rglow = Image.new('RGB', (WS, HS)); rgd = ImageDraw.Draw(rglow)
order = sorted(range(len(faces)), key=lambda i: (faces[i][0], -np.linalg.norm(np.mean(faces[i][1], 0) - C)))
DETAIL = None
class GlowPen:                 # details drawn into the glow: lines only, no filled shapes
    def __init__(self, d): self.d = d
    def line(self, *a, **k): self.d.line(*a, **k)
    def arc(self, *a, **k): self.d.arc(*a, **k)
    def polygon(self, *a, **k): pass
    def ellipse(self, *a, **k): pass
gpen = GlowPen(rgd)
for i in order:
    grp, pts, n, pal, det = faces[i]
    cen = np.mean(pts, 0)
    if n @ (C - cen) <= 0: continue
    q = [proj(p) for p in pts]
    sx = np.mean([p[0] for p in q])
    lam = max(0.0, n @ LIGHT)
    base = 10 + 30 * lam
    col = (int(base * 1.1), int(base * 0.55), int(base * 0.65))
    if pal is CHROME:          # chrome: the dark sky mirrored, a pink streak where it faces up a little
        col = (170, 24, 70) if 0.15 < n[2] < 0.4 else ((34, 22, 30) if n[2] > 0.4 else (12, 6, 9))
    if pal is RUBBER: col = (8, 6, 7)
    if pal is GLASS: col = (40, 4, 16)
    rd.polygon(q, fill=col + (255,))
    rgd.polygon(q, fill=(70, 8, 28) if (pal is CHROME and 0.15 < n[2] < 0.4) else (0, 0, 0))     # a face hides the glow of what's behind it
    nc = neon(sx)
    if i in smooth:            # a cylinder's facets: only its ends are drawn, no seams
        for a_, b_ in ((q[3], q[0]), (q[1], q[2])):
            rd.line([a_, b_], fill=mix(nc, WHITE, 0.3) + (255,), width=int(1.5 * S))
            rgd.line([a_, b_], fill=dim(nc, 0.8), width=4 * S)
    else:
        rd.line(q + [q[0]], fill=mix(nc, WHITE, 0.3) + (255,), width=int(1.5 * S), joint='curve')
        rgd.line(q + [q[0]], fill=dim(nc, 0.7), width=4 * S, joint='curve')
    if det:
        INK = mix(nc, WHITE, 0.2); det(faces[i], rd)
        INK = dim(nc, 0.5); det(faces[i], gpen)
INK = (20, 12, 12)
# the whole rig's outline glows brightest
a = rig.split()[3]
big = a.filter(ImageFilter.MaxFilter(2 * 2 * S + 1))
outl = Image.fromarray(np.clip(np.asarray(big, np.int16) - np.asarray(a, np.int16), 0, 255).astype(np.uint8))
cols = Image.new('RGB', (WS, HS)); cd = ImageDraw.Draw(cols)
for x in range(0, WS, 4): cd.line([(x, 0), (x, HS)], fill=neon(x), width=4)
# reflection on the floor: the rig mirrored, faint
refl = rig.transpose(Image.FLIP_TOP_BOTTOM)
ground_y = proj((0, -1.55, 0.0))[1]
off = int(2 * ground_y - HS)
rgb = Image.composite(refl.convert('RGB'), Image.new('RGB', (WS, HS)), refl.split()[3])
art.paste(ImageChops.add(Image.new('RGB', (WS, HS)), rgb).point(lambda v: v // 5), (0, off), refl.split()[3].point(lambda v: v // 3))
art.paste(rig, (0, 0), rig)
art.paste(cols, (0, 0), outl)
glow = Image.composite(Image.new('RGB', (WS, HS)), glow, a)   # the cloud's glow hidden behind the rig
glow = ImageChops.add(glow, rglow)
glow.paste(cols, (0, 0), outl.filter(ImageFilter.MaxFilter(5)))
# headlamps, flames, pennants
for y in (-0.9, 0.9):
    p = proj((6.4, y, 2.55))
    ad.ellipse([p[0] - 9 * S * K, p[1] - 9 * S * K, p[0] + 9 * S * K, p[1] + 9 * S * K], fill=WHITE)
    hd.ellipse([p[0] - 60 * S * K, p[1] - 60 * S * K, p[0] + 60 * S * K, p[1] + 60 * S * K], fill=(120, 60, 40))
fx_spray()
fx_flames()
for x, y, h in pole_tops:
    p0 = proj((x, y, h)); p1 = proj((x, y, h - 1.0)); tip = proj((x - 1.6, y, h - 0.35))
    ad.polygon([p0, tip, p1], fill=(30, 6, 10))
    nc = neon(p0[0])
    ad.line([p0, tip, p1], fill=mix(nc, WHITE, 0.3), width=2 * S); gd.line([p0, tip, p1], fill=nc, width=5 * S)

gl = ImageChops.add(glow.filter(ImageFilter.GaussianBlur(30)), glow.filter(ImageFilter.GaussianBlur(9)))
out = ImageChops.add(ImageChops.add(art, gl), glow.point(lambda v: v // 2))
out = ImageChops.add(out, halo.filter(ImageFilter.GaussianBlur(80)))

WIDE = os.path.join(HERE, 'wide.py')
wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
w = {'__file__': WIDE}
sys.argv = ['wide.py', FONTS, OUT]
exec(compile(wsrc, 'wide.py', 'exec'), w)
call = ('title', ('CHROMEFURY', 'RubikDirt-Regular.ttf', 140, 120, 'metal'), {})
back = np.asarray(out.resize((2840, 570), Image.LANCZOS), np.float32)
w['finish'](back, w['wideTitle'](call), 'CF')
