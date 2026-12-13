# SEVEN KINGDOMS' pictures in 3D (1.73.0, the owner's theme: the world of A Song Of Ice And Fire). Built in depth
# (neon3d.py), ice against fire: on the left the Wall, a cliff of ice across the North with a castle at its foot and snow
# falling; on the right Dragonstone, a volcanic island burning under an orange sky, two dragons wheeling over it; in the
# middle on a dais the throne of swords; THE GRID as the floor of the throne room. Our own design, drawn from the books'
# descriptions, not from any frame of the series.
#
#   python3 -I tools/expansion_art/sevenkingdoms3d.py <fonts folder> <out folder> [tall|wide]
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
FROST = (255, 214, 226)

CAM, TARGET = (0.0, -30.0, 7.0), (0.0, 100.0, 18.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 640, 550, 760)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 470, 2130, 330, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
hz = v.hz * S
R = random.Random(73)
cx = P((0, 300, 0))[0]          # the picture's middle, where ice meets fire

# ---- the sky: cold and pale to the left, burning to the right, black above ----
for y in range(int(hz) + 1):
    t = max(0.0, min(1.0, (hz - y) / max(1, hz)))
    for x0 in range(0, WS, 8):
        u = x0 / WS
        k = max(0.0, min(1.0, (x0 - cx) / (WS * 0.35) + 0.5))
        lowColour = mix((70, 24, 40), (150, 40, 14), k)
        ad.line([(x0, y), (x0 + 8, y)], fill=mix(lowColour, (5, 1, 4), t ** 0.55))
ad.rectangle([0, hz, WS, HS], fill=(8, 2, 5))
for k in range(220):                                                    # stars over the North only
    x = R.uniform(0, cx * 0.95); y = R.uniform(0, hz * 0.6)
    b = R.uniform(0.3, 1.0); r_ = S * R.uniform(0.5, 1.3)
    gd.ellipse([x - r_, y - r_, x + r_, y + r_], fill=mix(PINK, WHITE, 0.6 * b))
for k in range(3):                                                      # a cold aurora: soft curtains over the North
    top, bottom = [], []
    base = hz * (0.22 + 0.1 * k)
    for i in range(40):
        x = cx * 0.02 + cx * 0.9 * i / 39
        y = base + math.sin(i * 0.18 + k * 1.7) * hz * 0.05
        top.append((x, y - hz * (0.05 + 0.03 * math.sin(i * 0.31 + k))))
        bottom.append((x, y + hz * 0.012))
    hd.polygon(top + bottom[::-1], fill=(60, 22, 44) if k != 1 else (70, 30, 40))
    v.tube(bottom, dim(FROST, 0.18), 0.6, 10)

# ---- the Wall: a cliff of ice across the North, a stair zigzagging up it, a castle at its foot ----
WY = 300
topLine = []
wallFrom = -470 if MODE == 'tall' else -1500
for k in range(int((-30 - wallFrom) / 20) + 1):
    x = wallFrom + k * 20
    topLine.append((x, WY, 150 + 8 * math.sin(k * 1.9) + (6 if k % 3 == 0 else 0)))
topLine.append((-20, WY, 128))
wall = [(wallFrom, WY, 0)] + topLine + [(-20, WY, 0)]
wp = [P(p) for p in wall]
face = [P(p) for p in topLine]
hd.polygon(wp, fill=(70, 34, 52))
ad.polygon(wp, fill=(52, 26, 40)); gd.polygon(wp, fill=(0, 0, 0))
v.tube(face, FROST, 1.6, 12)
for k in range(int((-30 - wallFrom) / 31)):                                  # the ice's crags, running down the face
    x = wallFrom + 15 + k * 31 + R.uniform(-5, 5)
    pts = [(x, WY - 1, 140 + 6 * math.sin(k))]
    for i in range(5):
        pts.append((x + R.uniform(-8, 8), WY - 1, 140 - 28 * (i + 1)))
    v.tube([P(p) for p in pts], dim(FROST if k % 2 else PINK, 0.35), 0.7, 4)
stair = []
for k in range(11):
    stair.append((-120 + (10 if k % 2 else -10), WY - 2, 6 + k * 12))
for k in range(8):                                                      # torches on the stair
    q = P(stair[k + 2]); gd.ellipse([q[0] - 1.4 * S, q[1] - 1.4 * S, q[0] + 1.4 * S, q[1] + 1.4 * S], fill=mix(ORANGE, WHITE, 0.4))
keep = [(-260, WY - 50, 0), (-260, WY - 50, 34), (-245, WY - 50, 34), (-245, WY - 50, 44), (-230, WY - 50, 44),
        (-230, WY - 50, 34), (-190, WY - 50, 34), (-190, WY - 50, 52), (-172, WY - 50, 52), (-172, WY - 50, 0)]
kp = [P(p) for p in keep]
ad.polygon(kp, fill=(10, 2, 6)); gd.polygon(kp, fill=(0, 0, 0)); v.tube(kp, dim(PINK, 0.75), 1.1, 6)
for k in range(6):                                                      # its lit windows
    q = P((-252 + k * 14, WY - 51, 18)); gd.rectangle([q[0] - 1.2 * S, q[1] - 2.0 * S, q[0] + 1.2 * S, q[1] + 2.0 * S], fill=mix(ORANGE, WHITE, 0.3))

# ---- Dragonstone: a volcanic island burning on the right, lava down its flanks, two dragons over it ----
DY = 420
cone = [(40, DY, 0), (160, DY, 100), (215, DY, 180), (255, DY, 192), (295, DY, 178), (360, DY, 90), (520, DY, 0)]
cp = [P(p) for p in cone]
hd.polygon(cp, fill=(120, 40, 10))
ad.polygon(cp, fill=(26, 5, 6)); gd.polygon(cp, fill=(0, 0, 0)); v.tube(cp, dim(RED, 0.8), 1.3, 7)
crater = P((255, DY, 194))
hd.ellipse([crater[0] - 60 * S, crater[1] - 40 * S, crater[0] + 60 * S, crater[1] + 25 * S], fill=(200, 80, 20))
for k in range(4):                                                      # lava rivers
    pts = []
    x0 = 238 + k * 12
    for i in range(12):
        t = i / 11
        pts.append(P((x0 + (k - 1.5) * 60 * t + 6 * math.sin(i * 1.3 + k), DY - 1, 188 * (1 - t))))
    v.tube(pts, dim(ORANGE, 0.9), 1.2, 8)
smoke = [(crater[0] + R.uniform(-20, 20) * S, crater[1] - k * 22 * S) for k in range(8)]
for k, c in enumerate(smoke):
    r_ = (14 + 6 * k) * S
    hd.ellipse([c[0] - r_, c[1] - r_ * 0.7, c[0] + r_, c[1] + r_ * 0.7], fill=(70 - 6 * k, 16, 10))
castle = [(370, DY - 30, 0), (370, DY - 30, 36), (385, DY - 30, 36), (385, DY - 30, 52), (400, DY - 30, 52), (400, DY - 30, 36),
          (430, DY - 30, 36), (430, DY - 30, 0)]
kp = [P(p) for p in castle]
ad.polygon(kp, fill=(10, 2, 5)); gd.polygon(kp, fill=(0, 0, 0)); v.tube(kp, dim(ORANGE, 0.75), 1.0, 6)

def dragon(c, span, col, facing=1, bank=0.12):
    # a dragon in flight seen from below, wings spread: a long neck and head ahead, a whipping tail behind, each wing a
    # membrane between four fingers from the wrist, its trailing edge scalloped between them. `bank` foreshortens one
    # wing (the dragon tilting), `facing` turns it left or right.
    x, y = c
    ang = math.radians(-62 if facing > 0 else 242)
    ca, sa_ = math.cos(ang), math.sin(ang)
    def at(u, w, side=1):
        w = w * side * 1.35 * (1.0 - bank * 0.5 * (1 + side))
        return (x + (u * ca - w * sa_) * span, y + (u * sa_ + w * ca) * span)
    for side in (-1, 1):
        shade = 0.95 if side > 0 else 0.7
        wing = [at(0.10, 0.05, side), at(0.20, 0.40, side), at(0.34, 0.95, side), at(0.12, 0.70, side), at(0.06, 0.88, side),
                at(-0.06, 0.58, side), at(-0.16, 0.70, side), at(-0.17, 0.44, side), at(-0.27, 0.42, side), at(-0.14, 0.05, side)]
        ad.polygon(wing, fill=(12, 2, 5)); gd.polygon(wing, fill=(0, 0, 0))
        v.tube(wing + [wing[0]], dim(col, 0.8 * shade), 0.9, 6)
        for tip in ((0.06, 0.88), (-0.16, 0.70), (-0.27, 0.42)):
            v.tube([at(0.20, 0.40, side), at(tip[0], tip[1], side)], dim(col, 0.45 * shade), 0.5, 3)
    body = [at(0.62, 0.0), at(0.56, 0.035), at(0.45, 0.03), at(0.30, 0.045), at(0.10, 0.07), at(-0.12, 0.06), at(-0.35, 0.03),
            at(-0.60, 0.012), at(-0.80, 0.0), at(-0.60, -0.012), at(-0.35, -0.03), at(-0.12, -0.06), at(0.10, -0.07), at(0.30, -0.045),
            at(0.45, -0.03), at(0.56, -0.035)]
    ad.polygon(body, fill=(12, 2, 5)); gd.polygon(body, fill=(0, 0, 0))
    v.tube(body + [body[0]], col, 1.1, 6)
    v.tube([at(-0.80, 0.0), at(-0.86, 0.05), at(-0.84, -0.04), at(-0.80, 0.0)], col, 0.8, 4)   # the tail's barb
    for horn in (-1, 1):
        v.tube([at(0.56, 0.03 * horn), at(0.50, 0.09 * horn)], dim(col, 0.8), 0.6, 3)

if MODE == 'tall':
    dragon((P((220, DY, 330))[0], P((220, DY, 330))[1]), 150 * S, ORANGE, -1)
    dragon((P((330, DY, 255))[0], P((330, DY, 255))[1]), 75 * S, RED, 1)
else:
    dragon((P((300, DY, 215))[0], P((300, DY, 215))[1]), 95 * S, ORANGE, -1)
    dragon((P((470, DY, 200))[0], P((470, DY, 200))[1]), 55 * S, RED, 1)

# ---- THE GRID: the throne room's floor ----
for k in range(-60, 61):
    v.line3d((k * 6.0, -24.0, 0), (k * 6.0, 330, 0), dim(GRIDC, 0.45), 0.8, 3, steps=30, dimGlow=0.35)
yy = -24.0
while yy < 330:
    v.line3d((-400, yy, 0), (400, yy, 0), dim(GRIDC, 0.45), 0.8, 3, steps=30, dimGlow=0.35); yy += 3.0 * (1 + max(0.0, yy) / 25)

# ---- the throne of swords on its dais, in the middle ----
TY, TX = 60, 0.0
for k in range(4):                                                      # the dais' steps
    w_, z = 40 - 7 * k, k * 3.0
    step = [P((TX - w_, TY - 14 + k * 3, z)), P((TX + w_, TY - 14 + k * 3, z)), P((TX + w_, TY - 14 + k * 3, z + 3)), P((TX - w_, TY - 14 + k * 3, z + 3))]
    ad.polygon(step, fill=(14, 3, 6)); v.tube(step + [step[0]], dim(PINK if k % 2 else ORANGE, 0.7), 1.0, 5)
seatZ = 21.0
back = []                                                               # the back's dark mass, jagged at the top
for k in range(29):
    t = k / 28
    xx = TX - 22 + 44 * t
    zz = seatZ + 10 + 22 * math.sin(math.pi * t) ** 0.8 + R.uniform(-4, 4)
    back.append((xx, TY + 8, zz))
mass = [P((TX - 20, TY + 8, seatZ - 8))] + [P(p) for p in back] + [P((TX + 20, TY + 8, seatZ - 8))]
ad.polygon(mass, fill=(16, 4, 8)); gd.polygon(mass, fill=(0, 0, 0))
blades = 34
for k in range(blades):                                                 # swords, points up, hilts down in the mass
    t = k / (blades - 1)
    xx = TX - 21 + 42 * t + R.uniform(-1.0, 1.0)
    top = seatZ + 10 + 26 * math.sin(math.pi * t) ** 0.8 + R.uniform(-4, 6)
    lean = (t - 0.5) * 0.7 + R.uniform(-0.12, 0.12)
    base = (xx, TY + 8 - R.uniform(0, 2), seatZ - 2 + R.uniform(0, 6))
    tip = (xx + math.sin(lean) * (top - base[2]), base[1], top)
    b0, b1 = P(base), P(tip)
    col = mix(PINK, ORANGE, t)
    ad.line([b0, b1], fill=(20, 5, 8), width=max(2, int(3.4 * S)))
    v.tube([b0, b1], dim(col, 0.95), 1.2, 5)
    gz = base[2] + (tip[2] - base[2]) * 0.18; gx = base[0] + (tip[0] - base[0]) * 0.18
    g0 = P((gx - 1.4, base[1], gz - lean * 1.4)); g1 = P((gx + 1.4, base[1], gz + lean * 1.4))
    v.tube([g0, g1], dim(col, 0.6), 0.6, 2)
seat = [P((TX - 14, TY + 4, seatZ)), P((TX + 14, TY + 4, seatZ)), P((TX + 14, TY + 4, seatZ - 9)), P((TX - 14, TY + 4, seatZ - 9))]
ad.polygon(seat, fill=(10, 2, 5)); v.tube(seat + [seat[0]], dim(ORANGE, 0.85), 1.0, 5)
for side in (-1, 1):                                                    # the arms: blades laid along them, points out
    for j in range(3):
        a0 = P((TX + side * (14 + j), TY + 6, seatZ + 4 + j * 1.5)); a1 = P((TX + side * (22 + j * 2), TY - 8, seatZ + 3 + j))
        v.tube([a0, a1], dim(ORANGE if side > 0 else PINK, 0.85), 0.9, 4)
# light falling on it: cold from the left, hot from the right
lq = P((TX, TY, seatZ + 28))
hd.ellipse([lq[0] - 120 * S, lq[1] - 90 * S, lq[0], lq[1] + 60 * S], fill=(60, 26, 40))
hd.ellipse([lq[0], lq[1] - 90 * S, lq[0] + 120 * S, lq[1] + 60 * S], fill=(90, 30, 10))

# ---- snow on the left, embers on the right, drifting down over everything ----
for k in range(260):
    x = R.uniform(0, cx * 1.02); y = R.uniform(0, HS)
    r_ = S * R.uniform(0.6, 1.6)
    gd.ellipse([x - r_, y - r_, x + r_, y + r_], fill=mix(FROST, WHITE, R.uniform(0.2, 0.7)))
for k in range(200):
    x = R.uniform(cx * 0.98, WS); y = R.uniform(0, HS)
    r_ = S * R.uniform(0.6, 1.5)
    gd.ellipse([x - r_, y - r_, x + r_, y + r_], fill=mix(ORANGE, (255, 200, 120), R.uniform(0.0, 0.6)))

out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('SEVEN KINGDOMS', 'Cinzel%5Bwght%5D.ttf', 92, 100, 'metal', spacing=6, variation=[900])
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_KG.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'KG')
