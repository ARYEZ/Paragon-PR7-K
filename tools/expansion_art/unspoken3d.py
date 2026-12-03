# UNSPOKEN's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (inside a dark chamber, a vast wall of glass, bright swirling mist beyond it with a dark
# shape half seen in it, a lone figure with a hand raised to the glass), now built in depth (neon3d.py): the glass in
# perspective, its tall panes and ledge in neon, ribs along the chamber's walls and ceiling, the glass reflected in a
# glossy floor; the mist kept soft and painted, as the owner chose. Our own design: no film's imagery.
#
#   python3 -I tools/expansion_art/unspoken3d.py <fonts folder> <out folder> [tall|wide]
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

GY = 18.0                                                          # the glass wall's plane
GX0, GX1, GZ = -15.0, 15.0, 17.0                                   # its width and height
if MODE == 'tall':
    CAM, TARGET = (-2.0, -3.0, 1.6), (0.5, GY, 6.5)
    v = View(g, 1100, 1260, 2, CAM, TARGET, 560, 550, 760)
else:
    CAM, TARGET = (-9.0, -6.0, 1.6), (1.0, GY, 6.5)
    v = View(g, 2840, 570, 2, CAM, TARGET, 470, 2250, 330, hue0=0.55)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
r = random.Random(53)

# ---- the chamber: black ----
for y in range(HS):
    ad.line([(0, y), (WS, y)], fill=mix((10, 2, 4), (2, 0, 1), y / HS))

# ---- beyond the glass: the mist, painted soft, and the shape in it ----
gq = [P((GX0, GY, 0)), P((GX1, GY, 0)), P((GX1, GY, GZ)), P((GX0, GY, GZ))]
mist = Image.new('RGB', (WS, HS)); md = ImageDraw.Draw(mist)
ys_ = [q[1] for q in gq]; top_, bot_ = min(ys_), max(ys_)
for y in range(int(top_), int(bot_) + 1):
    t = (y - top_) / max(1, bot_ - top_); md.line([(0, y), (WS, y)], fill=mix((110, 40, 50), (40, 10, 18), t))
for _ in range(170):                                               # swirls of mist, on the glass's own plane
    p = (r.uniform(GX0, GX1), GY + 1, r.uniform(0, GZ)); q = P(p); rr = v.px(r.uniform(2, 6), p)
    md.ellipse([q[0] - rr, q[1] - rr * 0.55, q[0] + rr, q[1] + rr * 0.55], fill=mix((140, 46, 58), (240, 130, 110), r.random() ** 0.7))
mist = mist.filter(ImageFilter.GaussianBlur(20 * S))
shape = Image.new('L', (WS, HS)); sd = ImageDraw.Draw(shape)       # something vast, half seen: no limbs, only a presence
c0 = P((2.0, GY + 20, 9.0)); rx = v.px(6.5, (2.0, GY + 20, 9)); ry = v.px(8.5, (2.0, GY + 20, 9))
sd.ellipse([c0[0] - rx, c0[1] - ry, c0[0] + rx, c0[1] + ry], fill=245)
c1 = P((2.0, GY + 20, 1.5)); rx1 = v.px(4.5, (2.0, GY + 20, 1.5))
sd.ellipse([c1[0] - rx1, c1[1] - rx1 * 1.6, c1[0] + rx1, c1[1] + rx1 * 0.6], fill=200)
shape = shape.filter(ImageFilter.GaussianBlur(18 * S))
mist = Image.composite(Image.new('RGB', (WS, HS), (10, 2, 5)), mist, shape)
gm = Image.new('L', (WS, HS)); ImageDraw.Draw(gm).polygon(gq, fill=255)
v.art.paste(mist, (0, 0), gm)
hd.polygon(gq, fill=(70, 26, 32))                                  # the glass's light spilling into the chamber
# its reflection in the glossy floor
rq = [P((GX0, GY, 0)), P((GX1, GY, 0)), P((GX1, GY, -GZ)), P((GX0, GY, -GZ))]
refl = mist.transpose(Image.FLIP_TOP_BOTTOM)
yb = int(bot_); shift = int(2 * yb - HS)
reflImg = Image.new('RGB', (WS, HS)); reflImg.paste(refl, (0, shift))
rmask = Image.new('L', (WS, HS)); ImageDraw.Draw(rmask).polygon(rq, fill=200)
grad = Image.linear_gradient('L').resize((WS, HS)); grad = ImageChops.invert(grad)
v.art.paste(reflImg, (0, 0), ImageChops.multiply(rmask, Image.eval(grad, lambda q: q)))
ad = ImageDraw.Draw(v.art)

# ---- the floor's grid, faint ----
for k in range(-60, 61, 3):
    a, b = P((k, CAM[1] + 1.5, 0)), P((k, GY, 0))
    ad.line([a, b], fill=dim(GRIDC, 0.35), width=max(1, S))
for yy in range(int(CAM[1]) + 2, int(GY), 3):
    if v.depth((0, yy, 0)) > 1: ad.line([P((-60, yy, 0)), P((60, yy, 0))], fill=dim(GRIDC, 0.3), width=max(1, S))

# ---- the frame: tall panes, a ledge across; ribs along the chamber ----
for k in range(1, 4):
    x = GX0 + k * (GX1 - GX0) / 4
    v.box(2, x - 0.35, x + 0.35, GY - 0.6, GY, 0, GZ)
v.box(2, GX0, GX1, GY - 1.0, GY, 2.0, 2.35)                          # the ledge
v.box(2, GX0 - 0.6, GX0, GY - 0.6, GY, 0, GZ); v.box(2, GX1, GX1 + 0.6, GY - 0.6, GY, 0, GZ)
v.box(2, GX0 - 0.6, GX1 + 0.6, GY - 0.6, GY, GZ, GZ + 0.6)
for k in range(3):                                                 # ribs: the chamber's walls and ceiling, curving over
    yy = GY - 3 - k * 5
    if yy < CAM[1] + (2 if MODE == 'tall' else 14): continue
    pts = [(GX0 - 3, yy, 0), (GX0 - 4.5, yy, GZ * 0.6), (GX0 + 2, yy, GZ + 4), (GX1 - 2, yy, GZ + 4), (GX1 + 4.5, yy, GZ * 0.6), (GX1 + 3, yy, 0)]
    for a, b in zip(pts, pts[1:]):
        v.boxAlong(1, a, b, 0.6, 0.6, up=(0, 1, 0))

# ---- the figure, a hand raised to the glass ----
FX, FY = -2.0, GY - 1.6
for sx in (-1, 1): v.box(5, FX + sx * 0.13 - 0.08, FX + sx * 0.13 + 0.08, FY - 0.09, FY + 0.09, 0, 0.85)
v.box(5, FX - 0.24, FX + 0.24, FY - 0.14, FY + 0.14, 0.85, 1.6, fill=(6, 1, 3))
v.sphere(5, (FX, FY, 1.82), 0.17, n=6)
v.boxAlong(5, (FX - 0.24, FY, 1.5), (FX - 0.3, FY, 0.85), 0.11, 0.11, up=(0, 1, 0))
HAND = (FX + 0.5, GY - 0.15, 2.45)
F2X, F2Y = FX - 3.2, FY - 4.5                                      # a second figure a few steps back, watching
for sx in (-1, 1): v.box(5, F2X + sx * 0.13 - 0.08, F2X + sx * 0.13 + 0.08, F2Y - 0.09, F2Y + 0.09, 0, 0.85)
v.box(5, F2X - 0.24, F2X + 0.24, F2Y - 0.14, F2Y + 0.14, 0.85, 1.6, fill=(6, 1, 3))
v.sphere(5, (F2X, F2Y, 1.82), 0.17, n=6)
for sx in (-1, 1): v.boxAlong(5, (F2X + sx * 0.24, F2Y, 1.5), (F2X + sx * 0.28, F2Y, 0.85), 0.11, 0.11, up=(0, 1, 0))
v.boxAlong(5, (FX + 0.22, FY, 1.55), HAND, 0.11, 0.11, up=(0, 0, 1))
mask = v.render_faces()
ad, gd = v.ad, v.gd

# the figure as a silhouette against the light, the touch glowing
hp = P(HAND); hr = v.px(0.4, HAND)
gd.ellipse([hp[0] - hr * 0.9, hp[1] - hr * 0.9, hp[0] + hr * 0.9, hp[1] + hr * 0.9], fill=(255, 190, 180))
ad.ellipse([hp[0] - hr * 0.25, hp[1] - hr * 0.25, hp[0] + hr * 0.25, hp[1] + hr * 0.25], fill=(255, 245, 240))
for k in range(3):                                                 # ripples on the glass from the touch
    rr_ = v.px(0.35 + 0.35 * k, HAND)
    ad.ellipse([hp[0] - rr_, hp[1] - rr_, hp[0] + rr_, hp[1] + rr_], outline=dim((255, 200, 200), 0.5 - 0.13 * k), width=max(1, S))
# faint rings of light answering on the glass beyond the hand: our own geometry, circles and dots like orbits
def ringOnGlass(cx, cz, rad, k, dots=0, rr=None):
    pts = [P((cx + rad * math.cos(t), GY + 0.05, cz + rad * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 64)]
    ad.line(pts, fill=dim((255, 225, 225), k), width=max(1, S)); gd.line(pts, fill=dim(PINK, k * 0.6), width=4 * S)
    for j in range(dots):
        t = 2 * math.pi * (j / dots + (rr.random() * 0.1 if rr else 0)); q = P((cx + rad * math.cos(t), GY + 0.05, cz + rad * math.sin(t)))
        d = v.px(0.12, (cx, GY, cz)); ad.ellipse([q[0] - d, q[1] - d, q[0] + d, q[1] + d], fill=dim((255, 235, 235), k + 0.2))
rw = random.Random(4)
for cx, cz, rad in ((2.8, 4.2, 1.6), (5.6, 6.5, 1.0), (1.0, 7.4, 0.7)):
    ringOnGlass(cx, cz, rad, 0.75, dots=rw.randint(3, 6), rr=rw); ringOnGlass(cx, cz, rad * 0.62, 0.45)
# light rays from the glass into the dark chamber, dust in them
rays = Image.new('RGB', (WS, HS)); rd2 = ImageDraw.Draw(rays); rr2 = random.Random(8)
for k in range(5):
    x0 = GX0 + (k + 0.5) * (GX1 - GX0) / 5
    q = [P((x0 - 1.6, GY, GZ * 0.85)), P((x0 + 1.6, GY, GZ * 0.85)), P((x0 * 0.6 + 2.5, CAM[1] + 4, 0)), P((x0 * 0.6 - 2.5, CAM[1] + 4, 0))]
    rd2.polygon(q, fill=(34, 12, 16))
rays = rays.filter(ImageFilter.GaussianBlur(16 * S)); v.art = ImageChops.add(v.art, rays); ad = ImageDraw.Draw(v.art)
for _ in range(260):
    p = (rr2.uniform(GX0, GX1), rr2.uniform(CAM[1] + 4, GY - 1), rr2.uniform(0, GZ * 0.8))
    if v.depth(p) < 2: continue
    q = P(p); ad.point(q, fill=dim((255, 200, 200), rr2.uniform(0.25, 0.7)))
# the figures' reflections, faint and soft in the glass's reflection on the floor
fr = Image.new('L', (WS, HS)); frd = ImageDraw.Draw(fr)
for fx_, fy_ in ((FX, FY), (F2X, F2Y)):
    frd.polygon([P((fx_ - 0.24, fy_, 0)), P((fx_ + 0.24, fy_, 0)), P((fx_ + 0.24, fy_, -1.6)), P((fx_ - 0.24, fy_, -1.6))], fill=110)
    hc = P((fx_, fy_, -1.82)); hr2 = v.px(0.17, (fx_, fy_, -1.82))
    frd.ellipse([hc[0] - hr2, hc[1] - hr2, hc[0] + hr2, hc[1] + hr2], fill=110)
fr = fr.filter(ImageFilter.GaussianBlur(2 * S))
v.art = Image.composite(Image.new('RGB', (WS, HS), (12, 3, 6)), v.art, fr)
out = v.render(halo=100)
scene = out.resize((v.W, v.H), Image.LANCZOS)

# ---- the title, as before ----
g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('UNSPOKEN', 'JosefinSans%5Bwght%5D.ttf', 120, 110, 'clean', spacing=40, variation=[200], shadeExtra=0.2)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_UN.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    w['finish'](np.asarray(scene, np.float32), (S_, A_, SH_ * 0), 'UN')   # no dark strip behind the title
