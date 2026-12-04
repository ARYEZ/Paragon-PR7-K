# MACHINE SUPREMACY's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and
# PLAYGROUND): the picture as approved (down a rain-soaked neon street at night, towers covered in signs, cables
# overhead, and at the street's end a colossal sentinel machine rising over the city, one red eye-slit, drones round
# its head, the wet street holding the reflection), now built in depth (neon3d.py): towers either side as solid
# blocks with lit windows and vertical signs hung off them, the far blocks hiding the machine below its chest, the
# machine itself built from plates (head, visor, shoulders, chest, its core). Our own machine and city: no game's
# city, mech, logo or shot copied.
#
#   python3 -I tools/expansion_art/machinesupremacy3d.py <fonts folder> <out folder> [tall|wide]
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
PINK, RED, ORANGE = g['PINK'], g['RED'], g['ORANGE']

CAM, TARGET = (0.0, -10.0, 1.8), (0.0, 100.0, 1.8)          # a level camera: verticals stay upright
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 720, 550, 960)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 430, 2130, 470, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
HZ = P((0, 5000, 0))[1]
for y in range(HS): ad.line([(0, y), (WS, y)], fill=mix((4, 0, 4), (60, 10, 30), min(1, max(0, y / HZ)) ** 1.6) if y < HZ else (6, 1, 4))

# ---- the machine, rising behind the city at the street's end ----
MY = 170.0                                                  # how far down the street it stands
MZ = 90.0 if MODE == 'tall' else 85.0                     # the height of its chin
mq = P((0, MY, MZ + 30)); hd.ellipse([mq[0] - 320 * S, mq[1] - 260 * S, mq[0] + 320 * S, mq[1] + 300 * S], fill=(50, 8, 20))
PL = (12, 2, 8)
def prism(outline, y0, y1, group=1):                          # an outline in x, z pushed back from y0 to y1
    cx = np.mean([p[0] for p in outline]); cz = np.mean([p[1] for p in outline])
    v.face(group, [(x, MY + y0, z) for x, z in outline], (0, -1, 0), fill=PL)
    v.face(group, [(x, MY + y1, z) for x, z in outline[::-1]], (0, 1, 0), fill=PL)
    for k in range(len(outline)):
        (xa, za), (xb, zb) = outline[k], outline[(k + 1) % len(outline)]
        n = np.array((zb - za, 0, -(xb - xa)), float)
        if n @ np.array(((xa + xb) / 2 - cx, 0, (za + zb) / 2 - cz)) < 0: n = -n
        v.face(group, [(xa, MY + y0, za), (xb, MY + y0, zb), (xb, MY + y1, zb), (xa, MY + y1, za)], n, fill=PL)
Z = MZ
prism([(-130, Z - 90), (-130, Z - 60), (-90, Z - 30), (-34, Z - 22), (34, Z - 22), (90, Z - 30), (130, Z - 60), (130, Z - 90)], -10, 40)   # shoulders and chest
prism([(-60, Z - 90), (-60, Z - 70), (-25, Z - 40), (25, Z - 40), (60, Z - 70), (60, Z - 90)], -14, 30)                                     # the chest plate
prism([(-18, Z - 30), (18, Z - 30), (14, Z + 4), (-14, Z + 4)], 0, 24)                                                                          # the neck
prism([(-26, Z - 4), (-34, Z + 40), (-24, Z + 78), (24, Z + 78), (34, Z + 40), (26, Z - 4), (14, Z - 14), (-14, Z - 14)], -16, 30)            # the head
v.render_faces(); ad, gd = v.ad, v.gd
fy = MY - 16.2
for sd in (-1, 1):                                           # plates, vents and cables, lit
    v.line3d((sd * 60, MY - 14.2, Z - 70), (sd * 40, MY - 14.2, Z - 160), dim(PINK, 0.5), 1.2, 4)
    v.line3d((sd * 130, MY - 10.2, Z - 60), (sd * 75, MY - 10.2, Z - 90), dim(PINK, 0.45), 1.2, 4)
    for k in range(5): z = Z - 95 - k * 12; v.line3d((sd * 80, MY - 10.2, z), (sd * 118, MY - 10.2, z - 2), dim(ORANGE, 0.55), 1.0, 3)
    for k in range(3): v.line3d((sd * (6 + 4 * k), MY - 0.2, Z - 4), (sd * (20 + 9 * k), MY - 10.2, Z - 28), dim(RED, 0.6), 1.0, 3)
    v.line3d((sd * 24, fy, Z + 78), (0, fy, Z + 66), dim(PINK, 0.5), 1.0, 4)
for k in range(4): v.line3d((-34 + 3 * k, MY - 14.2, Z - 90 - 25 * k), (34 - 3 * k, MY - 14.2, Z - 90 - 25 * k), dim(RED, 0.5), 1.0, 3)
e = [P((-28, fy, MZ + 44)), P((28, fy, MZ + 44)), P((28, fy, MZ + 36)), P((-28, fy, MZ + 36))]   # the eye-slit
gd.polygon(e, fill=(255, 30, 40)); ad.polygon(e, fill=(255, 60, 60))
ei = [P((-22, fy, MZ + 42)), P((22, fy, MZ + 42)), P((22, fy, MZ + 38)), P((-22, fy, MZ + 38))]; ad.polygon(ei, fill=(255, 140, 120))
eq = P((0, fy, MZ + 40)); hd.ellipse([eq[0] - 110 * S, eq[1] - 40 * S, eq[0] + 110 * S, eq[1] + 40 * S], fill=(170, 22, 30))
cq = P((0, MY - 14.2, MZ - 52)); cr = v.px(11, (0, MY, MZ - 52))     # its core, burning
gd.ellipse([cq[0] - cr * 1.6, cq[1] - cr * 1.6, cq[0] + cr * 1.6, cq[1] + cr * 1.6], fill=(255, 40, 40))
ad.ellipse([cq[0] - cr, cq[1] - cr, cq[0] + cr, cq[1] + cr], fill=(255, 70, 50)); ad.ellipse([cq[0] - cr * 0.45, cq[1] - cr * 0.45, cq[0] + cr * 0.45, cq[1] + cr * 0.45], fill=(255, 210, 190))
hd.ellipse([cq[0] - cr * 4, cq[1] - cr * 4, cq[0] + cr * 4, cq[1] + cr * 4], fill=(110, 16, 22))
rdn = random.Random(7)
for _ in range(10):                                           # drones circling its head
    a = rdn.uniform(0, 2 * math.pi); rr = rdn.uniform(90, 150)
    c3 = (rr * math.cos(a), MY - 40 + 40 * math.sin(a), MZ + 40 + rdn.uniform(-30, 40)); q = P(c3); L = v.px(5, c3)
    v.tube([(q[0] - L, q[1]), (q[0] + L, q[1])], dim(ORANGE, 0.85), 1.4, 4); gd.ellipse([q[0] - 3 * S, q[1] - 3 * S, q[0] + 3 * S, q[1] + 3 * S], fill=(255, 80, 70))

# ---- the city: blocks at the street's end, towers lining it ----
rc = random.Random(31)
x = -60.0
while x < 60:                                                  # the far blocks hide the machine below its chest
    w = rc.uniform(8, 16); h = rc.uniform(10, 20)
    yb = rc.uniform(118, 132); v.box(2, x, x + w, yb, yb + 12, 0, h); x += w + rc.uniform(0.5, 2)
TOW = []
for sd in (-1, 1):
    y = 0.0
    while y < 70:                                           # tall near, lower down the street: their tops fall towards the machine
        d = rc.uniform(7, 12); h = max(14, 52 - 0.5 * y + rc.uniform(-6, 6)); x0 = sd * (11.0 + rc.uniform(0, 1.0))
        TOW.append((sd, x0, y, d, h)); v.box(3, min(x0, x0 + sd * 14), max(x0, x0 + sd * 14), y, y + d, 0, h); y += d + rc.uniform(0.6, 2.5)
TRY, TRZ = 52.0, 19.0                                           # a raised train line crossing between the towers
v.box(3, -26, 26, TRY, TRY + 2.2, TRZ - 1.4, TRZ, fill=(12, 2, 8))
CARS = [(-9.5 + 6.6 * k, -9.5 + 6.6 * k + 6.2) for k in range(3)]
for xa, xb in CARS: v.box(3, xa, xb, TRY + 0.2, TRY + 2.0, TRZ, TRZ + 2.6, fill=(14, 3, 9))
v.render_faces(); ad, gd = v.ad, v.gd
for xa, xb in CARS:                                             # its lit windows
    for xx in np.arange(xa + 0.5, xb - 0.6, 0.9):
        q = [P((xx, TRY + 0.19, TRZ + 1.2)), P((xx + 0.6, TRY + 0.19, TRZ + 1.2)), P((xx + 0.6, TRY + 0.19, TRZ + 2.1)), P((xx, TRY + 0.19, TRZ + 2.1))]
        ad.polygon(q, fill=(255, 150, 110)); gd.polygon(q, fill=(200, 60, 40))
v.line3d((-26, TRY - 0.01, TRZ - 0.7), (26, TRY - 0.01, TRZ - 0.7), dim(ORANGE, 0.6), 1.2, 4, steps=40)
rw = random.Random(4)
for sd, x0, y0, d, h in TOW:                                    # lit windows on the faces to the street
    for zz in np.arange(2.5, h - 1.5, 2.2):
        for yy in np.arange(y0 + 0.8, y0 + d - 0.8, 1.4):
            if rw.random() < 0.22:
                q = [P((x0, yy, zz)), P((x0, yy + 0.7, zz)), P((x0, yy + 0.7, zz + 1.0)), P((x0, yy, zz + 1.0))]
                ad.polygon(q, fill=dim(ORANGE, rw.uniform(0.35, 0.6)))
SIG = []
for sd, x0, y0, d, h in TOW:                                    # vertical signs hung off the towers
    if rw.random() < 0.85:
        zs = rw.uniform(5, max(6, min(24, h - 14))); hh = rw.uniform(7, 13); out = rw.uniform(1.2, 2.4); ys = y0 + rw.uniform(1, d - 1)
        SIG.append((sd, x0, ys, zs, hh, out, hue(rw.random())))
        v.box(4, min(x0, x0 - sd * out), max(x0, x0 - sd * out), ys, ys + 0.35, zs, zs + hh, fill=(14, 2, 8))
v.render_faces(); ad, gd = v.ad, v.gd
for sd, x0, ys, zs, hh, out, c in SIG:
    xi = x0 - sd * out
    rim = [P((x0, ys, zs)), P((xi, ys, zs)), P((xi, ys, zs + hh)), P((x0, ys, zs + hh))]
    ad.polygon(rim, fill=dim(c, 0.22)); v.tube(rim + [rim[0]], c, 1.6, 6)
    n = int(3 + hh / 2.5)
    for k in range(n):
        z = zs + 1.0 + k * (hh - 2) / n
        a, b = P((x0 - sd * out * 0.2, ys, z)), P((x0 - sd * out * 0.8, ys, z)); ad.line([a, b], fill=mix(c, WHITE, 0.35), width=max(1, int(1.6 * S)))
for k in range(5):                                             # cables strung across the street, sagging
    y = 6 + k * 12; z0 = 16 + 2 * k
    v.tube([P((-11 + 22 * t, y + 2 * t, z0 - 4 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 30)], dim(RED, 0.35), 1.0, 3)
rt = random.Random(23)
for lx, lz, col in ((-7.5, 24.0, (255, 70, 50)), (7.5, 26.0, (255, 140, 80)), (-5.5, 30.0, (255, 90, 70)), (5.5, 32.0, (255, 60, 90))):
    for _ in range(22):                                        # flying traffic in lanes over the street, streaming to the machine
        y = rt.uniform(48, 115); c3 = (lx + rt.uniform(-0.6, 0.6), y, lz + rt.uniform(-0.6, 0.6))
        q = P(c3); r_ = max(1.2 * S, v.px(0.25, c3))
        gd.ellipse([q[0] - 3 * r_, q[1] - 2 * r_, q[0] + 3 * r_, q[1] + 2 * r_], fill=dim(col, 0.7)); ad.ellipse([q[0] - r_, q[1] - r_ * 0.6, q[0] + r_, q[1] + r_ * 0.6], fill=mix(col, WHITE, 0.3))
for sd in (-1, 1):                                             # the lane lines running to the machine
    v.line3d((sd * 3.0, -4, 0.01), (sd * 3.0, 150, 0.01), dim(ORANGE, 0.45), 1.2, 4, steps=60)
for yy in np.arange(-2, 150, 6): v.line3d((0, yy, 0.01), (0, yy + 2.5, 0.01), dim(ORANGE, 0.35), 1.0, 3, steps=4)

out = v.render()
# the wet street: the city reflected below the horizon
hz = int(HZ); top = out.crop((0, max(0, 2 * hz - HS), WS, hz)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur((2 * S, 9 * S)))
refl = ImageChops.multiply(top, Image.new('RGB', top.size, (80, 80, 80)))
out.paste(ImageChops.add(out.crop((0, hz, WS, hz + refl.size[1])), refl), (0, hz))
def addLight(mask, rgb, blur):
    global out
    m = mask.filter(ImageFilter.GaussianBlur(blur))
    out = ImageChops.add(out, Image.merge('RGB', [m.point(lambda c, k=k: int(c * k / 255)) for k in rgb]))
beams = Image.new('L', (WS, HS)); bd = ImageDraw.Draw(beams); rb = random.Random(3)
for k in range(3):                                              # searchlights from the drones sweeping the street
    a = rb.uniform(0, 2 * math.pi); c3 = (110 * math.cos(a) * (0.6 if k else -0.7), MY - 40, MZ + 20 + 15 * k); q = P(c3)
    gx, gy = rb.uniform(-6, 6), rb.uniform(8, 40)
    l, r = P((gx - 3.5, gy, 0)), P((gx + 3.5, gy, 0))
    bd.polygon([q, l, r], fill=80); bd.ellipse([l[0], l[1] - 8 * S, r[0], r[1] + 8 * S], fill=130)
addLight(beams, (255, 120, 120), 6 * S)
spill = Image.new('L', (WS, HS)); sd_ = ImageDraw.Draw(spill)          # the eye's red light, picked up by the wet road
ex = P((0, MY - 16.2, MZ + 40))[0]
sd_.polygon([(ex - 30 * S, hz), (ex + 30 * S, hz), (ex + 170 * S, HS), (ex - 170 * S, HS)], fill=55)
addLight(spill, (255, 30, 40), 18 * S)
steam = Image.new('L', (WS, HS)); st = ImageDraw.Draw(steam); rs = random.Random(8)
for gx, gy in ((-1.8, 6.0), (2.4, 14.0), (-2.6, 26.0), (1.2, 40.0)):      # steam rising from the grates
    for k in range(14):
        z = k * 0.7; c3 = (gx + 0.4 * math.sin(k * 0.9 + gx), gy, z); q = P(c3); r_ = v.px(0.5 + 0.18 * k, c3)
        st.ellipse([q[0] - r_, q[1] - r_ * 0.7, q[0] + r_, q[1] + r_ * 0.7], fill=int(120 * (1 - k / 14)))
    g0 = P((gx, gy, 0)); gw = v.px(0.8, (gx, gy, 0)); ImageDraw.Draw(out).line([(g0[0] - gw, g0[1]), (g0[0] + gw, g0[1])], fill=(200, 70, 50), width=max(1, S))
addLight(steam, (230, 110, 140), 5 * S)
rd = ImageDraw.Draw(out); rr_ = random.Random(19)                   # rain
for _ in range(900 if MODE == 'tall' else 1100):
    x, y, L, b = rr_.uniform(-50, WS), rr_.uniform(-60, HS), rr_.uniform(18, 60) * S, rr_.random()
    c = dim(v.neon(x), 0.12 + 0.45 * b * b); rd.line([(x, y), (x + L * 0.2, y + L)], fill=c, width=1 if b < 0.85 else 2)
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('MACHINE SUPREMACY', 'Bungee-Regular.ttf', 78, 100, 'tube', spacing=4)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_MS.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('title', ('MACHINE SUPREMACY', 'Bungee-Regular.ttf', 78, 100, 'tube'), {'spacing': 4}), lines=['MACHINE', 'SUPREMACY'])
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.15 + 0.85 * np.clip((xs_ - 1150) / 500, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'MS')
