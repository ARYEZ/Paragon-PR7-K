# RAPTURE's pictures in 3D (1.64.0, the owner's theme and name: the faithful vanishing in an instant and the world
# left behind living through the end of days). A town at night on the grid, a church in its middle; from its streets
# and roofs, beams of light rise into a break in the storm clouds high above, where a ring of light opens; across the
# sky an arc of seven seals, the first broken open and blazing, the rest still shut; on the right, burning stars fall
# towards the town. Our own design: no book's cover, characters, places or marks.
#
#   python3 -I tools/expansion_art/rapture3d.py <fonts folder> <out folder> [tall|wide]
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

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
mix, dim, hue, WHITE = g['mix'], g['dim'], g['hue'], g['WHITE']
PINK, RED, ORANGE, GRIDC = g['PINK'], g['RED'], g['ORANGE'], g['GRIDC']

CAM, TARGET = (0.0, -10.0, 7.0), (0.0, 100.0, 18.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 700, 550, 800)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 420, 2130, 400, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
HZ = int(v.hz * S)
FAR = 150.0

# ---- a storm sky, a break in it high above the church ----
for y in range(HS):
    if y < HZ:
        t = (y / HZ) ** 1.4
        ad.line([(0, y), (WS, y)], fill=mix((5, 1, 4), (70, 14, 22), t))
    else:
        t = min(1.0, (y - HZ) / (HS - HZ)); ad.line([(0, y), (WS, y)], fill=mix((22, 5, 8), (3, 1, 2), t ** 0.5))
OPEN = (P((0.0, 110.0, 0.0))[0], int(HZ * (0.6 if MODE == 'tall' else 0.48)))
orx = int((170 if MODE == 'tall' else 130) * S); ory = int(orx * 0.45)
rc = random.Random(9)
for _ in range(90 if MODE == 'tall' else 200):               # cloud banks, darker away from the break
    x = rc.uniform(-0.1, 1.1) * WS; y = rc.uniform(0.02, 0.75) * HZ
    d = math.hypot((x - OPEN[0]) / (orx * 2.2), (y - OPEN[1]) / (ory * 3.0))
    if d < 1.0:
        continue
    w = rc.uniform(120, 340) * S; h = w * rc.uniform(0.15, 0.3)
    lit = max(0.0, 1.0 - (d - 1.0) / 2.5)
    ad.ellipse([x - w, y - h, x + w, y + h], fill=mix((14, 3, 8), (90, 20, 30), 0.25 * lit))
    if lit > 0.4:
        gd.ellipse([x - w, y - h * 0.4, x + w, y + h * 0.4], fill=dim(RED, 0.25 * lit))
for k in range(6, 0, -1):                                    # the ring of light where the clouds part
    f = k / 6.0
    hd.ellipse([OPEN[0] - orx * (1 + f), OPEN[1] - ory * (1 + f), OPEN[0] + orx * (1 + f), OPEN[1] + ory * (1 + f)], fill=dim(ORANGE, 0.25 * (1.2 - f)))
skyAt = mix((5, 1, 4), (70, 14, 22), (OPEN[1] / HZ) ** 1.4)
for k in range(60, 0, -1):                                   # light where the clouds part, fading into the sky: no edge
    f = k / 60.0
    col = mix(skyAt, mix(ORANGE, (255, 232, 196), 0.7), (1.0 - f) ** 2.2)
    ad.ellipse([OPEN[0] - orx * 1.6 * f, OPEN[1] - ory * 1.6 * f, OPEN[0] + orx * 1.6 * f, OPEN[1] + ory * 1.6 * f], fill=col)
for k in range(8, 0, -1):
    f = k / 8.0
    gd.ellipse([OPEN[0] - orx * f, OPEN[1] - ory * f, OPEN[0] + orx * f, OPEN[1] + ory * f], fill=dim(ORANGE, 0.12 + 0.5 * (1 - f)))

# ---- the town: low houses and blocks, a church with a steeple in the middle ----
BEAMS = []
x = -170.0 if MODE == 'tall' else -560.0
right = 170.0 if MODE == 'tall' else 300.0
rt = random.Random(23)
while x < right:
    w = rt.uniform(5, 11); h = rt.uniform(4, 16) if abs(x) > 18 else rt.uniform(3, 7); yb = FAR * 0.55 + rt.uniform(-8, 30)
    if -14 < x < 14:
        x += 2; continue                                     # the church's square
    v.box(1, x, x + w, yb, yb + w, 0, h)
    if rt.random() < 0.3:
        BEAMS.append((x + w * 0.5, yb + w * 0.5, h))
    x += w + rt.uniform(1, 3.5)
CY = FAR * 0.55
v.box(2, -8.0, 8.0, CY, CY + 22.0, 0.0, 12.0)                # the nave
v.box(2, -3.5, 3.5, CY - 2.0, CY + 5.0, 0.0, 24.0)            # the tower
apex = (0.0, CY + 1.5, 38.0)
for (a, b) in (((-3.5, CY - 2.0), (3.5, CY - 2.0)), ((3.5, CY - 2.0), (3.5, CY + 5.0)), ((3.5, CY + 5.0), (-3.5, CY + 5.0)), ((-3.5, CY + 5.0), (-3.5, CY - 2.0))):
    v.face(2, [(a[0], a[1], 24.0), (b[0], b[1], 24.0), apex])  # the steeple
v.render_faces(); ad, gd = v.ad, v.gd
q = P((0.0, CY - 2.05, 16.0))                                # the tower's round window, lit
gd.ellipse([q[0] - 6 * S, q[1] - 6 * S, q[0] + 6 * S, q[1] + 6 * S], fill=mix(ORANGE, WHITE, 0.4))
ad.ellipse([q[0] - 2.5 * S, q[1] - 2.5 * S, q[0] + 2.5 * S, q[1] + 2.5 * S], fill=WHITE)
c0 = P((0.0, CY + 1.5, 40.0)); c1 = P((0.0, CY + 1.5, 46.0))   # a plain cross of light on the steeple
ad.line([c0, c1], fill=mix(ORANGE, WHITE, 0.5), width=2 * S)
mid = P((0.0, CY + 1.5, 44.2))
ad.line([(mid[0] - 2.2 * S * 1.6, mid[1]), (mid[0] + 2.2 * S * 1.6, mid[1])], fill=mix(ORANGE, WHITE, 0.5), width=2 * S)
gd.line([c0, c1], fill=ORANGE, width=6 * S)

# ---- the beams: light rising from the town into the break ----
rb = random.Random(41)
BEAMS += [(rb.uniform(-60, 60), FAR * 0.55 + rb.uniform(-10, 25), 0.0) for _ in range(10)]
for (bx, by, bz) in BEAMS:
    base = P((bx, by, bz))
    if not (0 <= base[0] <= WS) or abs(base[0] - OPEN[0]) > (0.6 if MODE == 'tall' else 0.16) * WS:
        continue
    top = (OPEN[0] + (base[0] - OPEN[0]) * 0.18, OPEN[1] + ory * 0.3)
    col = mix(mix(PINK, ORANGE, rb.random()), WHITE, 0.35)
    gd.line([base, top], fill=dim(col, 0.35), width=int(rb.uniform(5, 10) * S))
    ad.line([base, top], fill=dim(col, 0.7), width=max(1, int(1.2 * S)))
    for k in range(4):                                       # a figure of light partway up each, a small bright fleck
        t = rb.uniform(0.15, 0.8)
        p = (base[0] + (top[0] - base[0]) * t, base[1] + (top[1] - base[1]) * t)
        ad.ellipse([p[0] - 1.6 * S, p[1] - 1.6 * S, p[0] + 1.6 * S, p[1] + 1.6 * S], fill=WHITE)
        gd.ellipse([p[0] - 5 * S, p[1] - 5 * S, p[0] + 5 * S, p[1] + 5 * S], fill=dim(ORANGE, 0.6))

# ---- the seven seals in an arc across the sky: the first broken open and blazing, the rest shut ----
sealY = OPEN[1] - ory * (3.2 if MODE == 'tall' else 2.9)
span = (0.74 if MODE == 'tall' else 0.36) * WS; sag = (60 if MODE == 'tall' else 34) * S
sr = int((24 if MODE == 'tall' else 19) * S)
for k in range(7):
    u = (k - 3) / 3.0
    c = (OPEN[0] + u * span * 0.5, sealY + sag * u * u)   # a gentle arc over the break, its ends lower
    col = mix(RED, ORANGE, k / 6.0)
    opened = k == 0
    if opened:
        hd.ellipse([c[0] - sr * 3, c[1] - sr * 3, c[0] + sr * 3, c[1] + sr * 3], fill=dim(ORANGE, 0.35))
        gd.ellipse([c[0] - sr * 1.6, c[1] - sr * 1.6, c[0] + sr * 1.6, c[1] + sr * 1.6], outline=ORANGE, width=int(6 * S))
        for half, dy in ((0, -0.45), (1, 0.45)):            # the wax broken in two, drifting apart
            box = [c[0] - sr, c[1] - sr + dy * sr, c[0] + sr, c[1] + sr + dy * sr]
            ad.pieslice(box, 180 if half == 0 else 0, 360 if half == 0 else 180, fill=mix((90, 14, 24), col, 0.5))
            ad.arc(box, 180 if half == 0 else 0, 360 if half == 0 else 180, fill=mix(col, WHITE, 0.4), width=2 * S)
        ad.ellipse([c[0] - sr * 0.35, c[1] - sr * 0.35, c[0] + sr * 0.35, c[1] + sr * 0.35], fill=mix(ORANGE, (255, 236, 200), 0.6))
    else:
        ad.ellipse([c[0] - sr, c[1] - sr, c[0] + sr, c[1] + sr], fill=(60, 10, 18))
        ad.ellipse([c[0] - sr, c[1] - sr, c[0] + sr, c[1] + sr], outline=dim(col, 0.8), width=2 * S)
        ad.ellipse([c[0] - sr * 0.6, c[1] - sr * 0.6, c[0] + sr * 0.6, c[1] + sr * 0.6], outline=dim(col, 0.5), width=S)
        gd.ellipse([c[0] - sr * 1.2, c[1] - sr * 1.2, c[0] + sr * 1.2, c[1] + sr * 1.2], outline=dim(col, 0.4), width=4 * S)

# ---- burning stars falling on the right ----
rs = random.Random(57)
for _ in range(5 if MODE == 'tall' else 9):
    x0 = rs.uniform(0.62, 1.0) * WS; y0 = rs.uniform(0.05, 0.45) * HZ
    length = rs.uniform(140, 300) * S
    ang = math.radians(rs.uniform(58, 72))
    x1, y1 = x0 - length * math.cos(ang) * 0.6, y0 + length * math.sin(ang)
    for k in range(10):                                      # the trail, brighter towards the head
        t0, t1 = k / 10, (k + 1) / 10
        p0 = (x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0); p1 = (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)
        ad.line([p0, p1], fill=dim(mix(RED, ORANGE, t1), 0.25 + 0.7 * t1), width=max(1, int((1 + 2 * t1) * S)))
        gd.line([p0, p1], fill=dim(ORANGE, 0.5 * t1), width=int((4 + 8 * t1) * S))
    ad.ellipse([x1 - 3 * S, y1 - 3 * S, x1 + 3 * S, y1 + 3 * S], fill=mix(ORANGE, WHITE, 0.6))

# ---- THE GRID's floor ----
for k in range(-45, 46, 2):
    v.line3d((k * 4.0, 2.0, 0), (k * 4.0, FAR, 0), dim(GRIDC, 0.5), 0.8, 3, steps=40, dimGlow=0.35)
yy = 2.0
while yy < FAR:
    v.line3d((-190, yy, 0), (190, yy, 0), dim(GRIDC, 0.5), 0.8, 3, steps=30, dimGlow=0.35); yy *= 1.18

out = v.render(halo=80)
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
TARGS = ('RAPTURE', 'UnifrakturCook-Bold.ttf', 150, 96, 'metal'); TKW = {'spacing': 10}
s, al, sh = g['title'](*TARGS, **TKW)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_RP.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('title', TARGS, TKW))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.2 + 0.8 * np.clip((xs_ - 1250) / 400, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'RP')
