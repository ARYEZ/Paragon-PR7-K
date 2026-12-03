# STOWAWAY's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (a ship's dark corridor of ribs running away from us, steam, a motion scanner's sweep with
# something on it, getting closer), now built in depth (neon3d.py): the ribs as solid frames, pipes along the walls,
# a grated floor, lamps, steam, a bulkhead door at the far end half open on red light with something half seen in the
# steam behind it, and the scanner in the foreground, its blip near the top. Our own design: no film's ship or creature.
#
#   python3 -I tools/expansion_art/stowaway3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, 0.0, 1.7), (0.0, 40.0, 2.3)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 560, 550, 720)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 300, 2150, 300, hue0=0.55)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
r = random.Random(55)
DOOR = 31.0

for y in range(HS): ad.line([(0, y), (WS, y)], fill=(4, 0, 2))
# ---- beyond the door: red light, steam, and something in it ----
glowc = P((0, DOOR + 6, 2.6))
hd.ellipse([glowc[0] - v.px(9, (0, DOOR, 2)), glowc[1] - v.px(6, (0, DOOR, 2)), glowc[0] + v.px(9, (0, DOOR, 2)), glowc[1] + v.px(6, (0, DOOR, 2))], fill=(90, 18, 18))
back = Image.new('RGB', (WS, HS)); bd = ImageDraw.Draw(back)
dq = [P((-1.6, DOOR, 0)), P((1.6, DOOR, 0)), P((1.6, DOOR, 4.6)), P((-1.6, DOOR, 4.6))]
bd.polygon(dq, fill=(150, 34, 36))
for _ in range(40):
    p = (r.uniform(-2, 2), DOOR + 2, r.uniform(0, 4.5)); q = P(p); rr = v.px(r.uniform(0.4, 1.2), p)
    bd.ellipse([q[0] - rr, q[1] - rr * 0.6, q[0] + rr, q[1] + rr * 0.6], fill=mix((160, 40, 40), (255, 150, 130), r.random()))
back = back.filter(ImageFilter.GaussianBlur(4 * S))
shape = Image.new('L', (WS, HS)); sd = ImageDraw.Draw(shape)                 # a presence, tall, leaning: no limbs
c0 = P((0.35, DOOR + 3, 2.4)); rx, ry = v.px(0.85, (0, DOOR + 3, 2)), v.px(2.2, (0, DOOR + 3, 2))
sd.ellipse([c0[0] - rx, c0[1] - ry, c0[0] + rx, c0[1] + ry], fill=235)
c1 = P((0.55, DOOR + 3, 4.1)); r1 = v.px(0.75, (0, DOOR + 3, 4))
sd.ellipse([c1[0] - r1 * 1.4, c1[1] - r1 * 0.7, c1[0] + r1 * 0.6, c1[1] + r1 * 0.7], fill=235)
shape = shape.filter(ImageFilter.GaussianBlur(3 * S))
back = Image.composite(Image.new('RGB', (WS, HS), (6, 1, 2)), back, shape)
dm = Image.new('L', (WS, HS)); ImageDraw.Draw(dm).polygon(dq, fill=255)
v.art.paste(back, (0, 0), dm); ad = ImageDraw.Draw(v.art)

# ---- the floor's grating ----
for k in range(-6, 7):
    x = k * 0.6; ad.line([P((x, 1.2, 0)), P((x, DOOR, 0))], fill=dim(GRIDC, 0.32), width=max(1, S))
for yy in np.arange(1.2, DOOR, 0.6):
    ad.line([P((-3.6, yy, 0)), P((3.6, yy, 0))], fill=dim(GRIDC, 0.22), width=max(1, S))

# ---- the corridor: ribs, pipes, lamps, the door's frame ----
prof = [(-4.0, 0), (-4.6, 2.0), (-4.2, 4.6), (-2.4, 6.2), (2.4, 6.2), (4.2, 4.6), (4.6, 2.0), (4.0, 0)]
lamps = []
for k, yy in enumerate(np.arange(4.5, DOOR, 3.0)):
    for (x0, z0), (x1, z1) in zip(prof, prof[1:]):
        v.boxAlong(2, (x0, yy, z0), (x1, yy, z1), 0.45, 0.6, up=(0, 1, 0))
    v.box(2, -4.0, -3.4, yy - 0.3, yy + 0.3, 0, 0.4); v.box(2, 3.4, 4.0, yy - 0.3, yy + 0.3, 0, 0.4)   # feet
    if k % 2 == 0: lamps.append(yy + 1.5)
PIPES = []
for (x, z, rad) in ((-3.9, 1.0, 0.18), (-4.05, 1.5, 0.12), (-3.8, 3.8, 0.22), (3.9, 1.2, 0.2), (3.95, 3.6, 0.14), (3.75, 4.2, 0.1)):
    PIPES.append((x, z, rad))
v.box(2, -2.4, -1.6, DOOR - 0.6, DOOR, 0, 5.4); v.box(2, 1.6, 2.4, DOOR - 0.6, DOOR, 0, 5.4)   # the bulkhead's frame
v.box(2, -2.4, 2.4, DOOR - 0.6, DOOR, 4.6, 5.4)
v.box(2, -1.6, -0.5, DOOR - 0.2, DOOR, 0, 4.6)                                             # the door, half open
v.box(2, -4.6, -2.4, DOOR - 0.2, DOOR, 0, 6.2); v.box(2, 2.4, 4.6, DOOR - 0.2, DOOR, 0, 6.2)
mask = v.render_faces()
ad, gd = v.ad, v.gd

for (x, z, rad) in PIPES:                                                  # pipes along the walls, between the ribs
    v.line3d((x * 0.98, 4.5, z), (x * 0.98, DOOR - 0.6, z), dim(mix(RED, ORANGE, 0.5 + 0.5 * math.copysign(1, x) * 0.4), 0.55), 1.2, 4, steps=60, dimGlow=0.5)
WET = []
# lamps along the ceiling, some dead; a warning light by the door
for i, yy in enumerate(lamps):
    if i in (2, 5): continue
    a, b = P((-1.0, yy, 6.1)), P((1.0, yy, 6.1))
    if i == 3:                                                             # flickering: half lit, broken, ghosted
        for (u0, u1, d) in ((-1.0, -0.35, 1.0), (-0.2, 0.1, 0.45), (0.3, 0.55, 0.25)):
            a2, b2 = P((u0, yy, 6.1)), P((u1, yy, 6.1))
            gd.line([a2, b2], fill=dim((255, 140, 120), d), width=max(2, int(v.px(0.18, (0, yy, 6)))))
            ad.line([a2, b2], fill=dim((255, 230, 220), d), width=max(1, int(v.px(0.06, (0, yy, 6)))))
            ad.line([(a2[0] + 6 * S, a2[1] + 3 * S), (b2[0] + 6 * S, b2[1] + 3 * S)], fill=dim((255, 120, 140), d * 0.4), width=max(1, S))
        continue
    gd.line([a, b], fill=(255, 140, 120), width=max(2, int(v.px(0.18, (0, yy, 6)))))
    ad.line([a, b], fill=(255, 230, 220), width=max(1, int(v.px(0.06, (0, yy, 6)))))
    c = P((0, yy, 0)); rr = v.px(1.6, (0, yy, 0))
    hd.ellipse([c[0] - rr * 1.6, c[1] - rr * 0.4, c[0] + rr * 1.6, c[1] + rr * 0.4], fill=(70, 20, 24))
    WET.append((yy, (255, 200, 190)))
wl = P((2.0, DOOR - 0.7, 5.0)); wr = v.px(0.25, (2, DOOR, 5))
gd.ellipse([wl[0] - wr * 2, wl[1] - wr * 2, wl[0] + wr * 2, wl[1] + wr * 2], fill=(255, 60, 50)); ad.ellipse([wl[0] - wr, wl[1] - wr, wl[0] + wr, wl[1] + wr], fill=(255, 200, 190))
hd.polygon([wl, P((-4, DOOR - 8, 6)), P((-4, DOOR - 14, 3))], fill=(160, 24, 26))          # its beam across the corridor

# hazard stripes on the bulkhead's posts and the ribs' feet (their faces towards us)
def stripes(x0, x1, y, z0, z1, n):
    for k in range(n):
        u0 = x0 + (x1 - x0) * k / n; u1 = x0 + (x1 - x0) * (k + 0.5) / n; h = (z1 - z0)
        q = [P((u0, y, z0)), P((u1, y, z0)), P((u1 - (x1 - x0) * 0.25, y, z1)), P((u0 - (x1 - x0) * 0.25, y, z1))]
        ad.polygon(q, fill=dim(ORANGE, 0.55)); gd.polygon(q, fill=dim(ORANGE, 0.25))
for yy in np.arange(4.5, DOOR, 3.0):
    if v.depth((0, yy - 0.3, 0)) > 3:
        stripes(-4.0, -3.4, yy - 0.31, 0.02, 0.38, 3); stripes(3.4, 4.0, yy - 0.31, 0.02, 0.38, 3)
stripes(-2.4, -1.6, DOOR - 0.61, 0.0, 1.4, 3); stripes(1.6, 2.4, DOOR - 0.61, 0.0, 1.4, 3)
# the wet floor: the lamps and the door's red light shine in it
wet = Image.new('RGB', (WS, HS)); wd = ImageDraw.Draw(wet)
for yy, col in WET + [(DOOR - 1.0, (255, 70, 60))]:
    for k in range(10):
        t = k / 9; y2 = yy - 0.6 - t * (3.5 if col[1] > 100 else 9)
        if v.depth((0, y2, 0)) < 7: continue
        q = P((0, y2, 0)); hw = v.px(0.22 * (1 - 0.5 * t), (0, y2, 0)); hh = v.px(0.5, (0, y2, 0)) * 0.35
        wd.ellipse([q[0] - hw, q[1] - hh, q[0] + hw, q[1] + hh], fill=dim(col, 0.35 * (1 - t) ** 1.2))
v.art = ImageChops.add(v.art, wet.filter(ImageFilter.GaussianBlur(3 * S))); ad = ImageDraw.Draw(v.art)
# a flashlight from where we stand, down the corridor
beam = Image.new('RGB', (WS, HS)); bd2 = ImageDraw.Draw(beam)
src_ = P((0.9, 1.2, 1.1)); tip = [P((-2.6, DOOR - 12, 3.2)), P((0.6, DOOR - 12, 3.2)), P((0.8, DOOR - 12, 0.0)), P((-2.4, DOOR - 12, 0.0))]
for k in range(6):
    sh_ = 1 - k * 0.15; cen = np.mean(tip, axis=0)
    q = [src_] + [(cen[0] + (p_[0] - cen[0]) * sh_, cen[1] + (p_[1] - cen[1]) * sh_) for p_ in tip]
    bd2.polygon([src_, q[1], q[2], q[3], q[4]], fill=(48, 34, 32))
spot = P((-0.9, DOOR - 12, 0.4)); sr = v.px(1.8, (0, DOOR - 12, 0.4))
bd2.ellipse([spot[0] - sr, spot[1] - sr * 0.8, spot[0] + sr, spot[1] + sr * 0.8], fill=(60, 44, 42))
beam = beam.filter(ImageFilter.GaussianBlur(7 * S)); v.art = ImageChops.add(v.art, beam); ad = ImageDraw.Draw(v.art)
# ---- steam: from vents in the floor and the walls, drifting ----
steam = Image.new('RGB', (WS, HS)); stm = ImageDraw.Draw(steam); rs = random.Random(9)
for vy in (8.5, 14.0, 20.0, 25.0):
    for _ in range(40):
        p = (rs.uniform(-3.5, 3.5), vy + rs.uniform(-1.5, 1.5), rs.uniform(0, 2.2) ** 1.4)
        if v.depth(p) < 2: continue
        q = P(p); rr = v.px(rs.uniform(0.5, 1.4), p)
        stm.ellipse([q[0] - rr * 1.4, q[1] - rr * 0.6, q[0] + rr * 1.4, q[1] + rr * 0.6], fill=mix((80, 26, 32), (170, 90, 90), rs.random()))
for _ in range(18):
    p = (rs.choice((-3.8, 3.8)), rs.uniform(6, 38), rs.uniform(3, 5.5)); q = P(p); rr = v.px(rs.uniform(0.4, 1), p)
    stm.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=(70, 30, 34))
steam = ImageChops.add(steam, ImageChops.multiply(steam, beam.point(lambda q: min(255, q * 3)))).filter(ImageFilter.GaussianBlur(10 * S)); v.art = ImageChops.add(v.art, steam); ad = ImageDraw.Draw(v.art)
for _ in range(220):                                                                     # drips catching the light
    p = (rs.uniform(-4, 4), rs.uniform(4, DOOR - 2), rs.uniform(0.3, 6)); q = P(p); L = v.px(0.12, p)
    ad.line([q, (q[0], q[1] + L)], fill=dim((255, 180, 170), rs.uniform(0.2, 0.6)), width=max(1, S // 2))

# ---- the scanner in the foreground ----
if MODE == 'tall': cx, cy, R = 550 * S, 1150 * S, 210 * S
else: cx, cy, R = 2620 * S, 545 * S, 120 * S
body = [(cx - R * 1.25, cy + R * 0.3), (cx - R * 1.15, cy - R * 1.12), (cx + R * 1.15, cy - R * 1.12), (cx + R * 1.25, cy + R * 0.3)]
ad.polygon(body, fill=(14, 3, 6)); ad.line(body, fill=dim(mix(RED, ORANGE, 0.5), 0.7), width=2 * S)
gd.line(body, fill=dim(RED, 0.4), width=6 * S)
ad.pieslice([cx - R, cy - R, cx + R, cy + R], 180, 360, fill=(22, 4, 8))
for rr in (0.33, 0.66, 1.0):
    ad.arc([cx - R * rr, cy - R * rr, cx + R * rr, cy + R * rr], 180, 360, fill=dim(RED, 0.8), width=max(1, S))
    gd.arc([cx - R * rr, cy - R * rr, cx + R * rr, cy + R * rr], 180, 360, fill=dim(RED, 0.5), width=4 * S)
for a in range(185, 360, 15):
    x, y = cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))
    ad.line([(cx, cy), (x, y)], fill=dim(RED, 0.18), width=max(1, S // 2))
for k in range(36):                                                                        # the sweep, fading behind
    a = math.radians(-58 - k * 1.4)
    gd.line([(cx, cy), (cx + R * math.cos(a), cy + R * math.sin(a))], fill=dim(PINK, 0.55 * (1 - k / 36) ** 1.5), width=3 * S)
bx, by = cx + R * 0.24, cy - R * 0.8                                                       # the blip, close and closing
gd.ellipse([bx - 14 * S, by - 14 * S, bx + 14 * S, by + 14 * S], fill=WHITE); ad.ellipse([bx - 5 * S, by - 5 * S, bx + 5 * S, by + 5 * S], fill=WHITE)
for k in range(1, 4):
    rr = 10 * S + k * 9 * S; ad.ellipse([bx - rr, by - rr, bx + rr, by + rr], outline=dim(WHITE, 0.5 - 0.13 * k), width=max(1, S))
for i, (bx2, by2) in enumerate(((cx - R * 0.35, cy - R * 0.55), (cx + R * 0.5, cy - R * 0.4))):
    ad.ellipse([bx2 - 4 * S, by2 - 4 * S, bx2 + 4 * S, by2 + 4 * S], fill=dim(WHITE, 0.4))  # older traces, fainter
for i in range(5):                                                                         # its range ticks
    x = cx - R * 0.9 + i * R * 0.45; ad.rectangle([x - 2 * S, cy + R * 0.12, x + 2 * S, cy + R * 0.2], fill=dim(ORANGE, 0.8))

from PIL import ImageFont
fnt = ImageFont.truetype(os.path.join(FONTS, 'Michroma-Regular.ttf'), int(R * 0.16))
ad.text((cx + R * 0.62, cy - R * 0.02), '04 M', font=fnt, fill=(255, 210, 200), anchor='mb')
gd.text((cx + R * 0.62, cy - R * 0.02), '04 M', font=fnt, fill=dim(RED, 0.8), anchor='mb')
ad.text((cx - R * 0.62, cy - R * 0.02), 'CLOSING', font=ImageFont.truetype(os.path.join(FONTS, 'Michroma-Regular.ttf'), int(R * 0.09)), fill=dim(ORANGE, 0.85), anchor='mb')
out = v.render(halo=90)
# the presence stays dark against the glow, its two points of light on top
sm = ImageChops.multiply(shape, dm).filter(ImageFilter.GaussianBlur(2 * S)).point(lambda q: int(q * 0.72))
out = Image.composite(Image.new('RGB', (WS, HS), (8, 1, 3)), out, sm)
gl2 = Image.new('RGB', (WS, HS)); g2d = ImageDraw.Draw(gl2)
for dx in (-0.12, 0.12):
    e = P((0.62 + dx, DOOR + 3, 4.15)); er = max(2, v.px(0.1, (0, DOOR + 3, 4)))
    g2d.ellipse([e[0] - er * 4, e[1] - er * 3, e[0] + er * 4, e[1] + er * 3], fill=(200, 40, 34))
out = ImageChops.add(out, gl2.filter(ImageFilter.GaussianBlur(3 * S))); od = ImageDraw.Draw(out)
for dx in (-0.12, 0.12):
    e = P((0.62 + dx, DOOR + 3, 4.15)); er = max(2, v.px(0.1, (0, DOOR + 3, 4)))
    od.ellipse([e[0] - er, e[1] - er * 0.55, e[0] + er, e[1] + er * 0.55], fill=(255, 225, 215))
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('S T O W A W A Y', 'Michroma-Regular.ttf', 74, 150, 'clean', spacing=10)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_SW.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    w['finish'](np.asarray(scene, np.float32), (S_, A_, SH_ * 0), 'SW')
