# DROWNED DECO's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (a city of art deco towers under the sea: light falling through the water from far above, a
# great deco arch with a sunburst, bubbles rising), now built in depth (neon3d.py): on the sea floor before a great
# arched gateway on stepped pillars, its sunburst glowing, the drowned city's stepped towers rising behind it into the
# murk, light falling in shafts through the water, bubbles rising, the sea floor's grid half lost in silt. Our own
# design: no game's city copied.
#
#   python3 -I tools/expansion_art/drowneddeco3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -15.0, 2.6), (0.0, 40.0, 11.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 940, 550, 880)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 560, 2130, 360, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
for y in range(HS): ad.line([(0, y), (WS, y)], fill=mix((44, 10, 30), (6, 1, 8), (y / HS) ** 0.7))   # the water, lighter towards the surface

# ---- the drowned city's towers, far to near ----
rt = random.Random(87)
TOW = []
for k in range(26 if MODE == 'tall' else 40):
    side = rt.choice((-1, 1)); x = side * rt.uniform(3.0, 40.0 if MODE == 'tall' else 64.0); y = rt.uniform(22.0, 90.0)
    w_, h_ = rt.uniform(2.2, 3.6), rt.uniform(16, 38)
    if MODE != 'tall' and P((x - w_, y - w_, 0))[0] < 1420 * S: continue      # clear of the wide one's title
    TOW.append((x, y, w_, h_))
def tower(x, y, w, h):
    z = 0.0; ww = w
    for step, frac in enumerate((0.62, 0.16, 0.1, 0.07)):  # a shaft, then setbacks
        hh = h * frac
        v.box(0, x - ww, x + ww, y - ww, y + ww, z, z + hh, fill=(12, 3, 9))
        z += hh; ww *= 0.72
    v.rod(0, (x, y, z), (x, y, z + h * 0.18), 0.12, fill=(12, 3, 9))
    return z
TUN = [(7.0, 42.0, 2.6, 42.0), (21.0, 42.0, 2.6, 44.0)]   # the two towers the glass tunnel joins
TOW = [t for t in TOW if min(math.hypot(t[0] - a, t[1] - b) for a, b, _, _ in TUN) > 7.0] + TUN
TOPS = []
for x, y, w, h in sorted(TOW, key=lambda t: -t[1]):
    TOPS.append((x, y, w, h, tower(x, y, w, h)))
v.render_faces(); ad, gd = v.ad, v.gd
rw = random.Random(5)
for x, y, w, h, zt in TOPS:                                # their deco ribs and lit windows, the spire's tip
    for f in (-0.5, 0.0, 0.5):
        v.line3d((x + f * w, y - w - 0.02, 0.5), (x + f * w, y - w - 0.02, h * 0.6), dim(v.neon(P((x, y, 0))[0]), 0.35), 1.0, 3, steps=6, dimGlow=0.4)
    for zz in np.arange(1.5, h * 0.58, 1.6):
        for f in (-0.75, -0.25, 0.25, 0.75):
            if False:                                  # (lit after the murk, below)
                q = P((x + f * w, y - w - 0.03, zz)); r_ = max(1, int(S * 0.9))
                ad.rectangle([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], fill=dim(ORANGE, rw.uniform(0.4, 0.8)))
    tq = P((x, y, zt + h * 0.18)); ad.ellipse([tq[0] - 2 * S, tq[1] - 2 * S, tq[0] + 2 * S, tq[1] + 2 * S], fill=(255, 170, 120)); gd.ellipse([tq[0] - 7 * S, tq[1] - 7 * S, tq[0] + 7 * S, tq[1] + 7 * S], fill=dim(ORANGE, 0.8))
haze = Image.new('RGB', (WS, HS))                          # the murk: far things sink into the water's colour
hz_ = np.asarray(v.art, np.float32)
murk = np.array((40, 10, 30), np.float32)
ys_ = np.arange(HS)[:, None, None]
v.art = Image.fromarray(np.clip(hz_ * 0.72 + murk * 0.28 * (1 - ys_ / HS * 0.6), 0, 255).astype(np.uint8)); v.ad = ImageDraw.Draw(v.art); ad = v.ad

from PIL import ImageFont
def sign3d(text, base, step, hgt, col, flick=-1):          # a vertical neon sign: letters stacked down a tower's front
    for i, ch in enumerate(text):
        c3 = base + step * i; q = P(c3); fs = max(6, int(v.px(hgt, c3)))
        f = ImageFont.truetype(os.path.join(FONTS, 'PoiretOne-Regular.ttf'), fs)
        cc = dim(col, 0.25) if i == flick else col
        gd.text(q, ch, font=f, anchor='mm', fill=dim(cc, 0.9), stroke_width=max(2, fs // 7), stroke_fill=dim(cc, 0.7))
        ad.text(q, ch, font=f, anchor='mm', fill=mix(cc, WHITE, 0.35), stroke_width=max(1, fs // 22), stroke_fill=mix(cc, WHITE, 0.35))
rw3 = random.Random(55)
for x, y, w, h, zt in TOPS:                                # lit edges on every setback's front, rows of warm windows
    nc = dim(v.neon(P((x, y, 0))[0]), 0.7)
    z = 0.0; ww = w
    for frac in (0.62, 0.16, 0.1, 0.07):
        hh = h * frac; fy = y - ww - 0.04
        v.tube([P((x - ww, fy, z)), P((x - ww, fy, z + hh)), P((x + ww, fy, z + hh)), P((x + ww, fy, z))], nc, 1.2, 5)
        z += hh; ww *= 0.72
    for zz in np.arange(1.2, h * 0.58, 1.1):
        for f in np.linspace(-0.8, 0.8, 5):
            if rw3.random() < 0.38:
                q = P((x + f * w, y - w - 0.05, zz)); r_ = max(1, int(v.px(0.18, (x, y, zz))))
                ad.rectangle([q[0] - r_, q[1] - r_ * 1.4, q[0] + r_, q[1] + r_ * 1.4], fill=dim(ORANGE, rw3.uniform(0.45, 0.9)))
                gd.rectangle([q[0] - r_, q[1] - r_ * 1.4, q[0] + r_, q[1] + r_ * 1.4], fill=dim(ORANGE, 0.35))
SIGNS = [('HOTEL', PINK, 2), ('CAFE', ORANGE, -1), ('THEATRE', RED, 4), ('BALLROOM', mix(PINK, ORANGE, 0.5), -1), ('CASINO', PINK, 1)]
big = []
for t in sorted([t for t in TOPS if t[1] < 70], key=lambda t: -(t[3] / (t[1] + 15))):   # the biggest towers, signs kept apart on screen
    if all(abs(P((t[0], t[1], 0))[0] - P((b[0], b[1], 0))[0]) > 110 * S for b in big): big.append(t)
    if len(big) == len(SIGNS): break
for (x, y, w, h, zt), (word, col, fl) in zip(big, SIGNS):
    side = 1 if x < 0 else -1                              # the sign hangs on the corner facing the gateway
    lh = min(1.6, h * 0.5 / len(word))
    base = np.array((x + side * w * 0.55, y - w - 0.5, h * 0.55)); step = np.array((0, 0, -lh * 1.05))
    top3, bot3 = base + (0, 0, lh * 0.7), base + step * (len(word) - 1) - (0, 0, lh * 0.7)
    v.tube([P(top3 + (-lh * 0.5, 0, 0)), P(top3 + (lh * 0.5, 0, 0)), P(bot3 + (lh * 0.5, 0, 0)), P(bot3 + (-lh * 0.5, 0, 0)), P(top3 + (-lh * 0.5, 0, 0))], dim(col, 0.8), 1.4, 5)
    v.tube([P(top3), P(top3 + (0, 0, lh * 0.8))], dim(col, 0.8), 1.2, 4)   # its deco finial
    sign3d(word, base, step, lh * 0.9, col, fl)

# the glass tunnel between two towers, a crack in it pouring out air
A_, B_ = np.array((7.0 + 1.9, 42.0, 30.0)), np.array((21.0 - 1.9, 42.0, 30.5))
ax_ = (B_ - A_) / np.linalg.norm(B_ - A_); e1 = np.cross(ax_, (0, 0, 1.0)); e1 /= np.linalg.norm(e1); e2 = np.cross(ax_, e1); TR = 1.8
body = [P(A_ + TR * (math.cos(t) * e1 + math.sin(t) * e2)) for t in np.linspace(0, 2 * math.pi, 30)] + [P(B_ + TR * (math.cos(t) * e1 + math.sin(t) * e2)) for t in np.linspace(0, 2 * math.pi, 30)]
from PIL import ImageDraw as _ID
hull = Image.new('L', (WS, HS)); hdw = _ID.Draw(hull)
for k in range(29):
    hdw.polygon([body[k], body[k + 1], body[30 + k + 1], body[30 + k]], fill=36)
v.art = ImageChops.add(v.art, Image.merge('RGB', [hull.point(lambda c, m=m: int(c * m)) for m in (1.0, 0.55, 0.7)])); v.ad = ImageDraw.Draw(v.art); ad = v.ad
for t in np.linspace(0, 1, 9):                             # its ribs
    c3 = A_ + (B_ - A_) * t
    v.tube([P(c3 + TR * (math.cos(a) * e1 + math.sin(a) * e2)) for a in np.linspace(0, 2 * math.pi, 30)], dim(mix(PINK, WHITE, 0.3), 0.55), 1.0, 4)
for a in (0.3, 1.7, 3.2, 4.6):
    v.tube([P(A_ + TR * (math.cos(a) * e1 + math.sin(a) * e2)), P(B_ + TR * (math.cos(a) * e1 + math.sin(a) * e2))], dim(mix(PINK, WHITE, 0.3), 0.45), 1.0, 3)
CR = A_ + (B_ - A_) * 0.55 + TR * e2 * 0.9                 # the crack, air streaming up from it
cq_ = P(CR); ad.line(g['bolt'](random.Random(2), cq_[0] - 14 * S, cq_[1] + 4 * S, cq_[0] + 14 * S, cq_[1] - 4 * S, 5, 4 * S), fill=WHITE, width=max(1, int(S)))
rbc = random.Random(23)
for k in range(46):
    z = rbc.uniform(0.3, 16); q = P(CR + (rbc.uniform(-0.4, 0.4) + 0.12 * z, 0, z)); r_ = max(1.2 * S, v.px(0.12 + 0.012 * z, CR + (0, 0, z)))
    ad.ellipse([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], outline=dim(mix(PINK, WHITE, 0.5), 0.85), width=max(1, int(S)))

# a whale passing high overhead, dark against the light
WC = np.array((-21.0, 40.0, 41.0)) if MODE == 'tall' else np.array((-25.0, 50.0, 45.0)); WL = 20.0 if MODE == 'tall' else 27.0
def wpt(u, w): return P(WC + (u * WL, 0, w * WL))
top_ = [(-0.5, -0.02), (-0.47, 0.06), (-0.38, 0.1), (-0.2, 0.12), (0.05, 0.11), (0.25, 0.075), (0.4, 0.04), (0.48, 0.03), (0.53, 0.05), (0.62, 0.1), (0.66, 0.09), (0.6, 0.03)]
bot_ = [(0.6, -0.01), (0.66, -0.07), (0.62, -0.08), (0.53, -0.03), (0.47, -0.02), (0.38, -0.035), (0.2, -0.07), (-0.05, -0.1), (-0.3, -0.105), (-0.45, -0.075), (-0.51, -0.04)]
wh = [wpt(u, w) for u, w in top_ + bot_]
ad.polygon(wh, fill=(10, 2, 7)); gd.polygon(wh, fill=(0, 0, 0))
v.tube(wh + [wh[0]], dim(PINK, 0.55), 1.4, 6)
fl = [wpt(-0.15, -0.1), wpt(-0.02, -0.25), wpt(0.06, -0.24), wpt(-0.02, -0.1)]
ad.polygon(fl, fill=(10, 2, 7)); v.tube(fl, dim(PINK, 0.45), 1.2, 4)
for k in range(5):                                         # its throat grooves
    v.tube([wpt(-0.42 + 0.02 * k, -0.04 - 0.012 * k), wpt(-0.12, -0.1 - 0.008 * k)], dim(PINK, 0.25), 0.9, 2)
eq = wpt(-0.38, 0.01); ad.ellipse([eq[0] - 2 * S, eq[1] - 2 * S, eq[0] + 2 * S, eq[1] + 2 * S], fill=dim(ORANGE, 0.8))

# ---- the sea floor ----
for xg in np.arange(-40.0, 40.01, 3.0):
    v.line3d((xg, -8.0, 0), (xg, 80.0, 0), dim(GRIDC, 0.4), 1.0, 3, steps=30, dimGlow=0.35)
for yg in np.arange(-8.0, 80.0, 3.0):
    v.line3d((-40.0, yg, 0), (40.0, yg, 0), dim(GRIDC, 0.32), 1.0, 2, steps=24, dimGlow=0.3)
silt = Image.new('L', (WS, HS)); sd_ = ImageDraw.Draw(silt)
rs = random.Random(12)
for _ in range(40):                                        # drifts of silt over the grid
    x, y = rs.uniform(-30, 30), rs.uniform(-4, 60); q = P((x, y, 0)); r_ = v.px(rs.uniform(2.5, 5.0), (x, y, 0))
    sd_.ellipse([q[0] - r_, q[1] - r_ * 0.25, q[0] + r_, q[1] + r_ * 0.25], fill=rs.randint(30, 70))
silt = silt.filter(ImageFilter.GaussianBlur(8 * S))
v.art = Image.composite(Image.new('RGB', (WS, HS), (26, 7, 14)), v.art, silt); v.ad = ImageDraw.Draw(v.art); ad = v.ad

# ---- the great gateway: stepped pillars, the arch, the sunburst ----
GY, GX, GZ, AR = 8.0, 5.2, 9.0, 5.2                         # its place, half width, the arch's spring, its radius
for side in (-1, 1):
    x = side * GX
    v.box(1, x - 1.0, x + 1.0, GY - 1.0, GY + 1.0, 0, GZ, fill=(14, 4, 9))
    for k, (z0, w) in enumerate(((0.0, 1.5), (0.8, 1.25))):  # its stepped base
        v.box(1, x - w, x + w, GY - w, GY + w, z0, z0 + 0.8, fill=(15, 4, 10))
    for k, (z0, w) in enumerate(((GZ - 1.2, 1.2), (GZ - 0.6, 1.4))):   # its stepped capital
        v.box(1, x - w, x + w, GY - w, GY + w, z0, z0 + 0.6, fill=(15, 4, 10))
NA = 28
arch = [(AR * math.cos(math.pi * i / NA), GZ + AR * math.sin(math.pi * i / NA)) for i in range(NA + 1)]
for i in range(NA):
    (x0, z0), (x1, z1) = arch[i], arch[i + 1]
    v.boxAlong(1, (x0, GY, z0), (x1, GY, z1), 2.0, 1.1, up=(0, 1, 0), fill=(15, 4, 10))
v.cyl(1, (-9.5, 6.0, 0.75), (-4.8, 3.2, 0.75), 0.75, n=14, fill=(14, 4, 9))       # a fallen column, broken in two
v.cyl(1, (-4.2, 2.6, 0.7), (-2.6, 1.2, 0.7), 0.72, n=14, fill=(14, 4, 9))
v.box(1, 6.0, 7.6, 2.0, 3.6, 0, 1.2, fill=(15, 4, 10)); v.box(1, 6.3, 7.3, 2.3, 3.3, 1.2, 1.7, fill=(15, 4, 10))   # a toppled statue's plinth
SG = [np.array(p) for p in ((1.0, -2.0, 0.05), (4.4, -1.4, 0.05), (4.1, -1.0, 1.7), (0.8, -1.6, 1.4))]   # a deco sign half sunk in the silt
v.face(1, SG, (-0.15, -1, 0.3), fill=(16, 5, 10))
v.box(1, -3.6, 3.6, GY - 0.7, GY + 0.3, GZ + AR + 0.55, GZ + AR + 1.9, fill=(16, 5, 10))   # a grand plaque over the arch, stepped
v.box(1, -2.4, 2.4, GY - 0.7, GY + 0.3, GZ + AR + 1.9, GZ + AR + 2.5, fill=(16, 5, 10))
v.box(1, -1.0, 1.0, GY - 0.7, GY + 0.3, GZ + AR + 2.5, GZ + AR + 3.0, fill=(16, 5, 10))
v.render_faces(); ad, gd = v.ad, v.gd
PZ = GZ + AR + 1.22; pq = P((0, GY - 0.75, PZ)); pf = ImageFont.truetype(os.path.join(FONTS, 'PoiretOne-Regular.ttf'), max(8, int(v.px(0.95, (0, GY, PZ)))))
for dx in (-3.35, 3.35):
    v.tube([P((dx, GY - 0.72, GZ + AR + 0.75)), P((dx, GY - 0.72, GZ + AR + 1.7))], ORANGE, 1.4, 6)
for k in range(5):                                         # its sunburst crest
    a = math.pi * (0.2 + 0.15 * k)
    v.tube([P((0.4 * math.cos(a), GY - 0.72, GZ + AR + 2.55 + 0.4 * math.sin(a) * 0.3)), P((1.2 * math.cos(a), GY - 0.72, GZ + AR + 2.6 + 0.8 * math.sin(a)))], ORANGE, 1.2, 5)
gd.text(pq, 'AQUARIA', font=pf, anchor='mm', fill=dim(ORANGE, 0.9), stroke_width=4 * S, stroke_fill=dim(ORANGE, 0.6))
ad.text(pq, 'AQUARIA', font=pf, anchor='mm', fill=mix(ORANGE, WHITE, 0.4), stroke_width=max(1, S // 2), stroke_fill=mix(ORANGE, WHITE, 0.4))
sq = [P(p + (0, -0.03, 0)) for p in SG]                    # the sign's sunburst and zigzag, cracked across
sc3 = (SG[0] + SG[1]) / 2 + (SG[3] - SG[0]) * 0.1
for k in range(7):
    a = math.pi * k / 6; d3 = (SG[1] - SG[0]) / np.linalg.norm(SG[1] - SG[0]); u3 = (SG[3] - SG[0]) / np.linalg.norm(SG[3] - SG[0])
    v.tube([P(sc3 + 0.2 * (math.cos(a) * d3 + math.sin(a) * u3)), P(sc3 + 1.1 * (math.cos(a) * d3 + math.sin(a) * u3))], dim(ORANGE, 0.75), 1.1, 4)
zz_ = [P(SG[3] + (SG[2] - SG[3]) * (k / 8) + (SG[0] - SG[3]) * (0.2 if k % 2 else 0.35)) for k in range(9)]
v.tube(zz_, dim(PINK, 0.8), 1.1, 4)
crk = g['bolt'](random.Random(8), sq[0][0] + (sq[1][0] - sq[0][0]) * 0.6, sq[0][1], sq[3][0] + (sq[2][0] - sq[3][0]) * 0.4, sq[3][1], 4, 3 * S)
ad.line(crk, fill=(4, 0, 2), width=2 * S)
for x0, y0, x1, y1 in ((-9.5, 3.0, -4.8, 0.2), (-4.2, -0.4, -2.6, -1.8)):
    for t in (0.2, 0.5, 0.8):
        pass
for rr, col, w in ((AR + 0.56, ORANGE, 2.2), (AR - 0.56, mix(PINK, ORANGE, 0.5), 1.8)):     # the arch's lit edges
    v.tube([P((rr * math.cos(math.pi * i / 60), GY - 1.02, GZ + rr * math.sin(math.pi * i / 60))) for i in range(61)], col, w, 9)
for side in (-1, 1):
    for xo in (-1.02, 1.02):
        v.line3d((side * GX + xo, GY - 1.02, 1.6), (side * GX + xo, GY - 1.02, GZ - 1.2), ORANGE, 1.8, 8, steps=8)
    for zz in np.arange(2.2, GZ - 1.4, 0.8):              # fluting on the pillars
        pass
    for xo in (-0.5, 0.0, 0.5):
        v.line3d((side * GX + xo, GY - 1.03, 1.8), (side * GX + xo, GY - 1.03, GZ - 1.4), dim(PINK, 0.5), 1.0, 3, steps=6)
rk = random.Random(31)                                     # kelp swaying from the gateway's base and along the floor
KELP = [(sd * GX + rk.uniform(-1.6, 1.6), GY - 1.6, 0.0) for sd in (-1, 1) for _ in range(2)] + [(rk.uniform(-14, 14), rk.uniform(4, 22), 0.0) for _ in range(6)]
for x0, y0, z0 in KELP:
    hgt = rk.uniform(2.5, 6.5); ph = rk.uniform(0, 6.28); pts = []
    for t in np.linspace(0, 1, 14):
        pts.append(P((x0 + 0.5 * math.sin(ph + t * 4.0) * t, y0, z0 + hgt * t)))
    v.tube(pts, dim(mix(RED, ORANGE, rk.random()), 0.7), 1.8, 5)
    for t in np.linspace(0.3, 0.9, 3):                    # its fronds
        b3 = np.array((x0 + 0.5 * math.sin(ph + t * 4.0) * t, y0, z0 + hgt * t)); sgn = 1 if rk.random() < 0.5 else -1
        v.tube([P(b3), P(b3 + (sgn * 0.6, 0, 0.4)), P(b3 + (sgn * 0.9, 0, 0.9))], dim(mix(RED, ORANGE, 0.5), 0.45), 1.0, 3)
SC_ = np.array((0.0, GY - 0.2, GZ))                         # the sunburst inside the arch: rays fanned, its hub glowing
for k in range(15):
    a = math.pi * k / 14
    v.tube([P(SC_ + (1.2 * math.cos(a), 0, 1.2 * math.sin(a))), P(SC_ + ((AR - 1.0) * math.cos(a), 0, (AR - 1.0) * math.sin(a)))], v.neon(P(SC_ + (math.cos(a), 0, 0))[0]), 1.8, 8)
v.tube([P(SC_ + ((AR - 1.0) * math.cos(math.pi * i / 40), 0, (AR - 1.0) * math.sin(math.pi * i / 40))) for i in range(41)], dim(PINK, 0.85), 1.6, 7)
v.tube([P(SC_ + (-(AR - 0.6), 0, 0)), P(SC_ + (AR - 0.6, 0, 0))], dim(ORANGE, 0.9), 1.6, 7)
hq = P(SC_); hr = v.px(1.1, SC_)
ad.pieslice([hq[0] - hr, hq[1] - hr, hq[0] + hr, hq[1] + hr], 180, 360, fill=(255, 140, 110)); gd.ellipse([hq[0] - hr * 1.8, hq[1] - hr * 1.8, hq[0] + hr * 1.8, hq[1] + hr * 1.8], fill=(110, 26, 24))
hd.ellipse([hq[0] - 260 * S, hq[1] - 260 * S, hq[0] + 260 * S, hq[1] + 260 * S], fill=(70, 18, 30))

# ---- light falling through the water, bubbles rising ----
rl = random.Random(3)
shafts = Image.new('L', (WS, HS)); shd = ImageDraw.Draw(shafts)
for k in range(9 if MODE == 'tall' else 16):
    x = rl.uniform(0.05, 0.95) * WS; w = rl.uniform(8, 22) * S; lean = rl.uniform(0.15, 0.35) * HS
    shd.polygon([(x - w, 0), (x + w, 0), (x + w * 5 + lean, HS), (x - w * 2 + lean, HS)], fill=rl.randint(30, 55))
shafts = shafts.filter(ImageFilter.GaussianBlur(14 * S))
v.art = ImageChops.add(v.art, Image.merge('RGB', [shafts.point(lambda c, m=m: int(c * m)) for m in (1.0, 0.5, 0.62)])); v.ad = ImageDraw.Draw(v.art); ad = v.ad
rf = random.Random(41)                                     # a school of fish streaming through the arch
for k in range(34):
    t = rf.random(); fx = -6 + 12 * t + rf.uniform(-0.6, 0.6); fz = 3.0 + 7.0 * t + 1.6 * math.sin(t * 7) + rf.uniform(-1.2, 1.2); fy = GY + rf.uniform(-0.5, 3.0)
    c3 = np.array((fx, fy, fz)); L = v.px(0.42, c3); q = P(c3); d_ = 1
    body_ = [(q[0] + L * d_, q[1]), (q[0] + L * 0.2 * d_, q[1] - L * 0.32), (q[0] - L * 0.6 * d_, q[1] - L * 0.05), (q[0] - L * d_, q[1] - L * 0.35), (q[0] - L * 0.9 * d_, q[1]), (q[0] - L * d_, q[1] + L * 0.35), (q[0] - L * 0.6 * d_, q[1] + L * 0.05), (q[0] + L * 0.2 * d_, q[1] + L * 0.3)]
    ad.polygon(body_, fill=(12, 3, 8)); gd.polygon(body_, fill=(0, 0, 0))
    ad.line(body_ + [body_[0]], fill=dim(mix(v.neon(q[0]), WHITE, 0.3), 0.85), width=max(1, int(S)))
    gd.line(body_ + [body_[0]], fill=dim(v.neon(q[0]), 0.5), width=2 * S)
LP = np.array((6.6, -2.0, 4.0)) if MODE == 'tall' else np.array((26.0, 6.0, 6.0))   # a diver's lamp off to the side, its beam sweeping in
lq_ = P(LP); tgt = [P(np.array((-2.0, 6.0, 1.5))), P(np.array((1.0, 10.0, 7.0)))]
bm = Image.new('L', (WS, HS)); ImageDraw.Draw(bm).polygon([(lq_[0], lq_[1] - 6 * S), (lq_[0], lq_[1] + 6 * S), tgt[0], tgt[1]], fill=110)
bm = bm.filter(ImageFilter.GaussianBlur(12 * S))
v.art = ImageChops.add(v.art, Image.merge('RGB', [bm.point(lambda c, m=m: int(c * m)) for m in (1.0, 0.6, 0.5)])); v.ad = ImageDraw.Draw(v.art); ad = v.ad
v.gd.ellipse([lq_[0] - 30 * S, lq_[1] - 30 * S, lq_[0] + 30 * S, lq_[1] + 30 * S], fill=(200, 90, 50)); ad.ellipse([lq_[0] - 6 * S, lq_[1] - 6 * S, lq_[0] + 6 * S, lq_[1] + 6 * S], fill=(255, 170, 120)); gd = v.gd
rb = random.Random(19)
for _ in range(220 if MODE == 'tall' else 320):            # bubbles: rings, smaller further off
    x, y, z = rb.uniform(-14, 14), rb.uniform(0, 40), rb.uniform(0.5, 26)
    if MODE != 'tall': x *= 2.2
    q = P((x, y, z)); r_ = max(1.5 * S, v.px(rb.uniform(0.08, 0.25), (x, y, z)))
    if q[1] < 270 * S and MODE == 'tall' and 80 * S < q[0] < 1020 * S: continue
    c = dim(mix(PINK, WHITE, 0.4), rb.uniform(0.35, 0.8))
    ad.ellipse([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], outline=c, width=max(1, int(S))); gd.ellipse([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], outline=dim(c, 0.6), width=2 * S)
    ad.point((q[0] - r_ * 0.4, q[1] - r_ * 0.4), fill=WHITE)
out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)
scene = Image.fromarray(np.clip(np.asarray(scene, np.float32) * 0.78, 0, 255).astype(np.uint8))   # the owner: a little less bright

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('DROWNED DECO', 'PoiretOne-Regular.ttf', 108, 110, 'clean', spacing=14)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_DD.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs_ - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'DD')
