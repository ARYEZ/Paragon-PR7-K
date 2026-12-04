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
            if rw.random() < 0.15:
                q = P((x + f * w, y - w - 0.03, zz)); r_ = max(1, int(S * 0.9))
                ad.rectangle([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], fill=dim(ORANGE, rw.uniform(0.4, 0.8)))
    tq = P((x, y, zt + h * 0.18)); ad.ellipse([tq[0] - 2 * S, tq[1] - 2 * S, tq[0] + 2 * S, tq[1] + 2 * S], fill=(255, 170, 120)); gd.ellipse([tq[0] - 7 * S, tq[1] - 7 * S, tq[0] + 7 * S, tq[1] + 7 * S], fill=dim(ORANGE, 0.8))
haze = Image.new('RGB', (WS, HS))                          # the murk: far things sink into the water's colour
hz_ = np.asarray(v.art, np.float32)
murk = np.array((40, 10, 30), np.float32)
ys_ = np.arange(HS)[:, None, None]
v.art = Image.fromarray(np.clip(hz_ * 0.72 + murk * 0.28 * (1 - ys_ / HS * 0.6), 0, 255).astype(np.uint8)); v.ad = ImageDraw.Draw(v.art); ad = v.ad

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
v.render_faces(); ad, gd = v.ad, v.gd
for rr, col, w in ((AR + 0.56, ORANGE, 2.2), (AR - 0.56, mix(PINK, ORANGE, 0.5), 1.8)):     # the arch's lit edges
    v.tube([P((rr * math.cos(math.pi * i / 60), GY - 1.02, GZ + rr * math.sin(math.pi * i / 60))) for i in range(61)], col, w, 9)
for side in (-1, 1):
    for xo in (-1.02, 1.02):
        v.line3d((side * GX + xo, GY - 1.02, 1.6), (side * GX + xo, GY - 1.02, GZ - 1.2), ORANGE, 1.8, 8, steps=8)
    for zz in np.arange(2.2, GZ - 1.4, 0.8):              # fluting on the pillars
        pass
    for xo in (-0.5, 0.0, 0.5):
        v.line3d((side * GX + xo, GY - 1.03, 1.8), (side * GX + xo, GY - 1.03, GZ - 1.4), dim(PINK, 0.5), 1.0, 3, steps=6)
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
