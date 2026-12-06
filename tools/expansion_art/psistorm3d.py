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
tops = sorted([t for t in TOWERS if abs(t[0] + t[1]) < 70], key=lambda t: -t[4] / (t[2] + 20))[:7]
TOPSET = set(tops)
# crystals grown on the struck rooftops (MACRO 3's OVERCHARGE: crystal tones)
rc = random.Random(43); HITS = []
def shard(base, hgt, wd, lean):
    b = np.asarray(base, float); tip = b + np.array((lean[0], lean[1], hgt))
    c = [b + np.array((dx, dy, 0)) for dx, dy in ((-wd, -wd), (wd, -wd), (wd, wd), (-wd, wd))]
    for i in range(4): v.face(3, [c[i], c[(i + 1) % 4], tip])
    return tip
for (x0, x1, y0, y1, h) in tops:
    cxm, cym = (x0 + x1) / 2, (y0 + y1) / 2; best = None
    for i in range(rc.randint(4, 6)):
        base = (cxm + rc.uniform(-1.4, 1.4), cym + rc.uniform(-1.2, 1.2), h)
        tip = shard(base, rc.uniform(2.2, 5.0) * (1.4 if i == 0 else 1.0), rc.uniform(0.4, 0.75), (rc.uniform(-0.8, 0.8), rc.uniform(-0.4, 0.4)))
        if best is None or tip[2] > best[2]: best = tip
    HITS.append(best)
# debris and cars torn from the streets, lifted towards the orb
rd_ = random.Random(61); LIFTED = []
for i in range(26 if MODE == 'tall' else 34):
    t = rd_.random(); z = 5 + t ** 1.2 * 30
    pos = np.array((rd_.uniform(-24, 24) * (1 - 0.5 * t), rd_.uniform(32, 48), z))
    car = i % 4 == 0
    L = 4.2 if car else rd_.uniform(0.5, 1.6)
    dirv = np.array((rd_.uniform(-1, 1), rd_.uniform(-1, 1), rd_.uniform(-0.6, 0.6))); dirv /= np.linalg.norm(dirv)
    up = np.array((rd_.uniform(-1, 1), rd_.uniform(-1, 1), 1.0))
    a, b = pos - dirv * L / 2, pos + dirv * L / 2
    v.boxAlong(4, a, b, 1.8 if car else L * rd_.uniform(0.5, 1), 1.3 if car else L * rd_.uniform(0.4, 0.9), up=up)
    LIFTED.append((pos, a, b, car))
mask = v.render_faces(); ad, gd = v.ad, v.gd
for pos, a, b, car in LIFTED:                                   # their trails, rising from the street
    v.line3d(pos - np.array((0, 0, 1.2)), pos - np.array((0, 0, 5.0)), dim(mix(PINK, RED, 0.4), 0.35), 0.6, 3, steps=6, dimGlow=0.4)
    if car:
        for side in (-0.7, 0.7):
            q = P(a + np.cross(b - a, (0, 0, 1)) / np.linalg.norm(np.cross(b - a, (0, 0, 1))) * side); rr = max(2, v.px(0.18, a))
            gd.ellipse([q[0] - rr * 2, q[1] - rr * 2, q[0] + rr * 2, q[1] + rr * 2], fill=(255, 40, 40)); ad.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=(255, 150, 140))
for tip in HITS:                                               # the crystals glowing from inside
    q = P(tip); rr = v.px(1.6, tip)
    gd.ellipse([q[0] - rr, q[1] - rr * 0.4, q[0] + rr, q[1] + rr * 1.6], fill=(150, 40, 60))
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
                struck = (x0, x1, y0, y1, h) in TOPSET and zz > h - 7
                roll = rw.random()
                if roll > (0.45 if struck else 0.22): continue
                if side == 'front': q = [P((uu, at - 0.02, zz)), P((uu + 0.5, at - 0.02, zz)), P((uu + 0.5, at - 0.02, zz + 0.7)), P((uu, at - 0.02, zz + 0.7))]
                else: q = [P((at, uu, zz)), P((at, uu + 0.5, zz)), P((at, uu + 0.5, zz + 0.7)), P((at, uu, zz + 0.7))]
                col = dim(v.neon(q[0][0]), rw.uniform(0.35, 0.7))
                if struck and roll < 0.18: col = (255, 205, 190)                      # blown out white-hot
                elif struck and roll < 0.3: col = dim(col, 0.25)                    # flickering, nearly out
                ad.polygon(q, fill=col); gd.polygon(q, fill=dim(col, 0.6 if struck else 0.4))

# ---- lightning from the orb down to the tallest towers ----
rb = random.Random(31)
def bolt3(a, b, steps, jag):
    pts = [a]
    for i in range(1, steps):
        t = i / steps
        pts.append(a + (b - a) * t + np.array((rb.uniform(-jag, jag), rb.uniform(-jag, jag) * 0.5, rb.uniform(-jag, jag) * 0.4)))
    return pts + [b]
rsp = random.Random(77)
for (x0, x1, y0, y1, h), hit in zip(tops, HITS):
    for _ in range(26):                                        # sparks pouring off the roof's edge
        ex = rsp.uniform(x0, x1); fall = rsp.uniform(0.5, 9); drift = rsp.uniform(-1.2, 1.2)
        a_ = P((ex, y0 - 0.1, h)); b_ = P((ex + drift * fall / 9, y0 - 0.3 - fall * 0.05, h - fall))
        q = P((ex + drift * fall / 9, y0 - 0.3, h - fall))
        gd.line([a_, q], fill=dim(ORANGE, 0.12), width=S)
        rr = max(1, v.px(0.12, (ex, y0, h)))
        gd.ellipse([q[0] - rr * 2, q[1] - rr * 2, q[0] + rr * 2, q[1] + rr * 2], fill=dim(ORANGE, 0.7))
        ad.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=(255, 215, 170))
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
# a shockwave rolling down the road towards us
for k, (rad, br) in enumerate(((42, 1.0), (40.6, 0.45), (39.4, 0.22), (38.4, 0.1))):
    pts = []
    for a in np.linspace(-1.35, 1.35, 140):
        p = (rad * math.sin(a) * 1.4, 58 - rad * math.cos(a), 0.02)
        if p[1] > 2.0: pts.append(P(p))
    if len(pts) > 1:
        v.tube(pts, dim(mix(PINK, ORANGE, 0.4), min(1, br * 1.3)), 2.4 if k == 0 else 1.2, 14 if k == 0 else 6)
wv = [P((x_, 58 - 42 * math.cos(math.asin(max(-1, min(1, x_ / 58.8)))), 0)) for x_ in (-20, 20)]
c_ = P((0, 16, 0)); rr = v.px(14, (0, 16, 0))
hd.ellipse([c_[0] - rr * 2, c_[1] - rr * 0.35, c_[0] + rr * 2, c_[1] + rr * 0.35], fill=(80, 20, 28))
# a pack of motorbikes racing down the road towards us, headlights on, their light trailing back behind them
rk = random.Random(88); BIKES = []
for i in range(16 if MODE == 'tall' else 20):
    Yb = 7 + (i / 15) ** 1.4 * 22 + rk.uniform(-0.8, 0.8)
    BIKES.append((rk.uniform(-1, 1) * (1.6 + Yb * 0.08) - 0.6, Yb))
for xb, Yb in sorted(BIKES, key=lambda b: -b[1]):
    def B(dx, dz, dy=0.0): return P((xb + dx, Yb + dy, dz))
    for dx in (-0.12, 0.12):                                   # light trails from the headlights, back up the road
        a_, b_ = B(dx * 0.5, 0.75), B(dx * 3, 0.45, 14 + rk.uniform(0, 10))
        gd.line([a_, b_], fill=dim(mix(RED, PINK, 0.3), 0.7), width=max(2, int(v.px(0.14, (xb, Yb, 0)))))
        ad.line([a_, b_], fill=dim(mix(RED, ORANGE, 0.3), 0.8), width=max(1, int(v.px(0.04, (xb, Yb, 0)))))
    nc = v.neon(B(0, 0)[0]); lw = max(1, int(v.px(0.025, (xb, Yb, 0))))
    parts = [[B(-0.05, 0.0), B(-0.06, 0.6), B(0.06, 0.6), B(0.05, 0.0)],                                  # the front wheel
             [B(-0.2, 0.5), B(-0.26, 0.92), B(0.26, 0.92), B(0.2, 0.5)],                                   # fairing
             [B(-0.44, 0.9), B(-0.44, 0.98), B(0.44, 0.98), B(0.44, 0.9)],                                 # handlebars
             [B(-0.3, 0.92), B(-0.33, 1.2), B(-0.2, 1.33), B(0.2, 1.33), B(0.33, 1.2), B(0.3, 0.92)]]     # the rider, hunched
    for q in parts:
        ad.polygon(q, fill=(8, 1, 5)); gd.polygon(q, fill=(0, 0, 0)); ad.line(q + [q[0]], fill=dim(nc, 0.75), width=lw); gd.line(q + [q[0]], fill=dim(nc, 0.3), width=3 * lw)
    hc = B(0, 1.43); hr3 = v.px(0.15, (xb, Yb, 1.4))
    gd.ellipse([hc[0] - hr3, hc[1] - hr3, hc[0] + hr3, hc[1] + hr3], fill=(0, 0, 0))
    ad.ellipse([hc[0] - hr3, hc[1] - hr3, hc[0] + hr3, hc[1] + hr3], fill=(8, 1, 5), outline=dim(nc, 0.75), width=lw)
    ad.arc([hc[0] - hr3 * 0.7, hc[1] - hr3 * 0.4, hc[0] + hr3 * 0.7, hc[1] + hr3 * 0.4], 0, 180, fill=dim(mix(nc, WHITE, 0.4), 0.8), width=lw)  # the visor
    for sx in (-1, 1):                                                                                        # mirrors
        mq = B(sx * 0.46, 1.06); mr = v.px(0.05, (xb, Yb, 1))
        ad.ellipse([mq[0] - mr, mq[1] - mr, mq[0] + mr, mq[1] + mr], fill=dim(nc, 0.7))
    hl = B(0, 0.74, -0.3); rl = v.px(0.1, (xb, Yb, 0.7))
    gd.ellipse([hl[0] - rl * 2.2, hl[1] - rl * 1.8, hl[0] + rl * 2.2, hl[1] + rl * 1.8], fill=(200, 80, 60))
    ad.ellipse([hl[0] - rl, hl[1] - rl * 0.8, hl[0] + rl, hl[1] + rl * 0.8], fill=(255, 235, 220))
    pool = B(0, 0, -2.2); rp = v.px(1.4, (xb, Yb - 2.2, 0))
    hd.ellipse([pool[0] - rp, pool[1] - rp * 0.25, pool[0] + rp, pool[1] + rp * 0.25], fill=(60, 22, 20))
# the horizon's line under the city
v.line3d((-XMAX * 1.5, 52, 0), (XMAX * 1.5, 52, 0), dim(PINK, 0.7), 1.2, 6, steps=4)

# ---- the city in the wet road: its glow reflected ----
out = v.render(halo=90)
# the wet road: the city, the storm and the orb mirrored, rippling, strongest on the road itself
oa = np.asarray(out, np.float32); hzp = int(v.hz * S); refl = np.zeros_like(oa)
rows = np.arange(hzp + 1, HS); dy = rows - hzp
src_rows = np.clip(hzp - dy, 0, HS - 1)
shift = (np.sin(dy / (3.0 * S) + 0.6 * np.sin(dy / (17.0 * S))) * (1.0 + dy / (40.0 * S)) * S).astype(int)
xsI = np.arange(WS)
for i, rrow in enumerate(rows):
    refl[rrow] = oa[src_rows[i], np.clip(xsI + shift[i], 0, WS - 1)]
fade = np.clip(1 - dy / (420.0 * S), 0, 1) ** 1.6
half = dy * 2.4 / 1.7
road = np.clip(1 - np.abs(xsI[None, :] - v.CX) / np.maximum(half[:, None], 1), 0, 1) ** 0.5
k_ = np.zeros((HS, WS), np.float32); k_[hzp + 1:] = fade[:, None] * (0.12 + 0.3 * road)
out = Image.fromarray(np.clip(oa + refl * k_[..., None], 0, 255).astype(np.uint8))

# ---- the figure, close in the foreground, his back to us, a fist raised to the storm ----
# traced from a free Pexels photo (13169913, "Man Raising His Hand", Pexels licence: free to change and use; its body
# cut out by rembg's u2net_human_seg; kept as psistorm_13169913.png, the photo's light and the mask), mirrored so the
# fist reaches up towards the orb: a dark figure, the photo's backlight turned into a neon rim, his outline lit.
from PIL import ImageOps
ph = Image.open(os.path.join(HERE, 'psistorm_13169913.png')); lum0, msk0 = ph.split()
lum0, msk0 = ImageOps.mirror(lum0), ImageOps.mirror(msk0)
mb = msk0.point(lambda q: 255 if q > 100 else 0); top = mb.getbbox()[1]
row = np.asarray(mb)[top + 6]; fistX = float(np.mean(np.nonzero(row)[0]))
if MODE == 'tall': FX_, FY_, BOT = 700, 590, 1300
else: FX_, FY_, BOT = 2170, 185, 610
k = (BOT - FY_) * S / (ph.size[1] - top)
fw, fh = int(ph.size[0] * k), int(ph.size[1] * k)
ox, oy = int(FX_ * S - fistX * k), int(FY_ * S - top * k)
lum = np.asarray(lum0.resize((fw, fh), Image.LANCZOS), np.float32) / 255
m = msk0.resize((fw, fh), Image.LANCZOS).point(lambda q: 255 if q > 110 else 0).filter(ImageFilter.GaussianBlur(0.8 * S))
M = np.asarray(m, np.float32) / 255
cols = np.array([v.neon(ox + x) for x in range(fw)], np.float32)[None, :, :]          # neon by place across the picture
inner = np.asarray(m.filter(ImageFilter.MinFilter(int(6 * S) | 1)), np.float32) / 255
rim = np.clip((lum - 0.35) / 0.65, 0, 1) ** 1.8 * (0.35 + 0.65 * (1 - inner))           # the backlight round his edges
g_ = ImageFilter.GaussianBlur(fw / 500)
la = np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).filter(g_), np.float32)
gx = np.zeros_like(la); gy = np.zeros_like(la); gx[:, 1:-1] = la[:, 2:] - la[:, :-2]; gy[1:-1, :] = la[2:, :] - la[:-2, :]
edge = np.hypot(gx, gy) * inner; edge = np.clip((edge / max(1e-6, np.percentile(edge[inner > 0.5], 98)) - 0.25) / 0.75, 0, 1)
body = np.array((6, 1, 4), np.float32) + cols * (rim[..., None] * 1.3 + edge[..., None] * 0.3) + lum[..., None] * np.array((6, 2, 4), np.float32)
outl = np.clip(np.asarray(m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(int(2 * S) | 1)), np.float32) / 255 * 3, 0, 1)
fig = Image.fromarray(np.clip(body, 0, 255).astype(np.uint8))
oa = np.asarray(out, np.float32)
y0, y1 = max(0, oy), min(HS, oy + fh); x0, x1 = max(0, ox), min(WS, ox + fw)
sub = (slice(y0 - oy, y1 - oy), slice(x0 - ox, x1 - ox))
glowF = np.zeros_like(oa)
glowF[y0:y1, x0:x1] = cols[:, sub[1]] * outl[sub][..., None]
gI = Image.fromarray(np.clip(glowF, 0, 255).astype(np.uint8))
glowF = np.asarray(gI.filter(ImageFilter.GaussianBlur(10 * S)), np.float32) * 2.2 + np.asarray(gI.filter(ImageFilter.GaussianBlur(3 * S)), np.float32) * 0.8
reg = oa[y0:y1, x0:x1]
mm = M[sub][..., None]
oa[y0:y1, x0:x1] = reg * (1 - mm) + np.asarray(fig, np.float32)[sub] * mm
oa[y0:y1, x0:x1] += (cols[:, sub[1]] * 0.6 + 100) * outl[sub][..., None]
oa = oa + glowF
out = Image.fromarray(np.clip(oa, 0, 255).astype(np.uint8))
# the fist alight, and a stream of power from it up to the orb: three strands twisting round each other
hand = (FX_ * S, FY_ * S + 0.012 * fh)
fl = Image.new('RGB', (WS, HS)); fd = ImageDraw.Draw(fl)
hr2 = 0.05 * fw
fd.ellipse([hand[0] - hr2 * 1.6, hand[1] - hr2 * 1.6, hand[0] + hr2 * 1.6, hand[1] + hr2 * 1.6], fill=(220, 70, 60))
oc2 = P(ORB); strands = []
for j in range(3):
    pts = []
    for t in np.linspace(0, 1, 160):
        bx = hand[0] + (oc2[0] - hand[0]) * t; by = hand[1] + (oc2[1] - hand[1]) * t - math.sin(math.pi * t) * 30 * S
        amp = (5 + 16 * math.sin(math.pi * t)) * S
        pts.append((bx + amp * math.sin(t * 18 + j * 2.09), by + amp * 0.3 * math.cos(t * 18 + j * 2.09)))
    strands.append(pts)
    fd.line(pts, fill=dim([ORANGE, mix(ORANGE, RED, 0.5), ORANGE][j], 1.0), width=12 * S, joint='curve')
out = ImageChops.add(out, fl.filter(ImageFilter.GaussianBlur(6 * S))); od = ImageDraw.Draw(out)
for j, pts in enumerate(strands):
    od.line(pts, fill=mix([ORANGE, mix(ORANGE, RED, 0.5), ORANGE][j], WHITE, 0.5), width=max(2, int(2 * S)), joint='curve')
od.ellipse([hand[0] - hr2 * 0.25, hand[1] - hr2 * 0.25, hand[0] + hr2 * 0.25, hand[1] + hr2 * 0.25], fill=(255, 225, 210))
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
