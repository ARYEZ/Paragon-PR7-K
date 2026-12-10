# BALANCE's pictures in 3D (1.63.0, the owner's theme and name: a cold, unfeeling titan who means to balance everything
# by ending half of it). A colossal ancient balance scale stands on the grid under a dead, ringed planet: its left pan
# holds a small city, lit and whole; its right pan holds the same city, crumbling into dust that drifts off to the right
# across the sky; behind, a skyline whole on the left and fading to drifting ash on the right. Our own design: no film's
# or comic's characters, gauntlet, stones or marks.
#
#   python3 -I tools/expansion_art/balance3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -6.0, 9.0), (0.0, 100.0, 22.0)          # low before the scale, looking up at it
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 700, 550, 760)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 420, 2130, 380, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
HZ = int(v.hz * S)
FAR = 160.0

# ---- a cold night sky ----
for y in range(HS):
    if y < HZ:
        t = (y / HZ) ** 1.6
        ad.line([(0, y), (WS, y)], fill=mix((4, 1, 6), (60, 12, 24), t))
    else:
        t = min(1.0, (y - HZ) / (HS - HZ)); ad.line([(0, y), (WS, y)], fill=mix((18, 4, 8), (3, 1, 2), t ** 0.5))
rs = random.Random(5)
for _ in range(220 if MODE == 'tall' else 520):              # stars: whole on the left, thinning out to the right
    x, y = rs.uniform(0, WS), rs.uniform(0, HZ * 0.8)
    if rs.random() < 0.85 * (x / WS) ** 1.5:
        continue
    ad.point((x, y), fill=dim(WHITE, rs.uniform(0.25, 0.75)))

# ---- the dead ringed planet, high on the left ----
pc = (int(WS * (0.2 if MODE == 'tall' else 0.6)), int(HZ * (0.4 if MODE == 'tall' else 0.42))); pr = int((92 if MODE == 'tall' else 70) * S)
hd.ellipse([pc[0] - pr * 1.5, pc[1] - pr * 1.5, pc[0] + pr * 1.5, pc[1] + pr * 1.5], fill=(40, 8, 18))
ad.ellipse([pc[0] - pr, pc[1] - pr, pc[0] + pr, pc[1] + pr], fill=(30, 7, 14))
for k in range(12):                                          # its banded, dark face lit thinly from the right
    yb = pc[1] - pr + (2 * pr) * (k + 0.5) / 12
    half = math.sqrt(max(0.0, pr * pr - (yb - pc[1]) ** 2))
    ad.line([(pc[0] - half, yb), (pc[0] + half, yb)], fill=(34 + 6 * (k % 3), 8, 16), width=max(1, int(pr / 12)))
ad.arc([pc[0] - pr, pc[1] - pr, pc[0] + pr, pc[1] + pr], -70, 70, fill=mix(PINK, WHITE, 0.3), width=2 * S)
gd.arc([pc[0] - pr, pc[1] - pr, pc[0] + pr, pc[1] + pr], -70, 70, fill=PINK, width=8 * S)
ring = [(pc[0] + 1.75 * pr * math.cos(a), pc[1] + 0.28 * pr * math.sin(a) - 0.12 * pr * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 140)]
front = [q for q, a in zip(ring, np.linspace(0, 2 * math.pi, 140)) if math.sin(a) > -0.05]
back = [q for q, a in zip(ring, np.linspace(0, 2 * math.pi, 140)) if math.sin(a) <= -0.05]
for pts, col in ((back, dim(ORANGE, 0.5)), (front, ORANGE)):
    if len(pts) > 1:
        ad.line(pts, fill=col, width=2 * S); gd.line(pts, fill=dim(col, 0.6), width=7 * S)

# ---- the skyline: whole on the left, crumbling to ash on the right ----
SCALE_L, SCALE_R = P((-44.0, 60.0, 22.0))[0], P((44.0, 60.0, 22.0))[0]   # the scale's width on the picture
rc = random.Random(31)
ASH = []
x = left = -200.0 if MODE == 'tall' else -620.0
right = 200.0 if MODE == 'tall' else 330.0
while x < right:
    w = rc.uniform(6, 14); h = rc.uniform(10, 46); yb = FAR + rc.uniform(-5, 25)
    gone = max(0.0, (x - left) / (right - left))             # 0 at the left, 1 at the right
    if P((x + w, yb, 0))[0] > SCALE_L and P((x, yb, 0))[0] < SCALE_R:
        x += 4; continue                                     # nothing standing behind the scale and its pans
    if rc.random() < gone ** 1.2:
        # this one is dust: a stump, the rest drifting off as flecks
        hs = h * rc.uniform(0.1, 0.4)
        v.box(1, x, x + w, yb, yb + w, 0, hs)
        for _ in range(int(14 + 30 * gone)):
            ASH.append((rc.uniform(x, x + w), yb, rc.uniform(hs, h), gone))
    else:
        v.box(1, x, x + w, yb, yb + w, 0, h)
        if rc.random() < 0.4:
            v.box(1, x + w * 0.25, x + w * 0.75, yb + w * 0.25, yb + w * 0.75, h, h + rc.uniform(4, 12))
    x += w + rc.uniform(1, 4)
v.render_faces(); ad, gd = v.ad, v.gd

# ---- the scale: a stepped plinth, a pillar, a beam, two pans on chains ----
PX, PY = 0.0, 60.0
for k, (r_, z0, z1) in enumerate(((16, 0, 2.5), (12, 2.5, 5.0), (8, 5.0, 7.5))):
    v.box(2, PX - r_, PX + r_, PY - r_ * 0.6, PY + r_ * 0.6, z0, z1)
v.cyl(2, (PX, PY, 7.5), (PX, PY, 46.0), 2.2, n=12)
v.cyl(2, (PX, PY, 46.0), (PX, PY, 49.5), 3.6, n=12)
BEAM = 30.0
v.boxAlong(2, (PX - BEAM, PY, 47.5), (PX + BEAM, PY, 47.5), 1.6, 1.4)
PAN_Z = 22.0
for side in (-1, 1):
    v.cyl(2, (PX + side * BEAM, PY, PAN_Z - 0.6), (PX + side * BEAM, PY, PAN_Z + 0.4), 11.0, n=24)
v.render_faces(); ad, gd = v.ad, v.gd
for side in (-1, 1):                                         # the chains, three to each pan
    top = (PX + side * BEAM, PY, 47.0)
    for a in (0.0, 2.1, 4.2):
        rim = (PX + side * BEAM + 10.5 * math.cos(a), PY + 10.5 * math.sin(a) * 0.6, PAN_Z + 0.4)
        v.line3d(top, rim, dim(mix(ORANGE, WHITE, 0.2), 0.85), 0.9, 4, steps=16, dimGlow=0.5)
q = P((PX, PY, 49.5)); gd.ellipse([q[0] - 9 * S, q[1] - 9 * S, q[0] + 9 * S, q[1] + 9 * S], fill=mix(ORANGE, WHITE, 0.3))

def panCity(side, crumble, seed):
    """A small city on a pan: towers lit and whole, or crumbling, their tops drifting off as dust."""
    rp = random.Random(seed)
    cx_ = PX + side * BEAM
    towers = []
    for _ in range(9):
        a = rp.uniform(0, 2 * math.pi); r_ = rp.uniform(0, 7.5)
        tx, ty = cx_ + r_ * math.cos(a), PY + r_ * math.sin(a) * 0.6
        h = rp.uniform(3, 11)
        towers.append((ty, tx, h))
    for ty, tx, h in sorted(towers, reverse=True):          # far to near
        hs = h * (1.0 - crumble * rp.uniform(0.4, 0.9))
        v.box(3, tx - 0.9, tx + 0.9, ty - 0.9, ty + 0.9, PAN_Z + 0.4, PAN_Z + 0.4 + hs)
        if crumble > 0:
            for _ in range(26):
                ASH.append((rp.uniform(tx - 1, tx + 1), ty, rp.uniform(PAN_Z + hs, PAN_Z + h + 2), 0.9))
    return towers
whole = panCity(-1, 0.0, 11)
panCity(1, 1.0, 11)
v.render_faces(); ad, gd = v.ad, v.gd
for ty, tx, h in whole:                                      # the whole city's windows, warm
    q = P((tx, ty - 0.95, PAN_Z + 0.4 + h * 0.6))
    gd.ellipse([q[0] - 3 * S, q[1] - 3 * S, q[0] + 3 * S, q[1] + 3 * S], fill=ORANGE)

# ---- the dust: every fleck drifting off to the right and up, fading as it goes ----
ra = random.Random(77)
for (fx, fy, fz, gone) in ASH:
    for k in range(3):
        t = ra.random()
        p = (fx + t * ra.uniform(10, 60), fy - t * ra.uniform(0, 8), fz + t * ra.uniform(2, 18))
        if v.depth(p) < 1:
            continue
        q = P(p); size = max(1, int(v.px(0.35, p) * (1.0 - 0.6 * t)))
        col = mix(mix(PINK, ORANGE, ra.random()), (120, 110, 115), 0.5 + 0.4 * t)
        ad.rectangle([q[0] - size, q[1] - size, q[0] + size, q[1] + size], fill=dim(col, 1.0 - 0.7 * t))
        if ra.random() < 0.35:
            gd.ellipse([q[0] - 2 * size, q[1] - 2 * size, q[0] + 2 * size, q[1] + 2 * size], fill=dim(RED, 0.5 * (1 - t)))

# ---- THE GRID's floor ----
for k in range(-45, 46, 2):
    v.line3d((k * 4.0, 2.0, 0), (k * 4.0, FAR, 0), dim(GRIDC, 0.5), 0.8, 3, steps=40, dimGlow=0.35)
yy = 2.0
while yy < FAR:
    v.line3d((-190, yy, 0), (190, yy, 0), dim(GRIDC, 0.5), 0.8, 3, steps=30, dimGlow=0.35); yy *= 1.18

out = v.render(halo=80)
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
TARGS = ('BALANCE', 'Oxanium%5Bwght%5D.ttf', 128, 100, 'metal'); TKW = {'spacing': 26, 'variation': [500]}
s, al, sh = g['title'](*TARGS, **TKW)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_BL.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('title', TARGS, TKW))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.2 + 0.8 * np.clip((xs_ - 1250) / 400, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'BL')
