# PSI STORM's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (a city at night from the end of a highway, a psychic storm over it: a great orb of power,
# rings rippling from it, lightning forking down to the towers, a lone figure on the road with a hand raised to it),
# now built in depth (neon3d.py): the towers solid with lit windows, the road and grid running to them, the orb hung
# over the city, its rings rippling out flat over the rooftops, the storm's bands swirling round it, the bolts striking
# the tallest towers. Our own design: no film's city, characters or symbols.
#
#   python3 -I tools/expansion_art/psistorm3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, 0.0, 1.7), (0.0, 100.0, 1.7)          # a level camera: towers stay upright
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 560, 550, 790); XMAX = 70
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 340, 2150, 430, hue0=0.55); XMAX = 140
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
r = random.Random(71)
ORB = np.array((0.0, 120.0, 80.0)); ORBR = 12.0

# ---- the sky: a storm's glow low behind the city, the orb's light ----
for y in range(HS):
    if y / S < v.hz:
        t = max(0.0, min(1.0, (y / S - (v.hz - 700)) / 700)) ** 2
        ad.line([(0, y), (WS, y)], fill=mix((4, 0, 4), (70, 8, 32), t))
    else:
        t = min(1.0, (y / S - v.hz) / 120)
        ad.line([(0, y), (WS, y)], fill=mix((40, 5, 20), (7, 1, 5), t))
oc = P(ORB); orr = v.px(ORBR, ORB)
hd.ellipse([oc[0] - orr * 4, oc[1] - orr * 4, oc[0] + orr * 4, oc[1] + orr * 4], fill=(120, 26, 34))
rs = random.Random(5)
for _ in range(160 if MODE == 'tall' else 320):                     # a few stars between the storm's bands
    x, y = rs.uniform(0, WS), rs.uniform(0, (v.hz - 150) * S)
    ad.point((x, y), fill=dim(WHITE, rs.uniform(0.2, 0.6)))

# ---- the storm: bands of cloud swirling round the orb, in a tilted disc ----
def disc(rad, a, tilt=0.75, c=ORB):
    return c + np.array((rad * math.cos(a), rad * math.sin(a) * math.cos(tilt) * 0.6, rad * math.sin(a) * math.sin(tilt) * 0.8))
clouds = Image.new('RGB', (WS, HS)); cd = ImageDraw.Draw(clouds)
for k in range(11):
    rad = 24 + k * 7
    for a0, a1, col in ((0.3 + k * 0.25, 2.0 + k * 0.2, hue(k / 10)), (3.3 + k * 0.18, 5.4 - k * 0.05, hue(1 - k / 10))):
        pts = [P(disc(rad, a)) for a in np.linspace(a0, a1, 50)]
        cd.line(pts, fill=dim(col, 0.32), width=int(v.px(5, ORB))) ; cd.line(pts, fill=dim(col, 0.16), width=int(v.px(11, ORB)))
        gd.line(pts, fill=dim(col, 0.3 + 0.03 * k), width=3 * S)
        ad.line(pts, fill=dim(mix(col, WHITE, 0.2), 0.45 + 0.03 * k), width=max(1, S))
v.art = ImageChops.add(v.art, clouds.filter(ImageFilter.GaussianBlur(14 * S))); ad = ImageDraw.Draw(v.art)

# ---- the orb and its rings (standing round it, tilted towards us) ----
gd.ellipse([oc[0] - orr * 1.9, oc[1] - orr * 1.9, oc[0] + orr * 1.9, oc[1] + orr * 1.9], fill=(110, 20, 44))
gd.ellipse([oc[0] - orr * 1.2, oc[1] - orr * 1.2, oc[0] + orr * 1.2, oc[1] + orr * 1.2], fill=(170, 30, 60))
for k in range(24):                                          # the orb: hot at its heart, pink to its edge
    t = k / 23; rr = orr * (1 - 0.85 * t)
    ad.ellipse([oc[0] - rr, oc[1] - rr, oc[0] + rr, oc[1] + rr], fill=mix((235, 40, 80), (255, 180, 150), t ** 0.8))
for rad, col, tilt in ((32, ORANGE, 0.25), (25, RED, -0.35), (19, PINK, 0.55)):
    pts = []
    for a in np.linspace(0, 2 * math.pi, 120):
        p = ORB + np.array((rad * math.cos(a), rad * math.sin(a) * math.sin(tilt), rad * math.sin(a) * math.cos(tilt)))
        pts.append(P(p))
    v.tube(pts, dim(col, 0.9), 2.2, 10)

# ---- rings rippling out flat from under the orb over the rooftops ----
RIP_Z = 48.0
for k, rad in enumerate((30, 44, 60, 78, 98, 120)):
    pts = [P(ORB + np.array((rad * math.cos(a), rad * math.sin(a) * 0.55, RIP_Z - ORB[2]))) for a in np.linspace(0, 2 * math.pi, 160)]
    pts = [p for p in pts]
    col = hue(0.5 + 0.5 * math.sin(k * 1.3))
    v.tube(pts, dim(col, 0.5 - 0.06 * k), 1.0, 5, dimGlow=0.5)

# ---- the city: towers along the far end of the road ----
TOWERS = []
x = -XMAX
while x < XMAX:
    w = r.uniform(4, 9); d = r.uniform(4, 8)
    y0 = r.uniform(52, 70)
    if abs(x + w / 2) < 6: y0 = r.uniform(78, 90)          # behind the road's end, further back
    h = r.uniform(9, 17) * (1.2 if abs(x) < 35 else 1.0)
    if abs(x + w / 2) < 22 and r.random() < 0.5: h *= 1.3
    TOWERS.append((x, x + w, y0, y0 + d, h))
    v.box(3, x, x + w, y0, y0 + d, 0, h)
    if r.random() < 0.35:                                   # a setback crown
        v.box(3, x + w * 0.2, x + w * 0.8, y0 + d * 0.2, y0 + d * 0.8, h, h + r.uniform(2, 6))
    x += w + r.uniform(0.4, 2.5)
mask = v.render_faces(); ad, gd = v.ad, v.gd
# windows on the faces we see
rw = random.Random(17)
for (x0, x1, y0, y1, h) in TOWERS:
    sides = [('front', y0)]
    if x1 < 0: sides.append(('right', x1))
    if x0 > 0: sides.append(('left', x0))
    for side, at in sides:
        for zz in np.arange(1.5, h - 1.0, 1.6):
            span = (x0, x1) if side == 'front' else (y0, y1)
            for uu in np.arange(span[0] + 0.6, span[1] - 0.6, 1.2):
                if rw.random() > 0.22: continue
                if side == 'front': q = [P((uu, at - 0.02, zz)), P((uu + 0.5, at - 0.02, zz)), P((uu + 0.5, at - 0.02, zz + 0.7)), P((uu, at - 0.02, zz + 0.7))]
                else: q = [P((at, uu, zz)), P((at, uu + 0.5, zz)), P((at, uu + 0.5, zz + 0.7)), P((at, uu, zz + 0.7))]
                col = dim(v.neon(q[0][0]), rw.uniform(0.35, 0.7))
                ad.polygon(q, fill=col); gd.polygon(q, fill=dim(col, 0.4))

# ---- lightning from the orb down to the tallest towers ----
tops = sorted([t for t in TOWERS if abs(t[0] + t[1]) < 70], key=lambda t: -t[4] / (t[2] + 20))[:7]
rb = random.Random(31)
def bolt3(a, b, steps, jag):
    pts = [a]
    for i in range(1, steps):
        t = i / steps
        pts.append(a + (b - a) * t + np.array((rb.uniform(-jag, jag), rb.uniform(-jag, jag) * 0.5, rb.uniform(-jag, jag) * 0.4)))
    return pts + [b]
for (x0, x1, y0, y1, h) in tops:
    hit = np.array(((x0 + x1) / 2, (y0 + y1) / 2, h + 0.5))
    d = hit - ORB; start = ORB + d / np.linalg.norm(d) * ORBR * 1.05
    main = bolt3(start, hit, 12, 4.5)
    q = [P(p) for p in main]
    gd.line(q, fill=mix(PINK, RED, 0.5), width=7 * S); ad.line(q, fill=(255, 215, 200), width=2 * S)
    for k in (4, 7, 9):                                      # forks off the main stroke
        fk = bolt3(main[k], main[k] + np.array((rb.uniform(-12, 12), rb.uniform(-6, 6), -rb.uniform(5, 12))), 5, 2.5)
        q = [P(p) for p in fk]
        gd.line(q, fill=dim(mix(PINK, RED, 0.5), 0.6), width=4 * S); ad.line(q, fill=(255, 190, 180), width=max(1, S))
    hp = P(hit); hr = v.px(0.7, hit)
    gd.ellipse([hp[0] - hr * 2, hp[1] - hr, hp[0] + hr * 2, hp[1] + hr], fill=(255, 120, 130))
    ad.ellipse([hp[0] - hr * 0.8, hp[1] - hr * 0.4, hp[0] + hr * 0.8, hp[1] + hr * 0.4], fill=(255, 225, 225))
    hd.ellipse([hp[0] - hr * 8, hp[1] - hr * 5, hp[0] + hr * 8, hp[1] + hr * 5], fill=(90, 20, 34))

# ---- the floor: grid, the road, its dashes ----
for k in range(-60, 61):
    xx = k * 2.0
    v.line3d((xx, 1.2, 0), (xx, 52, 0), dim(GRIDC, 0.6), 0.8, 1.2, steps=8, dimGlow=0.12)
for yy in [1.2 * 1.12 ** i for i in range(40) if 1.2 * 1.12 ** i < 52]:
    v.line3d((-XMAX * 1.5, yy, 0), (XMAX * 1.5, yy, 0), dim(GRIDC, 0.6), 0.8, 1.2, steps=4, dimGlow=0.12)
for side in (-1, 1):
    v.line3d((side * 2.4, 1.0, 0), (side * 2.4, 52, 0), ORANGE, 1.8, 8, steps=40)
yy = 1.6
while yy < 50:
    L = 0.9 + yy * 0.02
    q = [P((-0.06, yy, 0)), P((0.06, yy, 0)), P((0.06, yy + L, 0)), P((-0.06, yy + L, 0))]
    ad.polygon(q, fill=dim(ORANGE, 0.85)); gd.polygon(q, fill=dim(ORANGE, 0.4))
    yy += L * 2.2
# the horizon's line under the city
v.line3d((-XMAX * 1.5, 52, 0), (XMAX * 1.5, 52, 0), dim(PINK, 0.7), 1.2, 6, steps=4)

# ---- the city in the wet road: its glow reflected ----
out = v.render(halo=90)

# ---- the figure on the road, a hand raised to the storm (drawn over the glow, dark) ----
FX, FY = 0.9, 4.6
k = v.px(1.0, (FX, FY, 0))
def Wp(dx, dz): return P((FX + dx, FY, dz))
od = ImageDraw.Draw(out)
body = [Wp(-0.13, 0), Wp(-0.17, 0.85), Wp(-0.13, 1.4), Wp(0.13, 1.4), Wp(0.17, 0.85), Wp(0.13, 0)]
head = Wp(0, 1.56); hr_ = v.px(0.11, (FX, FY, 1.55))
arm = [Wp(0.15, 1.32), Wp(0.42, 1.68), Wp(0.52, 2.05)]
sil = Image.new('L', (WS, HS)); sd = ImageDraw.Draw(sil)
sd.polygon(body, fill=255); sd.ellipse([head[0] - hr_, head[1] - hr_ * 1.1, head[0] + hr_, head[1] + hr_ * 1.1], fill=255)
sd.line(arm, fill=255, width=int(v.px(0.08, (FX, FY, 1)))); sd.line([Wp(0, 0.05), Wp(0, 0.9)], fill=0, width=max(1, int(v.px(0.03, (FX, FY, 0)))))
out = Image.composite(Image.new('RGB', (WS, HS), (3, 0, 2)), out, sil)
fl = Image.new('RGB', (WS, HS)); fd = ImageDraw.Draw(fl)
hand = Wp(0.52, 2.1); hrr = v.px(0.09, (FX, FY, 2))
fd.line([body[0], body[1], body[2]], fill=dim(PINK, 0.9), width=5 * S)
fd.line([body[5], body[4], body[3]] + arm, fill=dim(ORANGE, 0.9), width=5 * S)
fd.ellipse([hand[0] - hrr * 1.6, hand[1] - hrr * 1.6, hand[0] + hrr * 1.6, hand[1] + hrr * 1.6], fill=(255, 150, 140))
out = ImageChops.add(out, fl.filter(ImageFilter.GaussianBlur(5 * S))); od = ImageDraw.Draw(out)
od.line([body[0], body[1], body[2]], fill=mix(PINK, WHITE, 0.35), width=max(1, int(1.3 * S)))
od.line([body[5], body[4], body[3]] + arm, fill=mix(ORANGE, WHITE, 0.35), width=max(1, int(1.3 * S)))
od.ellipse([hand[0] - hrr, hand[1] - hrr, hand[0] + hrr, hand[1] + hrr], fill=(255, 235, 228))
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('PSI STORM', 'Audiowide-Regular.ttf', 132, 110, 'tube', spacing=10)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_PS.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.5 + 0.5 * np.clip((xs - 500) / 1000, 0, 1))
    w['finish'](sa, (S_, A_, SH_ * 0), 'PS')
