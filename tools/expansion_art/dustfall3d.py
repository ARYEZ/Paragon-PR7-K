# DUSTFALL's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (a giant hologram of a woman leaning over the city in the haze, her hand reaching down to a
# lone figure in a long coat on a walkway, her light flickering in bands), now built in depth (neon3d.py): the dead
# city's towers solid, far ones sinking into the orange dust, the walkway a real deck with its railing running away
# from us, the figure on it, ash and grey snow falling through it all. The woman is still the traced photo (Pexels
# 6389408, hologram_6389408.png, made by trace.py): our own woman, not the film's character.
#
#   python3 -I tools/expansion_art/dustfall3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, 0.0, 1.7), (0.0, 100.0, 1.7)          # a level camera on the walkway: towers stay upright
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 560, 550, 800); XMAX = 1.0
    HOLO = dict(x0=10, y0=250, th=1000)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 330, 2150, 360, hue0=0.55); XMAX = 2.0
    HOLO = dict(x0=1560, y0=10, th=660)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
GROUND = -60.0                                             # the city's streets, far below the walkway
HAZE = np.array((112, 40, 26), np.float32)                 # the orange dust

# ---- the sky: dark above, the dust glowing orange towards the horizon; below it the haze over the streets ----
hzp = v.hz * S
for y in range(HS):
    if y < hzp:
        t = max(0.0, min(1.0, (y - (hzp - 900 * S)) / (900 * S))) ** 1.7
        ad.line([(0, y), (WS, y)], fill=mix((8, 2, 5), tuple(int(c) for c in HAZE), t))
    else:
        t = min(1.0, (y - hzp) / (500 * S))
        ad.line([(0, y), (WS, y)], fill=mix(tuple(int(c) for c in HAZE), (16, 4, 6), t ** 0.8))
hd.ellipse([WS * 0.1, hzp - 220 * S, WS * 0.9, hzp + 120 * S], fill=(70, 22, 14))      # the dust lit from within

# ---- the streets far below: THE GRID's floor, sunk in the dust ----
for k in range(-60, 61, 6):
    pts = [P((k * 6.0 * XMAX, y, GROUND)) for y in np.linspace(40, 900, 60)]
    gd.line(pts, fill=dim(GRIDC, 0.22), width=S); ad.line(pts, fill=dim(GRIDC, 0.35), width=1)
for y in np.geomspace(40, 900, 26):
    a, b = P((-400 * XMAX, y, GROUND)), P((400 * XMAX, y, GROUND))
    gd.line([a, b], fill=dim(GRIDC, 0.22), width=S); ad.line([a, b], fill=dim(GRIDC, 0.35), width=1)

# ---- towers: lit windows on the faces that look at us ----
def windows(seed, rate=0.12):
    rr = random.Random(seed)
    def draw(view, fc, rd, rgd, nc):
        pts = fc['pts']; n = fc['n']
        if abs(n[1]) < 0.9 and abs(n[0]) < 0.9: return
        lo, hi = np.min(pts, 0), np.max(pts, 0)
        u = 0 if abs(n[1]) > 0.9 else 1                    # along the face
        cen = np.mean(pts, 0); d = view.depth(cen)
        if view.px(1.0, cen) < 1.6: return
        for z in np.arange(lo[2] + 2.0, hi[2] - 1.0, 3.2):
            for a in np.arange(lo[u] + 1.0, hi[u] - 1.0, 2.4):
                if rr.random() > rate: continue
                p0 = np.array(cen, float); p1 = np.array(cen, float)
                p0[u], p0[2] = a, z; p1[u], p1[2] = a + 0.8, z + 1.1
                off = n * 0.05; q0, q1 = view.proj(p0 + off), view.proj(p1 + off)
                col = mix(ORANGE, (255, 210, 160), rr.random() * 0.6) if rr.random() < 0.8 else mix(PINK, WHITE, 0.3)
                col = dim(col, rr.uniform(0.35, 0.9) * min(1.0, 60 / d) ** 0.4)
                box = [min(q0[0], q1[0]), min(q0[1], q1[1]), max(q0[0], q1[0]), max(q0[1], q1[1])]
                rd.rectangle(box, fill=col + (255,)); rgd.rectangle(box, fill=dim(col, 0.5))
    return draw

r = random.Random(73)
def frustum(group, x, y, a, b, z0, z1):                    # a blunt pyramid: a square a wide at z0, b wide at z1
    c0 = [(x - a, y - a), (x + a, y - a), (x + a, y + a), (x - a, y + a)]
    c1 = [(x - b, y - b), (x + b, y - b), (x + b, y + b), (x - b, y + b)]
    h, sl = z1 - z0, a - b
    for i, nn in enumerate(((0, -h, sl), (h, 0, sl), (0, h, sl), (-h, 0, sl))):
        j = (i + 1) % 4
        v.face(group, [(*c0[i], z0), (*c0[j], z0), (*c1[j], z1), (*c1[i], z1)], nn)
    v.face(group, [(*c1[0], z1), (*c1[1], z1), (*c1[2], z1), (*c1[3], z1)], (0, 0, 1))
def tower(x, y, w, d, top, seed):
    rb = random.Random(seed * 3 + 1); kind = rb.random()      # (its own dice: the approved layout doesn't move)
    if kind < 0.35 and top > 30:                           # brutalist: blunt stepped slabs
        z1, z2 = GROUND + (top - GROUND) * 0.55, GROUND + (top - GROUND) * 0.8
        v.box(3, x - w / 2, x + w / 2, y - d / 2, y + d / 2, GROUND, z1, detail=windows(seed))
        v.box(3, x - w * 0.37, x + w * 0.37, y - d * 0.37, y + d * 0.37, z1, z2, detail=windows(seed + 2))
        v.box(3, x - w * 0.24, x + w * 0.24, y - d * 0.24, y + d * 0.24, z2, top, detail=windows(seed + 3))
    elif kind < 0.55 and top > 30:                         # brutalist: a slab under a blunt pyramid
        zp = GROUND + (top - GROUND) * 0.7
        v.box(3, x - w / 2, x + w / 2, y - w / 2, y + w / 2, GROUND, zp, detail=windows(seed))
        frustum(3, x, y, w / 2, w * 0.14, zp, top)
    else:
        v.box(3, x - w / 2, x + w / 2, y - d / 2, y + d / 2, GROUND, top, detail=windows(seed))
    if r.random() < 0.5:                                   # a smaller block stepped on top, an aerial
        w2 = w * r.uniform(0.4, 0.7)
        v.box(3, x - w2 / 2, x + w2 / 2, y - w2 / 2, y + w2 / 2, top, top + r.uniform(4, 14), detail=windows(seed + 1))

# the far city: a wide ring of towers, to be hazed over
for k in range(int(60 * XMAX)):
    y = r.uniform(170, 420); x = r.uniform(-1, 1) * y * 0.9 * XMAX
    tower(x, y, r.uniform(10, 26), r.uniform(10, 26), r.uniform(10, 150) * r.choice((0.5, 1, 1, 1.4)), k * 7)
A_far = v.render_faces()
fade = Image.new('RGB', (WS, HS), tuple(int(c) for c in HAZE))
mask = Image.fromarray((np.asarray(A_far, np.float32) * 0.58).astype(np.uint8))
v.art = Image.composite(fade, v.art, mask); v.ad = ImageDraw.Draw(v.art); ad = v.ad
v.glow = v.glow.point(lambda q: int(q * 0.55)); v.gd = ImageDraw.Draw(v.glow); gd = v.gd

# ---- a machine at work: a heavy cargo craft crossing the sky behind her, a container slung under it ----
def world_at(sx, sy, d):
    return v.C + v.f * d + v.r * (sx * S - v.CX) / v.FOC * d + v.u * (v.CY - sy * S) / v.FOC * d
CR = world_at(*((840, 320) if MODE == 'tall' else (2560, 75)), 115.0)
ax = np.array((1.0, 0.25, 0.0))
v.boxAlong(3, CR - ax * 14, CR + ax * 14, 7.0, 3.6)                       # the hull
v.boxAlong(3, CR + ax * 9 + (0, 0, 2.6), CR + ax * 14 + (0, 0, 2.6), 4.0, 1.6)   # the cab
for sgn in (-1, 1):
    for t in (-10, 10):                                    # four engine pods
        c = CR + ax * t + np.array((-ax[1], ax[0], 0)) * sgn * 5.2
        v.cyl(3, c + (0, 0, -1.6), c + (0, 0, 1.6), 1.6, n=10)
BOX = CR + (0, 0, -13)
v.boxAlong(3, BOX - ax * 7, BOX + ax * 7, 4.5, 4.5)                       # the container
A_craft = v.render_faces(); ad, gd = v.ad, v.gd
for t in (-5, 5):                                          # its cables
    v.line3d(CR + ax * t + (0, 0, -1.8), BOX + ax * t + (0, 0, 2.25), dim(ORANGE, 0.6), 1.0, 3)
for sgn in (-1, 1):
    for t in (-10, 10):                                    # thrust glowing under the pods, lights on the hull
        c = CR + ax * t + np.array((-ax[1], ax[0], 0)) * sgn * 5.2
        q = P(c + (0, 0, -1.8)); rr_ = v.px(1.2, c)
        gd.ellipse([q[0] - rr_ * 2, q[1] - rr_, q[0] + rr_ * 2, q[1] + rr_ * 3], fill=dim(ORANGE, 0.8))
        hd.ellipse([q[0] - rr_ * 10, q[1] - rr_ * 6, q[0] + rr_ * 10, q[1] + rr_ * 14], fill=(50, 16, 8))
for t in (-14, 14):
    q = P(CR + ax * t); rr_ = max(S, v.px(0.5, CR))
    ad.ellipse([q[0] - rr_, q[1] - rr_, q[0] + rr_, q[1] + rr_], fill=mix(RED, WHITE, 0.4))
    gd.ellipse([q[0] - rr_ * 4, q[1] - rr_ * 4, q[0] + rr_ * 4, q[1] + rr_ * 4], fill=dim(RED, 0.9))
v.art = Image.composite(fade, v.art, Image.fromarray((np.asarray(A_craft, np.float32) * 0.3).astype(np.uint8)))
v.ad = ImageDraw.Draw(v.art); ad = v.ad

# the near city: fewer, closer, kept off her face and her hand
for k in range(int(12 * XMAX)):
    y = r.uniform(80, 160); x = r.uniform(-1, 1) * y * 0.8 * XMAX
    sx = P((x, y, 0))[0] / S                              # her face and hand stay clear
    if HOLO['x0'] - 40 < sx < HOLO['x0'] + HOLO['th'] * 0.62: continue
    tower(x, y, r.uniform(8, 18), r.uniform(8, 18), r.uniform(5, 70), 500 + k * 11)
A_near = v.render_faces()
dust = Image.new('RGB', (WS, HS), tuple(int(c * 0.8) for c in HAZE))
v.art = Image.composite(dust, v.art, Image.fromarray((np.asarray(A_near, np.float32) * 0.42).astype(np.uint8)))
v.ad = ImageDraw.Draw(v.art); ad = v.ad
bands = Image.new('RGB', (WS, HS)); bd = ImageDraw.Draw(bands); rd_ = random.Random(31)
for _ in range(14 if MODE == 'tall' else 22):               # drifting bands of dust across the city
    cy_ = hzp + rd_.uniform(-520, 160) * S * (1 if MODE == 'tall' else 0.5); cx_ = rd_.uniform(-0.2, 1.2) * WS
    hw, hh_ = rd_.uniform(0.25, 0.6) * WS, rd_.uniform(12, 40) * S
    bd.ellipse([cx_ - hw, cy_ - hh_, cx_ + hw, cy_ + hh_], fill=dim(mix(ORANGE, (150, 60, 40), 0.5), rd_.uniform(0.3, 0.6)))
v.art = ImageChops.add(v.art, bands.filter(ImageFilter.GaussianBlur(24 * S))); v.ad = ImageDraw.Draw(v.art); ad = v.ad

# ---- the walkway: a narrow deck crossing in front of us from a tower on the left and away off the right, its
# railing, lamps on its posts ----
DZ = -1.2                                                  # the deck a little below our eyes
DIR = np.array((1.0, 0.4, 0.0)); DIR /= np.linalg.norm(DIR); SIDE = np.array((-DIR[1], DIR[0], 0.0))
FIGP = np.array((3.2, 12.0, DZ)) if MODE == 'tall' else np.array((3.4, 8.0, DZ))
def deck(t, w=0.0, z=DZ): q = FIGP + DIR * t + SIDE * w; return (q[0], q[1], z)
DW = 2.4; T0, T1 = -7.0, 70.0
ts = np.arange(T0, T1, 2.0)
for t0, t1 in zip(ts[:-1], ts[1:]):
    v.face(4, [deck(t0, -DW / 2), deck(t1, -DW / 2), deck(t1, DW / 2), deck(t0, DW / 2)], (0, 0, 1))
    v.face(4, [deck(t0, -DW / 2, DZ - 0.5), deck(t1, -DW / 2, DZ - 0.5), deck(t1, -DW / 2), deck(t0, -DW / 2)], -SIDE)
    v.face(4, [deck(t1, -DW / 2, DZ - 0.5), deck(t0, -DW / 2, DZ - 0.5), deck(t0, DW / 2, DZ - 0.5), deck(t1, DW / 2, DZ - 0.5)], (0, 0, -1))
for t in np.arange(T0 + 1, T1, 1.6):                        # posts both sides
    for wo in (-DW / 2 + 0.06, DW / 2 - 0.06):
        v.rod(5, deck(t, wo), deck(t, wo, DZ + 1.1), 0.04)
for t in np.arange(T0 + 8, T1, 14.0):                        # struts down to the streets
    v.rod(4, deck(t, 0, DZ - 0.5), deck(t, 0, GROUND), 0.25)
c0 = FIGP + DIR * T0                                        # the pylon it leaves from, on the left
PY = [(c0[0] + dx, c0[1] + dy) for dx, dy in ((-0.35, -0.3), (0.15, -0.3), (0.15, 0.3), (-0.35, 0.3))]
for x_, y_ in PY: v.rod(4, (x_, y_, GROUND), (x_, y_, DZ + 3.0), 0.05)    # a slim lattice pylon
for z_ in np.arange(DZ + 3.0, GROUND, -1.6):
    for i in range(4):
        a_, b_ = PY[i], PY[(i + 1) % 4]
        v.rod(4, (*a_, z_), (*b_, z_ - 1.6), 0.025); v.rod(4, (*a_, z_), (*b_, z_), 0.035)
A_walk = v.render_faces(); ad, gd = v.ad, v.gd
for wo in (-DW / 2 + 0.06, DW / 2 - 0.06):                   # top and middle rails as neon
    for z, c in ((DZ + 1.1, ORANGE), (DZ + 0.55, RED)):
        pts = [P(deck(t, wo, z)) for t in np.linspace(T0 + 1, T1, 120)]
        v.tube(pts, dim(c, 0.8 if z > DZ + 1 else 0.5), 1.4, 5)
for t in np.arange(T0 + 4, T1, 8.0):                         # lamps on the near posts
    q = P(deck(t, -DW / 2 + 0.06, DZ + 1.2)); rad = v.px(0.1, deck(t)) + S
    hd.ellipse([q[0] - rad * 24, q[1] - rad * 24, q[0] + rad * 24, q[1] + rad * 24], fill=(40, 12, 8))
    gd.ellipse([q[0] - rad * 3, q[1] - rad * 3, q[0] + rad * 3, q[1] + rad * 3], fill=dim(mix(ORANGE, WHITE, 0.3), 0.7))
    ad.ellipse([q[0] - rad, q[1] - rad, q[0] + rad, q[1] + rad], fill=mix(ORANGE, WHITE, 0.6))

# ---- the lone figure in a long coat on the deck, looking up at her ----
FIG = FIGP + SIDE * 0.2
foot = P(FIG); head = P(FIG + (0, 0, 1.85)); k = (foot[1] - head[1]) / 142.0
fx, fy = foot[0], foot[1]
coat = [(fx + k * a, fy + k * b) for a, b in ((-9, -120), (11, -120), (24, -24), (28, 0), (8, -5), (2, -32), (-4, -5), (-24, 0), (-20, -24))]
hd.ellipse([fx - 90 * k, fy - 170 * k, fx + 90 * k, fy + 20 * k], fill=(70, 22, 18))
pool = [P(FIG + (math.cos(a) * 1.1, math.sin(a) * 1.1, 0.01)) for a in np.linspace(0, 2 * math.pi, 40)]
gd.polygon(pool, fill=(70, 24, 16))                         # the lamp's light where he stands
figMask = Image.new('L', (WS, HS)); fm = ImageDraw.Draw(figMask)
fm.polygon(coat, fill=255); fm.ellipse([fx - 10 * k, fy - 142 * k, fx + 10 * k, fy - 120 * k], fill=255)
gd.polygon(coat, fill=(0, 0, 0)); gd.ellipse([fx - 12 * k, fy - 144 * k, fx + 12 * k, fy - 118 * k], fill=(0, 0, 0))

out = v.render()
oa = np.asarray(out, np.float32)
fM = np.asarray(figMask, np.float32)[..., None] / 255
oa = oa * (1 - fM)
out = Image.fromarray(np.clip(oa, 0, 255).astype(np.uint8)); od = ImageDraw.Draw(out)
rim = (255, 190, 120)
od.line(coat[:4], fill=rim, width=max(2, int(2.2 * k)), joint='curve')
od.line([coat[0], coat[8], coat[7]], fill=mix(PINK, WHITE, 0.25), width=max(2, int(2.2 * k)), joint='curve')   # her light
od.line(g['circle'](fx, fy - 131 * k, 10 * k, 30)[26:31] + g['circle'](fx, fy - 131 * k, 10 * k, 30)[1:6], fill=mix(PINK, WHITE, 0.25), width=max(2, int(2 * k)))
g_c = g['circle'](fx, fy - 131 * k, 10 * k, 30)[12:28]
od.line(g_c, fill=rim, width=max(2, int(2 * k)), joint='curve')

# ---- what stands in front of her (the near towers, the deck, the figure), at the picture's size ----
occ = np.maximum(np.maximum(np.asarray(A_near, np.float32), np.asarray(A_walk, np.float32)), np.asarray(figMask, np.float32)) / 255
scene = out.resize((v.W, v.H), Image.LANCZOS)
occ = np.asarray(Image.fromarray((occ * 255).astype(np.uint8)).resize((v.W, v.H), Image.LANCZOS), np.float32)[..., None] / 255
W, H = v.W, v.H

# ---- the woman: the traced photo as a hologram, as approved (scan lines, colour split, echoes, wash, beam, streaks,
# sparkles, glitch bands), added over the city, hidden behind what stands in front of her ----
rh = random.Random(73)
holo = Image.open(os.path.join(HERE, 'hologram_6389408.png')).convert('RGBA')
th = HOLO['th']; tw = int(holo.width * th / holo.height); holo = holo.resize((tw, th), Image.LANCZOS)
hx0, hy0 = HOLO['x0'], HOLO['y0']
lines = Image.new('RGB', (W, H)); lines.paste(holo.convert('RGB'), (hx0, hy0), holo.getchannel('A'))
her = Image.new('L', (W, H)); her.paste(holo.getchannel('A'), (hx0, hy0))
L_ = np.asarray(lines, np.float32); A_ = np.asarray(her, np.float32)[..., None] / 255
rows = np.arange(H)[:, None, None]
per = 6 if MODE == 'tall' else 4
scan = np.where(rows % per < per // 3 + (1 if per == 4 else 0), 1.75, 0.32)
L_ = L_ * scan
sh_ = 14 if MODE == 'tall' else 8
def shifted(arr, dx, dy): return np.roll(np.roll(arr, dx, axis=1), dy, axis=0)
split = shifted(L_, -sh_, 0) * np.array([1.0, 0.2, 0.55]) + shifted(L_, sh_, 0) * np.array([1.0, 0.6, 0.15])
echo = shifted(L_, 0, -int(th * 0.018)) * 0.34 + shifted(L_, int(th * 0.006), -int(th * 0.04)) * 0.16
wash = np.array([150, 40, 70], np.float32) * A_ * 0.28 * scan
holoArt = L_ * 0.6 + echo + split * 0.35 + wash
holoGlow = L_ * 1.0 + split * 0.6 + echo * 0.6 + wash * 0.8
fx_ = Image.new('RGB', (W, H)); fd = ImageDraw.Draw(fx_)        # her halo, the projection beam, light streaks
fd.ellipse([hx0 + tw * 0.05, hy0 - th * 0.06, hx0 + tw * 0.95, hy0 + th * 0.85], fill=(80, 20, 40))
beamX = hx0 + tw * 0.5; baseY = H if MODE == 'tall' else H
fd.polygon([(beamX - tw * 0.06, baseY), (beamX + tw * 0.06, baseY), (hx0 + tw * 0.9, hy0 + th * 0.35), (hx0 + tw * 0.1, hy0 + th * 0.35)], fill=(70, 18, 34))
streak = Image.new('RGB', (W, H)); sd = ImageDraw.Draw(streak)
for _ in range(42):
    x = hx0 + rh.randint(int(tw * 0.1), int(tw * 0.9)); y0 = hy0 + rh.randint(int(th * 0.1), int(th * 0.9)); Ln = rh.randint(int(th * 0.08), int(th * 0.32))
    fd.line([(x, y0), (x, y0 - Ln)], fill=dim(hue(rh.random()), 0.5), width=rh.randint(2, 6))
    sd.line([(x, y0), (x, y0 - Ln * 0.6)], fill=dim(mix(PINK, WHITE, 0.5), 0.35), width=1)
# glitch bands: rows of her slip sideways (only two thin slips across her face)
ga, gg = holoArt.copy(), holoGlow.copy()
flare = Image.new('RGB', (W, H)); fl = ImageDraw.Draw(flare)
for gi in range(15):
    if gi < 2:
        y = rh.randint(hy0 + int(th * 0.08), hy0 + int(th * 0.36)); hh = rh.randint(3, 6); dx = rh.choice((-1, 1)) * rh.randint(10, 22)
    else:
        y = rh.randint(hy0 + int(th * 0.4), hy0 + th - int(th * 0.16)); hh = rh.randint(5, 26); dx = rh.choice((-1, 1)) * rh.randint(24, 90)
    y = min(max(y, 0), H - hh - 1)
    ga[y:y + hh] = np.roll(ga[y:y + hh], dx, axis=1); gg[y:y + hh] = np.roll(gg[y:y + hh], dx, axis=1)
    if rh.random() < 0.7: fl.rectangle([hx0 + dx, y, hx0 + tw + dx, y + 1], fill=dim(hue(rh.random()), 0.7))
holoArt, holoGlow = ga, gg
edge = np.asarray(her.filter(ImageFilter.FIND_EDGES), np.float32)
eys, exs = np.nonzero(edge > 60)
spark = Image.new('RGB', (W, H)); spd = ImageDraw.Draw(spark)
for _ in range(620):
    i = rh.randrange(len(eys)); x, y = exs[i] + rh.randint(-30, 30), eys[i] + rh.randint(-30, 10); b = rh.random()
    spd.point((x, y), fill=dim(mix(PINK, WHITE, 0.6), 0.4 + 0.6 * b))
    if b > 0.9: fl.ellipse([x - 3, y - 3, x + 3, y + 3], fill=dim(PINK, 0.9))
glowI = Image.fromarray(np.clip(holoGlow, 0, 255).astype(np.uint8))
glowI = ImageChops.add(glowI, flare)
gl = np.asarray(glowI.filter(ImageFilter.GaussianBlur(22)), np.float32) + np.asarray(glowI.filter(ImageFilter.GaussianBlur(6)), np.float32)
add = holoArt + gl * 0.8 + np.asarray(fx_.filter(ImageFilter.GaussianBlur(40)), np.float32) \
      + np.asarray(streak, np.float32) + np.asarray(spark, np.float32) + np.asarray(flare, np.float32) * 0.6
behind = np.asarray(her.filter(ImageFilter.GaussianBlur(25)), np.float32)[..., None] / 255
sa = np.asarray(scene, np.float32) * (1 - 0.55 * behind * (1 - occ)) + add * (1 - occ * 0.92)
yy, xx = np.mgrid[0:H, 0:W]                                 # her pink light falling on what stands near her
lc = (hx0 + tw * 0.6, hy0 + th * 0.55)
fall = np.clip(1 - np.hypot(xx - lc[0], (yy - lc[1]) * 1.2) / (th * 0.95), 0, 1)[..., None] ** 1.6
occN = np.asarray(Image.fromarray((np.maximum(np.asarray(A_near, np.float32), np.asarray(A_walk, np.float32))).astype(np.uint8)).resize((W, H), Image.LANCZOS), np.float32)[..., None] / 255
sa = sa + np.array((255, 50, 100), np.float32) * 0.16 * fall * occN

# ---- ash and grey snow falling through it all, a few close flakes out of focus ----
rs = random.Random(9)
snow = Image.new('RGB', (W, H)); snd = ImageDraw.Draw(snow)
for _ in range(1400 if MODE == 'tall' else 2600):
    x, y = rs.uniform(0, W), rs.uniform(0, H); L = rs.uniform(1, 5); c = dim(mix((200, 180, 175), ORANGE, rs.random() * 0.5), rs.uniform(0.15, 0.55))
    snd.line([(x, y), (x - L * 0.3, y + L)], fill=c, width=1)
near = Image.new('RGB', (W, H)); nd = ImageDraw.Draw(near)
for _ in range(40 if MODE == 'tall' else 70):
    x, y = rs.uniform(0, W), rs.uniform(0, H); rr = rs.uniform(3, 8)
    nd.ellipse([x - rr, y - rr, x + rr, y + rr], fill=dim((210, 180, 170), rs.uniform(0.2, 0.45)))
sa = sa + np.asarray(snow, np.float32) + np.asarray(near.filter(ImageFilter.GaussianBlur(3)), np.float32)
scene = Image.fromarray(np.clip(sa, 0, 255).astype(np.uint8))

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('DUSTFALL', 'Jura%5Bwght%5D.ttf', 120, 110, 'clean', spacing=34, variation=[300])
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_DF.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.25 + 0.75 * np.clip((xs - 900) / 1100, 0, 1)) ** 1.6    # the title on a darker, moodier left
    w['finish'](sa, (S_, A_, SH_ * 0), 'DF')
