# SANDSEA's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the desert as approved (a colossal robed figure standing on the horizon before a low sun, broken pillars, dunes
# with lit crests, drifting sand), now built as solid shapes seen by a low camera (neon3d.py): the colossus and the
# ruins in black gloss with neon edges, the dunes rolling away in perspective. Our own design: no film's imagery.
#
#   python3 -I tools/expansion_art/sandsea3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -24.0, 15.0), (0.0, 120.0, 26.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 760, 550, 720)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 470, 2330, 330, hue0=0.55)
S, WS, HS, hz = v.S, v.WS, v.HS, v.hz
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
r = random.Random(28)
CY = 170.0                                                   # where the colossus stands

# ---- the sky: dusk, burning low; two moons ----
hzS = int(hz * S)
for y in range(0, min(hzS, HS)):
    ad.line([(0, y), (WS, y)], fill=mix((5, 1, 3), (120, 26, 14), (y / max(hzS, 1)) ** 2.4))
for y in range(max(hzS, 0), HS):
    ad.line([(0, y), (WS, y)], fill=mix((40, 10, 6), (8, 2, 2), ((y - hzS) / max(1, HS - hzS)) ** 0.5))
for (mx, mz, mr) in ((-70, 120, 5.5), (-52, 132, 3.0)):
    c = P((mx, 400, mz)); rr_ = v.px(mr, (mx, 400, mz))
    ad.ellipse([c[0] - rr_, c[1] - rr_, c[0] + rr_, c[1] + rr_], fill=(150, 110, 120))
    ad.ellipse([c[0] - rr_ * 0.75 + rr_ * 0.35, c[1] - rr_ * 0.85, c[0] + rr_ * 1.1 + rr_ * 0.35, c[1] + rr_ * 0.85], fill=mix((5, 1, 3), (120, 26, 14), 0.15))
    hd.ellipse([c[0] - 3 * rr_, c[1] - 3 * rr_, c[0] + 3 * rr_, c[1] + 3 * rr_], fill=(40, 20, 30))
# the low sun behind the colossus
sc_ = P((0, 400, 30)); R_ = v.px(95, (0, 400, 30))
sun = Image.new('RGB', (WS, HS)); sd = ImageDraw.Draw(sun)
for k in range(8):
    rk = R_ * (1.9 - 0.11 * k); sd.ellipse([sc_[0] - rk, sc_[1] - rk, sc_[0] + rk, sc_[1] + rk], fill=dim((200, 50, 14), 0.06 + 0.04 * k))
sd.ellipse([sc_[0] - R_, sc_[1] - R_, sc_[0] + R_, sc_[1] + R_], fill=(235, 76, 30))
sd.ellipse([sc_[0] - R_ * 0.8, sc_[1] - R_ * 0.8, sc_[0] + R_ * 0.8, sc_[1] + R_ * 0.8], fill=(250, 92, 40))
sun = sun.filter(ImageFilter.GaussianBlur(1.5 * S))
v.art = ImageChops.add(v.art, sun); v.glow = ImageChops.add(v.glow, sun.point(lambda q: q // 6))
ad, gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); v.ad, v.gd = ad, gd

# ---- the dunes: ridges far to near, each a dark slope under a lit crest ----
def crest(y, amp, seed, x0=-400, x1=400, n=140):
    rr = random.Random(seed); ph = [rr.uniform(0, 6.3) for _ in range(3)]; fr = [rr.uniform(0.02, 0.04), rr.uniform(0.05, 0.09), rr.uniform(0.13, 0.2)]
    return [(x, y + 4 * math.sin(x * 0.03 + ph[0]), amp * (0.55 + 0.3 * math.sin(x * fr[0] + ph[0]) + 0.12 * math.sin(x * fr[1] + ph[1]) + 0.04 * math.sin(x * fr[2] + ph[2])))
            for x in np.linspace(x0, x1, n)]
DUNES = [(330, 26, 3), (270, 22, 4), (220, 18, 5)]          # behind the colossus
NEAR = [(130, 10, 6), (95, 9, 7), (62, 8, 8), (36, 7, 9), (16, 6, 10), (2, 5.2, 11)]
def drawDune(y, amp, seed):
    pts = crest(y, amp, seed); q = [P(p) for p in pts if v.depth(p) > 1]
    if len(q) < 2: return
    poly = q + [(q[-1][0], HS * 2), (q[0][0], HS * 2)]
    lit = min(1.0, 60 / max(v.depth(pts[len(pts) // 2]), 1))
    ad.polygon(poly, fill=mix((16, 4, 3), (70, 18, 10), lit))
    for x0 in range(0, len(q) - 1):                           # the crest: neon by its place across the picture
        c = v.neon(q[x0][0])
        ad.line([q[x0], q[x0 + 1]], fill=mix(c, WHITE, 0.25), width=max(1, int((1.0 + 1.6 * lit) * S)))
        gd.line([q[x0], q[x0 + 1]], fill=dim(c, 0.4 + 0.5 * lit), width=int((3 + 4 * lit) * S))
    # wind ripples down the near slope
    rr = random.Random(seed + 50)
    for _ in range(int(14 * lit) + 2):
        xx = rr.uniform(-60, 60); pts_ = [(xx + u, y - 2 - rr.uniform(0, 3), 0.2) for u in np.linspace(0, rr.uniform(4, 12), 8)]
        qq = [P(p) for p in pts_ if v.depth(p) > 1]
        if len(qq) > 1: ad.line(qq, fill=mix((40, 10, 6), (110, 30, 14), lit), width=max(1, S))
for d in DUNES: drawDune(*d)

# ---- the colossus: a robed giant, hooded, hands folded, standing in the sand ----
def frustumY(group, cx, cy, z0, z1, w0, w1, d0, d1):
    B = [(cx - w0, cy - d0, z0), (cx + w0, cy - d0, z0), (cx + w0, cy + d0, z0), (cx - w0, cy + d0, z0)]
    T = [(cx - w1, cy - d1, z1), (cx + w1, cy - d1, z1), (cx + w1, cy + d1, z1), (cx - w1, cy + d1, z1)]
    h = z1 - z0
    for i in range(4):
        j = (i + 1) % 4; n = [(0, -h, d0 - d1), (h, 0, w0 - w1), (0, h, d0 - d1), (-h, 0, w0 - w1)][i]
        v.face(group, [B[i], B[j], T[j], T[i]], n, detail=folds if i == 0 else None)
    v.face(group, T, (0, 0, 1))
def folds(view, fc, rd, rgd, nc):                            # the robe's folds, carved down its front
    p0, p1, p2, p3 = fc['pts']
    for u in (0.2, 0.34, 0.5, 0.66, 0.8):
        a = view.proj(p0 + (p1 - p0) * u); b = view.proj(p3 + (p2 - p3) * (0.5 + (u - 0.5) * 0.7))
        rd.line([a, b], fill=dim(nc, 0.55) + (255,), width=max(1, S)); rgd.line([a, b], fill=dim(nc, 0.25), width=3 * S)
for d in NEAR: drawDune(*d)                                     # the near dunes, under the ruins standing on them
frustumY(3, 0, CY, 0, 8, 30, 24, 12, 10)                        # the robe's hem, spread on the sand
frustumY(3, 0, CY, 8, 42, 24, 16, 10, 8)                         # the robe to the waist
frustumY(3, 0, CY, 42, 70, 16, 21, 8, 8)                         # the chest, widening
frustumY(3, 0, CY, 70, 77, 21, 22, 8, 8)                         # the shoulders, broad
frustumY(3, 0, CY, 77, 84, 22, 11, 8, 7)                         # sloping in to the neck
frustumY(3, 0, CY - 0.5, 84, 104, 10.0, 6.0, 7.5, 5.5)          # the hood, its cowl wide
frustumY(3, 0, CY - 0.5, 104, 110, 6.0, 0.8, 5.5, 1.0)          # its peak
# its left arm across the body, its right holding a staff out at its side
v.cyl(5, (-17.5, CY - 9.5, 74), (-11, CY - 12.5, 58), 3.0, n=10)
v.cyl(5, (-11, CY - 12.5, 58), (-2, CY - 13.5, 54), 2.7, n=10)
v.box(5, -3, 3, CY - 15.5, CY - 12, 50, 57)                      # its left hand
v.cyl(5, (17.5, CY - 9.5, 74), (22, CY - 11.5, 60), 3.0, n=10)
v.cyl(5, (22, CY - 11.5, 60), (25, CY - 12.5, 52), 2.7, n=10)
v.cyl(4, (26, CY - 12.5, 0), (26, CY - 12.5, 118), 1.1, n=8)     # the staff
v.box(5, 23, 29, CY - 15, CY - 10.5, 49, 57)                     # its right hand on the staff
v.box(3, -30, -22, CY - 5, CY + 5, 0, 6)                        # the plinth's broken stones at its feet
v.box(3, 21, 30, CY - 6, CY + 3, 0, 4.5)

# ---- the ruins: broken pillars and a fallen arch on the near dunes ----
def pillar(x, y, h, w, broken):
    v.box(4, x - w * 1.3, x + w * 1.3, y - w * 1.3, y + w * 1.3, 0, w * 0.6)
    v.box(4, x - w, x + w, y - w, y + w, w * 0.6, h)
    if broken:                                                 # a jagged top: two stubs
        v.box(4, x - w, x, y - w, y + w, h, h + w * 1.6); v.box(4, x, x + w * 0.6, y - w, y + w, h, h + w * 0.7)
    else:
        v.box(4, x - w * 1.25, x + w * 1.25, y - w * 1.25, y + w * 1.25, h, h + w * 0.5)
for x, y, h, w, b in ((-22, 48, 14, 1.4, True), (-15, 52, 9, 1.4, True), (20, 44, 16, 1.5, False), (27, 40, 6, 1.5, True), (-34, 70, 18, 1.8, False), (36, 75, 11, 1.8, True)):
    pillar(x, y, h, w, b)
v.boxAlong(4, (20, 44, 16.5), (8, 50, 2.5), 2.2, 1.5)          # a lintel fallen against the pillar
for _ in range(12):                                            # tumbled blocks half-buried
    x, y = r.uniform(-40, 40), r.uniform(26, 80); s_ = r.uniform(0.8, 2.0)
    if abs(x) < 6: continue
    v.box(4, x - s_, x + s_, y - s_ * 0.8, y + s_ * 0.8, 0, s_ * r.uniform(0.6, 1.4))

mask = v.render_faces()
ad, gd = v.ad, v.gd
face = [P((-4.0, CY - 7.1, 88)), P((4.0, CY - 7.1, 88)), P((3.0, CY - 6.4, 100)), P((0, CY - 6.2, 103)), P((-3.0, CY - 6.4, 100))]
ad.polygon(face, fill=(3, 0, 0)); gd.polygon(face, fill=(0, 0, 0))
for sx in (-1, 1):
    c = P((sx * 1.6, CY - 7.2, 94)); rr_ = v.px(0.55, (0, CY, 94))
    gd.ellipse([c[0] - 4 * rr_, c[1] - 2 * rr_, c[0] + 4 * rr_, c[1] + 2 * rr_], fill=(255, 40, 10))
    ad.ellipse([c[0] - rr_, c[1] - 0.5 * rr_, c[0] + rr_, c[1] + 0.5 * rr_], fill=(255, 130, 70))
c = P((26, CY - 12.5, 120)); rr_ = v.px(1.6, (26, CY, 120))   # the staff's stone, burning
gd.ellipse([c[0] - 5 * rr_, c[1] - 5 * rr_, c[0] + 5 * rr_, c[1] + 5 * rr_], fill=(110, 14, 4))
gd.ellipse([c[0] - 2 * rr_, c[1] - 2 * rr_, c[0] + 2 * rr_, c[1] + 2 * rr_], fill=(230, 40, 8))
ad.polygon([(c[0], c[1] - 1.4 * rr_), (c[0] + rr_, c[1]), (c[0], c[1] + 1.4 * rr_), (c[0] - rr_, c[1])], fill=(255, 96, 40))

# ---- travellers crossing a dune crest, small against the sun ----
def walker(x, y, h, col):
    base = P((x, y, 0)); s_ = v.px(h, (x, y, 0))
    body = [(base[0] - 0.22 * s_, base[1]), (base[0] - 0.12 * s_, base[1] - 0.75 * s_), (base[0], base[1] - s_), (base[0] + 0.12 * s_, base[1] - 0.75 * s_), (base[0] + 0.22 * s_, base[1])]
    ad.polygon(body, fill=(6, 1, 1)); gd.line(body, fill=dim(col, 0.5), width=2 * S)
    ad.line([(base[0] + 0.3 * s_, base[1] + 0.05 * s_), (base[0] + 0.22 * s_, base[1] - 1.15 * s_)], fill=(6, 1, 1), width=max(1, int(0.06 * s_)))   # a staff
yC = 130.0
for k, x in enumerate((-28, -24.5, -21, -17.5, -14)):
    pts = crest(yC, 10, 6); z = min(pts, key=lambda p: abs(p[0] - x))[2]
    base = (x, yC + 4 * math.sin(x * 0.03), z)
    s_ = v.px(1.8, base); b = P(base)
    body = [(b[0] - 0.22 * s_, b[1]), (b[0] - 0.12 * s_, b[1] - 0.75 * s_), (b[0], b[1] - s_), (b[0] + 0.12 * s_, b[1] - 0.75 * s_), (b[0] + 0.22 * s_, b[1])]
    ad.polygon(body, fill=(6, 1, 1))
    ad.line([(b[0] + 0.3 * s_, b[1] + 0.05 * s_), (b[0] + 0.22 * s_, b[1] - 1.15 * s_)], fill=(6, 1, 1), width=max(1, int(0.08 * s_)))
out = v.render(halo=90)

# ---- sand blowing across everything ----
sand = Image.new('RGB', (WS, HS)); sdd = ImageDraw.Draw(sand); rr = random.Random(4)
for _ in range(int(900 * WS / 2200)):
    x, y = rr.uniform(-0.1 * WS, WS), rr.uniform(0.3 * HS, HS); L = rr.uniform(6, 30) * S
    sdd.line([(x, y), (x + L, y + 0.08 * L)], fill=dim((230, 120, 70), rr.uniform(0.08, 0.3)), width=max(1, S // 2 + 1))
out = ImageChops.add(out, sand.filter(ImageFilter.GaussianBlur(0.8 * S)))
scene = out.resize((v.W, v.H), Image.LANCZOS)

# ---- the title, as before: carved Cinzel ----
g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('SANDSEA', 'Cinzel%5Bwght%5D.ttf', 170, 150, 'carved', spacing=28, variation=[900])
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_SS.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    w['finish'](np.asarray(scene, np.float32), w['wideTitle'](('drawn', (s, al), {})), 'SS')
