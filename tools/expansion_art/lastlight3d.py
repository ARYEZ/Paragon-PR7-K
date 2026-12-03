# LAST LIGHT's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the black hole as approved (a glowing ring, its light bent over the top, a lone figure on a planet's edge), now
# seen from the ground (neon3d.py): the black hole hanging over the horizon, its disc lensed over and under the dark,
# mirrored in a still, shallow lake; slabs of rock on the shore, a small landed craft and a lone astronaut looking up.
# Our own design: no film's ships or imagery.
#
#   python3 -I tools/expansion_art/lastlight3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -14.0, 6.5), (0.0, 60.0, 3.5)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 820, 550, 795)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 470, 2280, 360, hue0=0.55)
S, WS, HS, hz = v.S, v.WS, v.HS, v.hz
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
r = random.Random(10)
hzS = int(hz * S)

# ---- the sky: black, stars ----
for y in range(0, min(hzS, HS)):
    ad.line([(0, y), (WS, y)], fill=mix((3, 0, 3), (26, 4, 12), (y / max(hzS, 1)) ** 3))
for _ in range(int(700 * WS / 2200)):
    x, y = r.uniform(0, WS), r.uniform(0, hzS); rr_ = r.choice((0.5, 0.5, 0.7, 1.0, 1.5)) * S
    ad.ellipse([x - rr_, y - rr_, x + rr_, y + rr_], fill=mix((40, 20, 30), (255, 215, 210), r.random() ** 2))
    if rr_ > 1.2 * S: gd.ellipse([x - 3 * rr_, y - 3 * rr_, x + 3 * rr_, y + 3 * rr_], fill=(70, 25, 35))

# ---- the black hole: the dark, its disc, the disc's far side bent over the top and under the bottom ----
bc = (WS * 0.5, HS * 0.43) if MODE == 'tall' else (WS * 0.8, HS * 0.33); R = (95 if MODE == 'tall' else 52) * S
bh = Image.new('RGB', (WS, HS)); bd = ImageDraw.Draw(bh)
def discBand(front):
    """The disc seen almost edge on: rings from hot inside to cool outside, the left side (coming at us) brighter."""
    for k in range(60):
        t = k / 59; rx = R * (1.25 + 1.75 * t); ry = rx * 0.13
        c = mix((255, 236, 220), mix(ORANGE, PINK, t), min(1, t * 2.2))
        a0, a1 = (0, 180) if front else (180, 360)
        steps = 90
        for j in range(steps):
            ang = math.radians(a0 + (a1 - a0) * j / steps); ang2 = math.radians(a0 + (a1 - a0) * (j + 1) / steps)
            dop = 0.55 + 0.45 * (-math.cos(ang))                        # brighter on the left
            p = (bc[0] + rx * math.cos(ang), bc[1] + ry * math.sin(ang)); q = (bc[0] + rx * math.cos(ang2), bc[1] + ry * math.sin(ang2))
            bd.line([p, q], fill=dim(c, (0.9 - 0.75 * t) * dop), width=max(1, int(1.2 * S)))
def lensArc(top):
    """The far side of the disc, its light bent round the dark: a thin bright arch over it and a smaller one under."""
    for k in range(26):
        t = k / 25; rr = R * (1.06 + (0.55 if top else 0.25) * t)
        c = mix((255, 236, 220), mix(ORANGE, PINK, t), min(1, t * 2))
        box = [bc[0] - rr, bc[1] - rr * (1.0 if top else 0.8), bc[0] + rr, bc[1] + rr * (1.0 if top else 0.8)]
        bd.arc(box, 180 if top else 0, 360 if top else 180, fill=dim(c, (0.85 - 0.7 * t) * (1.0 if top else 0.6)), width=max(1, int(1.3 * S)))
discBand(False)
lensArc(True); lensArc(False)
bd.ellipse([bc[0] - R, bc[1] - R, bc[0] + R, bc[1] + R], fill=(0, 0, 0))          # the dark
bd.arc([bc[0] - R * 1.02, bc[1] - R * 1.02, bc[0] + R * 1.02, bc[1] + R * 1.02], 0, 360, fill=(255, 200, 190), width=max(1, int(1.2 * S)))   # the photon ring
discBand(True)
for k in range(6):                                              # a haze of light round it all
    rr = R * (2.2 + 0.5 * k); hd.ellipse([bc[0] - rr * 1.5, bc[1] - rr * 0.6, bc[0] + rr * 1.5, bc[1] + rr * 0.6], fill=dim((140, 30, 40), 0.12))
mask_ = Image.new('L', (WS, HS)); md = ImageDraw.Draw(mask_); md.ellipse([bc[0] - R, bc[1] - R, bc[0] + R, bc[1] + R], fill=255)
starSky = v.art.copy()                                         # the sky without it, for the lake's mirror
v.art.paste((0, 0, 0), (0, 0), mask_)                           # no stars inside the dark
v.art = ImageChops.add(v.art, bh)
v.glow = ImageChops.add(v.glow, bh.filter(ImageFilter.GaussianBlur(2 * S)))
ad, gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); v.ad, v.gd = ad, gd
mc = (bc[0] + R * 2.75, bc[1] - R * 0.55); mr = R * 0.16             # a small moon at the edge of the disc's light
gd.ellipse([mc[0] - 1.5 * mr, mc[1] - 1.5 * mr, mc[0] + 1.5 * mr, mc[1] + 1.5 * mr], fill=(36, 10, 14))
ad.ellipse([mc[0] - mr, mc[1] - mr, mc[0] + mr, mc[1] + mr], fill=(210, 96, 76))      # lit on the side facing the disc
ad.ellipse([mc[0] - mr * 0.6, mc[1] - mr * 1.02, mc[0] + mr * 1.42, mc[1] + mr * 1.02], fill=(14, 3, 7))
x0, y0 = (WS * 0.12, hzS * 0.96) if MODE == 'tall' else (WS * 0.62, hzS * 0.95)   # a ship leaving orbit: its trail of light
x1, y1 = (WS * 0.3, hzS * 0.3) if MODE == 'tall' else (WS * 0.7, hzS * 0.2)
tr = [(x0 + (x1 - x0) * t + (x1 - x0) * 0.6 * t * (1 - t) * -1.2, y0 + (y1 - y0) * t ** 0.8) for t in np.linspace(0, 1, 40)]
for k in range(len(tr) - 1):
    t = k / (len(tr) - 1); c = mix(ORANGE, PINK, t)
    ad.line([tr[k], tr[k + 1]], fill=dim(c, 0.2 + 0.6 * t), width=max(1, int((0.6 + 1.2 * t) * S))); gd.line([tr[k], tr[k + 1]], fill=dim(c, 0.12 + 0.4 * t), width=int((3 + 4 * t) * S))
e = tr[-1]; gd.ellipse([e[0] - 7 * S, e[1] - 7 * S, e[0] + 7 * S, e[1] + 7 * S], fill=(230, 120, 120)); ad.ellipse([e[0] - 1.6 * S, e[1] - 1.6 * S, e[0] + 1.6 * S, e[1] + 1.6 * S], fill=(255, 240, 235))

# ---- the ground: dark, with a faint grid; far mountains ----
rr0 = random.Random(4); xs = np.linspace(-3000, 3000, 120)
mt = [P((x, 1500, 30 + 90 * rr0.random() ** 2)) for x in xs]
ad.polygon(mt + [(mt[-1][0], HS), (mt[0][0], HS)], fill=(8, 2, 5))
for a_, b_ in zip(mt, mt[1:]):
    c = v.neon(a_[0]); ad.line([a_, b_], fill=dim(c, 0.4), width=max(1, S)); gd.line([a_, b_], fill=dim(c, 0.2), width=4 * S)
for y in range(max(hzS, 0), HS):
    pass
for k in range(-80, 81):
    a, b = (k * 6.0, -10, 0), (k * 6.0, 1400, 0)
    ad.line([P(a), P(b)], fill=dim(GRIDC, 0.4), width=max(1, S)); gd.line([P(a), P(b)], fill=dim(GRIDC, 0.12), width=3 * S)
for k in range(-2, 120):
    a, b = (-800, k * 6.0, 0), (800, k * 6.0, 0)
    if v.depth(a) > 1: ad.line([P(a), P(b)], fill=dim(GRIDC, 0.38), width=max(1, S)); gd.line([P(a), P(b)], fill=dim(GRIDC, 0.1), width=3 * S)

# ---- the lake: still, shallow, mirroring the sky ----
LAKE = [(-400, 60), (-80, 26), (-30, 12), (-17, 13.5), (-6, 7.5), (6, 6.2), (16, 7.5), (40, 14), (120, 30), (400, 70), (400, 1300), (-400, 1300)]
LAKE = [(-x, y) for x, y in LAKE]                              # the camp's side of the shore on the right (the owner's word)
lq = [P((x, y, 0)) for x, y in LAKE]
lm = Image.new('L', (WS, HS)); ImageDraw.Draw(lm).polygon(lq, fill=255)
bhMask = ImageChops.lighter(bh.convert('L').point(lambda q: 255 if q > 6 else 0), mask_).filter(ImageFilter.MaxFilter(9))
mirrorSrc = v.art.copy(); mirrorSrc.paste(starSky, (0, 0), bhMask)  # the lake mirrors the stars and mountains, not the black hole
sky = mirrorSrc.crop((0, 0, WS, hzS)).transpose(Image.FLIP_TOP_BOTTOM)
refl = Image.new('RGB', (WS, HS)); refl.paste(sky, (0, hzS))
refl = refl.point(lambda q: int(q * 0.6))
ripple = Image.new('RGB', (WS, HS)); rpd = ImageDraw.Draw(ripple); rr_ = random.Random(6)
for _ in range(int(160 * WS / 2200)):                            # faint ripples across it
    y = rr_.uniform(hzS + 2, HS); x = rr_.uniform(0, WS); L = rr_.uniform(10, 60) * S * (y - hzS) / max(1, HS - hzS)
    rpd.line([(x, y), (x + L, y)], fill=(20, 4, 8), width=max(1, S))
refl = ImageChops.subtract(refl, ripple)
v.art.paste(refl, (0, 0), lm)
v.glow.paste(refl.point(lambda q: q // 4), (0, 0), lm)
glit = Image.new('RGB', (WS, HS)); gld = ImageDraw.Draw(glit); rg = random.Random(21)    # the disc's light streaking across the lake
for _ in range(int(900 * WS / 2200)):
    y = hzS + (rg.random() ** 1.6) * (HS - hzS) * 0.62; t = (y - hzS) / max(1, HS - hzS)
    wdt = (0.03 + 0.5 * t) * R * 2.2; x = bc[0] + rg.gauss(0, 1) * wdt * 0.5; L = rg.uniform(2, 9) * S * (0.4 + 3 * t)
    c = mix((255, 200, 170), mix(ORANGE, PINK, rg.random()), 0.6 + 0.4 * t)
    gld.line([(x - L, y), (x + L, y)], fill=dim(c, rg.uniform(0.25, 0.8) * (1.1 - t)), width=max(1, S))
glit2 = Image.new('RGB', (WS, HS)); glit2.paste(glit, (0, 0), lm)
v.art = ImageChops.add(v.art, glit2); v.glow = ImageChops.add(v.glow, glit2.filter(ImageFilter.GaussianBlur(2 * S)).point(lambda q: q // 2))
mist = Image.new('RGB', (WS, HS)); msd = ImageDraw.Draw(mist); rm_ = random.Random(8)   # mist drifting low over the water
for _ in range(26):
    y = hzS + rm_.uniform(0.01, 0.3) * (HS - hzS); x = rm_.uniform(-0.2, 1.0) * WS; L = rm_.uniform(0.15, 0.5) * WS; th = rm_.uniform(4, 14) * S
    msd.ellipse([x, y - th, x + L, y + th], fill=(rm_.randint(28, 46), 12, 18))
mist = mist.filter(ImageFilter.GaussianBlur(10 * S))
v.art = ImageChops.add(v.art, mist)
ad, gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); v.ad, v.gd = ad, gd
shore = lq[:10] if MODE == 'tall' else lq[:8]
ad, gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); v.ad, v.gd = ad, gd
for a_, b_ in zip(shore, shore[1:]):
    c = v.neon(a_[0]); ad.line([a_, b_], fill=mix(c, WHITE, 0.3), width=max(1, int(1.2 * S))); gd.line([a_, b_], fill=dim(c, 0.5), width=6 * S)

# ---- the shore: slabs of rock ----
def slab(x, y, w, d, h, seed):
    rr = random.Random(seed); tilt = rr.uniform(-0.35, 0.35) * h
    pts = [(x - w, y - d, 0), (x + w, y - d, 0), (x + w, y + d, 0), (x - w, y + d, 0)]
    top = [(x - w * 0.85, y - d * 0.8, h + tilt), (x + w * 0.9, y - d * 0.75, h - tilt), (x + w * 0.8, y + d * 0.85, h - tilt * 0.6), (x - w * 0.9, y + d * 0.8, h + tilt * 0.6)]
    v.face(3, top, (0, 0, 1))
    for i in range(4):
        j = (i + 1) % 4; e1 = np.subtract(pts[j], pts[i]); e2 = np.subtract(top[i], pts[i]); n = np.cross(e1, e2)
        v.face(3, [pts[i], pts[j], top[j], top[i]], tuple(n))
for i, (x, y, w, d, h) in enumerate(((10, 3.5, 2.0, 1.5, 1.3), (15, 6, 2.8, 2.0, 2.2), (-3.5, 2.0, 0.9, 0.7, 0.5), (7, 1.5, 0.8, 0.6, 0.5),
                                     (22, 24, 2.6, 1.8, 1.6), (-30, 40, 3.5, 2.5, 2.5), (-21, 6, 2.0, 1.6, 1.4), (4, 0.6, 0.5, 0.4, 0.3),
                                     (30, 60, 4, 3, 3), (-60, 90, 6, 4, 5), (60, 100, 7, 4, 4.0), (19, 2.0, 1.4, 1.1, 0.9))):
    if x > 0: continue                                         # only the camp's side keeps its rocks (the owner's word)
    slab(-x, y, w, d, h, i)                                    # mirrored: the camp is on the right

# ---- the lander: a small craft of our own, on four legs, its ramp down ----
LX, LY = (12.0, 9.0) if MODE == 'tall' else (12.0, 9.0)
v.box(4, LX - 2.4, LX + 2.4, LY - 1.8, LY + 1.8, 1.6, 3.4)                    # the hull
v.box(4, LX - 1.6, LX + 1.6, LY - 1.2, LY + 1.2, 3.4, 4.4)                    # the cabin
v.box(4, LX - 0.5, LX + 0.5, LY - 0.4, LY + 0.4, 4.4, 5.4)                    # the mast
for sx in (-1, 1):
    for sy in (-1, 1):
        v.rod(4, (LX + sx * 2.0, LY + sy * 1.4, 1.8), (LX + sx * 3.1, LY + sy * 2.2, 0.15), 0.12)
        v.box(4, LX + sx * 3.1 - 0.35, LX + sx * 3.1 + 0.35, LY + sy * 2.2 - 0.35, LY + sy * 2.2 + 0.35, 0, 0.12)
v.boxAlong(4, (LX - 2.4, LY - 0.3, 1.7), (LX - 4.6, LY - 0.3, 0.05), 1.3, 0.12)   # the ramp

DX, DY, DS = -7.5, 4.6, 1.3                                     # a dish on its own on the left shore, turned to the sky: still calling home
v.rod(4, (DX, DY, 0), (DX, DY, 2.6 * DS), 0.09 * DS)
for sx_, sy_ in ((-0.7, -0.4), (0.7, -0.4), (0, 0.8)):
    v.rod(4, (DX + sx_ * DS, DY + sy_ * DS, 0), (DX, DY, 1.4 * DS), 0.06 * DS)
ax_ = np.array((0.35, -0.4, 0.85)); ax_ /= np.linalg.norm(ax_); dc = np.array((DX, DY, 2.8 * DS))
v.cyl(4, tuple(dc - ax_ * 0.08 * DS), tuple(dc + ax_ * 0.08 * DS), 1.0 * DS, n=24)   # the dish
v.rod(4, tuple(dc), tuple(dc + ax_ * 1.0 * DS), 0.04 * DS)                           # its feed

# ---- the astronaut at the water's edge, looking up ----
AX, AY = 0.5, 4.6
v.boxAlong(6, (AX - 0.12, AY, 0.0), (AX - 0.12, AY + 0.02, 0.85), 0.2, 0.22, up=(0, 1, 0))
v.boxAlong(6, (AX + 0.12, AY, 0.0), (AX + 0.12, AY + 0.02, 0.85), 0.2, 0.22, up=(0, 1, 0))
v.box(6, AX - 0.28, AX + 0.28, AY - 0.18, AY + 0.18, 0.85, 1.55)              # the suit
v.box(6, AX - 0.24, AX + 0.24, AY - 0.42, AY - 0.18, 0.95, 1.5)               # the pack, on its back towards us
for sx in (-1, 1): v.boxAlong(6, (AX + sx * 0.32, AY, 1.5), (AX + sx * 0.38, AY + 0.02, 0.95), 0.14, 0.14, up=(0, 1, 0))
v.sphere(6, (AX, AY + 0.05, 1.76), 0.22)                                      # the helmet
poolL = Image.new('L', (WS, HS)); pd_ = ImageDraw.Draw(poolL)     # the disc's faint light on the shore round the astronaut
pc_ = P((AX, AY - 1.5, 0)); prx = float(v.px(5.5, (AX, AY - 1.5, 0))); pd_.ellipse([pc_[0] - prx, pc_[1] - prx * 0.32, pc_[0] + prx, pc_[1] + prx * 0.32], fill=255)
poolL = poolL.filter(ImageFilter.GaussianBlur(prx * 0.35))
v.art = Image.composite(Image.new('RGB', (WS, HS), (58, 18, 20)), v.art, poolL.point(lambda q: int(q * 0.8)))
shL = Image.new('L', (WS, HS)); shd = ImageDraw.Draw(shL)        # the astronaut's shadow, cast towards us by the disc's light
sp = [P((AX - 0.25, AY + 0.1, 0.01)), P((AX + 0.25, AY + 0.1, 0.01)), P((AX + 0.45, AY - 3.6, 0.01)), P((AX + 0.05, AY - 4.2, 0.01)), P((AX - 0.35, AY - 3.6, 0.01))]
shd.polygon(sp, fill=235); shL = shL.filter(ImageFilter.GaussianBlur(1.5 * S))
v.art = Image.composite(Image.new('RGB', (WS, HS), (3, 0, 2)), v.art, shL)
v.ad = ImageDraw.Draw(v.art)
mask = v.render_faces()
ad, gd = v.ad, v.gd
# lights: the lander's windows and beacon, the suit's lamp
for k in range(3):
    q = [P((LX - 1.2 + k * 0.9, LY - 1.21, 3.7)), P((LX - 0.6 + k * 0.9, LY - 1.21, 3.7)), P((LX - 0.6 + k * 0.9, LY - 1.21, 4.1)), P((LX - 1.2 + k * 0.9, LY - 1.21, 4.1))]
    ad.polygon(q, fill=(255, 150, 110)); gd.polygon(q, fill=(200, 60, 30))
b = P((LX, LY, 5.6)); br = v.px(0.1, (LX, LY, 5.6))
gd.ellipse([b[0] - 6 * br, b[1] - 6 * br, b[0] + 6 * br, b[1] + 6 * br], fill=(200, 30, 50)); ad.ellipse([b[0] - br, b[1] - br, b[0] + br, b[1] + br], fill=(255, 190, 190))
lc_ = P((LX - 1.5, LY - 2.0, 0)); lrx = v.px(7.0, (LX - 1.5, LY - 2, 0)); lry = lrx * 0.22      # the camp's warm light on the ground
for k in range(7):
    f = 1 - k / 7; hd.ellipse([lc_[0] - lrx * f, lc_[1] - lry * f, lc_[0] + lrx * f, lc_[1] + lry * f], fill=dim((200, 80, 30), 0.1))
    gd.ellipse([lc_[0] - lrx * f * 0.6, lc_[1] - lry * f * 0.6, lc_[0] + lrx * f * 0.6, lc_[1] + lry * f * 0.6], fill=dim((160, 60, 24), 0.08))
if MODE != 'tall':                                                 # a slow ripple running across the water under the title
    rp = [P((x, 52 + 6.0 * math.sin(x * 0.05) + 2.0 * math.sin(x * 0.13), 0.02)) for x in np.linspace(-260, -30, 260)]
    rp = [p for p in rp if p[0] > 0]
    for k in range(len(rp) - 1):
        c = v.neon(rp[k][0]); f = 0.25 + 0.5 * (k / len(rp))
        ad.line([rp[k], rp[k + 1]], fill=dim(c, f), width=max(1, S)); gd.line([rp[k], rp[k + 1]], fill=dim(c, f * 0.5), width=5 * S)
ram = [P((LX - 2.4, LY - 0.3, 1.7)), P((LX - 4.6, LY - 0.3, 0.05))]               # light spilling down the ramp
gd.line(ram, fill=(160, 50, 30), width=10 * S)
h_ = P((AX + 0.12, AY - 0.43, 1.42)); hr = v.px(0.04, (AX, AY, 1.4))             # a small light on the pack
gd.ellipse([h_[0] - 5 * hr, h_[1] - 5 * hr, h_[0] + 5 * hr, h_[1] + 5 * hr], fill=(200, 60, 40)); ad.ellipse([h_[0] - hr, h_[1] - hr, h_[0] + hr, h_[1] + hr], fill=(255, 200, 180))
FX_, FY_ = 4.5, 6.2                                              # a marker planted on the shore, its flag hanging
v_pole = [P((FX_, FY_, 0)), P((FX_, FY_, 2.2))]
ad.line(v_pole, fill=(255, 170, 160), width=max(1, S)); gd.line(v_pole, fill=(160, 40, 50), width=4 * S)
flag = [P((FX_, FY_, 2.2)), P((FX_ + 0.9, FY_, 2.1)), P((FX_ + 0.85, FY_, 1.55)), P((FX_, FY_, 1.65))]
ad.polygon(flag, fill=(40, 6, 14), outline=(255, 80, 110)); gd.line(flag + flag[:1], fill=(180, 30, 60), width=4 * S)
for k in range(12):                                                 # a second trail of prints, smaller, wandering to the rocks
    t = k / 11; x = AX - 0.2 + (-13.0 - AX) * t + 0.5 * math.sin(t * 5); y = AY - 0.8 + (2.8 - (AY - 0.8)) * t + (0.15 if k % 2 else -0.15)
    c = P((x, y, 0.01)); fr = v.px(0.1, (x, y, 0))
    ad.ellipse([c[0] - fr, c[1] - fr * 0.4, c[0] + fr, c[1] + fr * 0.4], fill=(90, 34, 34))
hc = P((AX, AY + 0.05, 1.76)); hrr = v.px(0.24, (AX, AY, 1.76))     # the helmet's rim catching the disc's glow
ad.arc([hc[0] - hrr, hc[1] - hrr, hc[0] + hrr, hc[1] + hrr], 200, 340, fill=(255, 190, 170), width=max(1, S))
gd.arc([hc[0] - 1.6 * hrr, hc[1] - 1.6 * hrr, hc[0] + 1.6 * hrr, hc[1] + 1.6 * hrr], 190, 350, fill=(220, 90, 70), width=4 * S)
fp = random.Random(2)                                              # footprints from the lander to the edge
for k in range(9):
    t = k / 8; x = LX - 4.6 + (AX - (LX - 4.6)) * t; y = LY - 0.3 + (AY - 0.6 - (LY - 0.3)) * t + (0.2 if k % 2 else -0.2)
    c = P((x, y, 0.01)); fr = v.px(0.14, (x, y, 0))
    ad.ellipse([c[0] - fr, c[1] - fr * 0.4, c[0] + fr, c[1] + fr * 0.4], fill=(110, 40, 40))
out = v.render(halo=110)
scene = out.resize((v.W, v.H), Image.LANCZOS)

# ---- the title, as before: Cormorant Garamond, light ----
g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('LAST LIGHT', 'CormorantGaramond%5Bwght%5D.ttf', 118, 160, 'clean', spacing=14, variation=[300])
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_LL.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    w['finish'](np.asarray(scene, np.float32), w['wideTitle'](('drawn', (s, al), {})), 'LL')
