# REFRACTION's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (a shimmering dome over a forest of crystal trees, a beam of light split three ways, the
# title split into three colours), now built in depth (neon3d.py): crystal trees with faceted trunks, branches and
# glowing shards, each with a faint copy of itself beside it in another colour (refracted and copied), a vast dome
# whose skin shimmers in oily bands, a floating crystal splitting a white beam into pink, red and orange across the
# forest, and a glossy grid floor reflecting it all. Our own design: no film's imagery.
#
#   python3 -I tools/expansion_art/refraction3d.py <fonts folder> <out folder> [tall|wide]
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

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

CAM, TARGET = (0.0, -4.0, 3.0), (0.0, 60.0, 6.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 620, 550, 780)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 560, 2150, 360, hue0=0.55)
S, WS, HS = v.S, v.WS, v.HS
P = v.proj
r = random.Random(58)
DC, DR = (0.0, 50.0, 0.0), (38.0 if MODE == 'tall' else 40.0)                                                    # the dome

hz = int(v.hz * S)
for y in range(HS):
    if y < hz: v.ad.line([(0, y), (WS, y)], fill=mix((6, 0, 6), (60, 12, 30), (y / max(1, hz)) ** 1.6))
    else: v.ad.line([(0, y), (WS, y)], fill=mix((22, 4, 12), (4, 0, 3), min(1, (y - hz) / (HS - hz))))
for _ in range(int(400 * WS / 2200)):
    x, y = r.uniform(0, WS), r.uniform(0, hz * 0.7); b = r.random() ** 3
    v.ad.point((x, y), fill=dim(mix(WHITE, hue(x / WS), 0.4), 0.3 + 0.7 * b))
rs3 = random.Random(91)
for _ in range(int(26 * WS / 2200)):                                                    # stars copied three times over
    x, y = rs3.uniform(0, WS), rs3.uniform(0, hz * 0.6)
    for k, c in enumerate((PINK, RED, ORANGE)):
        q = (x + (k - 1) * 4 * S, y + (k - 1) * 1.5 * S); v.gd.ellipse([q[0] - 2 * S, q[1] - 2 * S, q[0] + 2 * S, q[1] + 2 * S], fill=dim(c, 0.7)); v.ad.ellipse([q[0] - S * 0.7, q[1] - S * 0.7, q[0] + S * 0.7, q[1] + S * 0.7], fill=mix(c, WHITE, 0.5))
# a far ridge seen through the dome, blurred and split into three colours
ridgeImg = Image.new('RGB', (WS, HS)); rdr = ImageDraw.Draw(ridgeImg); rr_ = random.Random(19)
hs = [0.0] * 65; st = 64; amp = 9.0
while st > 1:
    for i in range(0, 64, st): hs[i + st // 2] = (hs[i] + hs[i + st]) / 2 + rr_.uniform(-amp, amp)
    st //= 2; amp *= 0.6
for k, c in enumerate((PINK, RED, ORANGE)):
    RW = 5 if MODE == 'tall' else 14
    pts = [P((-32 * RW + i * RW + (k - 1) * 1.6, 120, 9 + hs[i] + 14 * math.exp(-((i - 32) / 9) ** 2))) for i in range(65)]
    rdr.polygon(pts + [(pts[-1][0], hz), (pts[0][0], hz)], fill=dim(c, 0.22)); rdr.line(pts, fill=dim(c, 0.8), width=2 * S)
v.art = ImageChops.add(v.art, ridgeImg.filter(ImageFilter.GaussianBlur(2 * S))); v.ad = ImageDraw.Draw(v.art)

# ---- the floor: a faint grid ----
def warp(x, y):                                                                       # bent near the dome's edge
    d = math.hypot(x - DC[0], y - DC[1]); w = math.exp(-((d - DR) / 2.5) ** 2)
    return x + 0.9 * w * math.sin(y * 0.9), y + 0.9 * w * math.cos(x * 0.9)
def gridLine(a, b, col, n=120):
    pts = []
    for t in np.linspace(0, 1, n):
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; x, y = warp(x, y)
        if v.depth((x, y, 0)) > 0.8: pts.append(P((x, y, 0)))
    if len(pts) > 1: v.tube(pts, col, 1.0, 3, dimGlow=0.3)
for k in range(-30, 31):
    gridLine((k * 3.0, 1), (k * 3.0, 120), dim(GRIDC, 0.35))
Yk = 2.0
while Yk < 120:
    gridLine((-90, Yk), (90, Yk), dim(GRIDC, 0.3 * max(0.2, 1 - Yk / 120)), n=240); Yk += 1.5 + Yk * 0.05

# ---- crystal trees ----
def shard(grp, c, s_, col=None):
    a = np.array(c, float); tips = [a + d for d in ([0, 0, s_ * 1.6], [0, 0, -s_ * 0.8], [s_, 0, 0], [-s_, 0, 0], [0, s_, 0], [0, -s_, 0])]
    T, B, E, W_, N, Sx = tips
    for (p, q) in ((E, N), (N, W_), (W_, Sx), (Sx, E)):
        v.face(grp, [T, p, q], None); v.face(grp, [B, q, p], None)
TIPS = []
def tree(x, y, h, seed, grp=2, lean=0.0):
    rt = random.Random(seed); L_ = lambda p: (p[0] + lean * p[2], p[1], p[2])          # lean: x moves with height
    _box, _shard = v.boxAlong, shard
    boxAlong = lambda g_, a, b, *k, **kw: _box(g_, L_(a), L_(b), *k, **kw)
    shardL = lambda g_, c, s_: _shard(g_, L_(c), s_)
    boxAlong(grp, (x, y, 0), (x + rt.uniform(-0.3, 0.3), y, h), 0.35, 0.35, up=(0, 1, 0))
    for j in range(6):
        bz = h * (0.35 + j * 0.11); ang = rt.uniform(0, 2 * math.pi); L = rt.uniform(1.2, 2.8) * (1 - j * 0.08)
        tip = (x + L * math.cos(ang), y + L * math.sin(ang) * 0.6, bz + L * 0.7)
        boxAlong(grp, (x, y, bz), tip, 0.14, 0.14, up=(0, 0, 1)); shardL(grp, tip, 0.32); TIPS.append(L_(tip))
    shardL(grp, (x, y, h + 0.4), 0.45); TIPS.append(L_((x, y, h + 0.4)))
TREES = []
for k in range(26):
    y = r.uniform(16, 62); x = r.uniform(-24, 24) * (y / 40) ** 0.5; h = r.uniform(7, 13)
    if abs(x) < 3.5 and y < 34: continue
    TREES.append((x, y, h, k))
TREES.sort(key=lambda t: -t[1])
for (x, y, h, k) in TREES: tree(x, y, h, k)
DOUBLED = min(TREES, key=lambda t: abs(t[0] - 9) + abs(t[1] - 26))                    # one tree copied in full, leaning away
tree(DOUBLED[0] + 0.8, DOUBLED[1] + 0.3, DOUBLED[2], DOUBLED[3], lean=0.32)
MUT = min(TREES, key=lambda t: abs(t[0] + 9) + abs(t[1] - 30))
mx_, my_, mh_ = MUT[0], MUT[1], MUT[2]
for c_ in range(3):                                                                    # coils climbing round its trunk
    prev = None
    for j in range(40):
        t = j / 39; a = t * 5 * math.pi + c_ * 2.1; rr = 0.6 + 1.6 * t
        p = (mx_ + rr * math.cos(a), my_ + rr * math.sin(a) * 0.7, mh_ * (0.25 + 0.85 * t))
        if prev: v.boxAlong(2, prev, p, 0.09, 0.09, up=(0, 0, 1))
        prev = p
    shard(2, prev, 0.3); TIPS.append(prev)
# 5: shards hanging in the air above the forest
AIR = []
ra = random.Random(77)
for _ in range(22):
    c = (ra.uniform(-22, 26), ra.uniform(20, 58), ra.uniform(12, 24)); shard(1, c, ra.uniform(0.3, 0.8)); AIR.append(c)
prism = (-4.0, 30.0, 13.0)                                                             # the floating crystal
shard(1, prism, 1.4)
mask = v.render_faces()

# each tree's faint copy, offset and in another colour: drawn as glow only
ghost = Image.new('RGB', (WS, HS)); gh = ImageDraw.Draw(ghost)
for (x, y, h, k) in TREES:
    dx = 1.6 if k % 2 else -1.6; col = hue(((k * 0.37) % 1))
    a, b = P((x + dx, y + 0.5, 0)), P((x + dx, y + 0.5, h + 0.4))
    gh.line([a, b], fill=dim(col, 0.5), width=max(1, S))
    rt = random.Random(k)
    for j in range(6):
        bz = h * (0.35 + j * 0.11); ang = rt.uniform(0, 2 * math.pi); L = rt.uniform(1.2, 2.8) * (1 - j * 0.08)
        c = P((x + dx, y + 0.5, bz)); t_ = P((x + dx + L * math.cos(ang), y + 0.5 + L * math.sin(ang) * 0.6, bz + L * 0.7))
        gh.line([c, t_], fill=dim(col, 0.35), width=max(1, S))
v.art = ImageChops.add(v.art, ghost); v.glow = ImageChops.add(v.glow, ghost.point(lambda q: q // 2)); v.ad = ImageDraw.Draw(v.art); v.gd = ImageDraw.Draw(v.glow)
for t in TIPS:                                                                         # the shards glow
    q = P(t); rr = max(1, v.px(0.22, t)); col = hue(min(1, max(0, q[0] / WS)))
    v.gd.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=dim(col, 0.8))

# ---- the beam: white in from the sky, split three ways by the crystal ----
pp = P(prism)
A_ = np.array(prism, float); D_ = np.array((-60, 60, 80), float) - A_; D_ /= np.linalg.norm(D_)
oc = A_ - np.array(DC, float); bq = oc @ D_; tq = -bq + math.sqrt(max(0, bq * bq - (oc @ oc - DR * DR)))
hit = A_ + D_ * tq                                                                     # where the beam crosses the skin
c_, s_ = math.cos(0.32), math.sin(0.32); D2 = np.array((D_[0] * c_ - D_[2] * s_, D_[1], D_[0] * s_ + D_[2] * c_))
outer = hit + D2 * 200
for a_, b_ in ((P(tuple(outer)), P(tuple(hit))), (P(tuple(hit)), pp)):
    v.gd.line([a_, b_], fill=(255, 230, 225), width=5 * S); v.ad.line([a_, b_], fill=WHITE, width=2 * S)
hq = P(tuple(hit)); v.gd.ellipse([hq[0] - 10 * S, hq[1] - 10 * S, hq[0] + 10 * S, hq[1] + 10 * S], fill=(255, 200, 200))
# 3: some of the floating shards split light too
for c in AIR[:4]:
    q = P(c)
    for k, col in enumerate((PINK, RED, mix(ORANGE, RED, 0.35))):
        e = P((c[0] + 1.5 + k * 1.2, c[1] - 1.0, c[2] - 4.0))
        v.gd.line([q, e], fill=dim(col, 0.5), width=4 * S); v.ad.line([q, e], fill=col, width=max(1, S))
for k, col in enumerate((PINK, RED, mix(ORANGE, RED, 0.35))):
    end = P((2 + k * 9, 20 + k * 4, 0))
    v.gd.line([pp, end], fill=dim(col, 0.5), width=12 * S); v.ad.line([pp, end], fill=col, width=3 * S)
    v.hd.ellipse([end[0] - 60 * S, end[1] - 20 * S, end[0] + 60 * S, end[1] + 20 * S], fill=dim(col, 0.5))
v.gd.ellipse([pp[0] - 12 * S, pp[1] - 12 * S, pp[0] + 12 * S, pp[1] + 12 * S], fill=(200, 140, 140))

# the beams' landings: streaks of colour fanning across the floor
for k, col in enumerate((PINK, RED, mix(ORANGE, RED, 0.35))):
    ex, ey = 2 + k * 9, 20 + k * 4
    for j in range(9):
        a = math.radians(-60 + j * 15); L = 2.5 + (j % 3)
        v.line3d((ex, ey, 0.02), (ex + L * math.cos(a), ey + L * math.sin(a), 0.02), dim(col, 0.6), 1.0, 4, steps=6, dimGlow=0.5)
# spiral blooms on the floor, petals in the three colours
rf_ = random.Random(31)
for _ in range(11):
    fx, fy = rf_.uniform(-14, 18), rf_.uniform(7, 30)
    if v.depth((fx, fy, 0)) < 4: continue
    for j in range(8):                                                              # petals round a centre, seen from above
        a = j * math.pi / 4 + fx; px_, py_ = fx + 0.45 * math.cos(a), fy + 0.45 * math.sin(a)
        c = (PINK, RED, ORANGE)[j % 3]; q = P((px_, py_, 0.02)); pw = max(1, v.px(0.2, (px_, py_, 0)))
        v.gd.ellipse([q[0] - pw, q[1] - pw * 0.35, q[0] + pw, q[1] + pw * 0.35], fill=dim(c, 0.55)); v.ad.ellipse([q[0] - pw * 0.6, q[1] - pw * 0.2, q[0] + pw * 0.6, q[1] + pw * 0.2], fill=mix(c, WHITE, 0.2))
    q = P((fx, fy, 0.02)); pw = max(1, v.px(0.12, (fx, fy, 0))); v.ad.ellipse([q[0] - pw, q[1] - pw * 0.4, q[0] + pw, q[1] + pw * 0.4], fill=WHITE)
for c in AIR:
    q = P(c); rr = max(1, v.px(0.5, c)); col = hue(min(1, max(0, q[0] / WS)))
    v.gd.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=dim(col, 0.7))
# ---- the dome, its skin shimmering in oily bands (added light, see-through) ----
skin = Image.new('RGB', (WS, HS)); sd = ImageDraw.Draw(skin)
for i in range(46):                                                                    # bands up the dome
    pts = []
    for t in range(91):
        az = t / 90 * math.pi
        el = min(math.pi / 2 - 0.02, max(0.0, i / 46 * math.pi / 2 + 0.05 * math.sin(az * 3 + i * 0.5) + 0.025 * math.sin(az * 7 - i)))   # swirling like oil
        rr = DR * math.cos(el); pts.append(P((DC[0] + rr * math.cos(az), DC[1] - rr * math.sin(az), DC[2] + DR * math.sin(el))))
    pts = [p for p in pts if p[1] > -1000]
    col = hue((i * 0.13 + math.sin(i * 0.7) * 0.2) % 1)
    sd.line(pts, fill=dim(col, 0.18 + 0.12 * math.sin(i * 1.3) ** 2), width=max(2, int(5 * S * (1 - i / 60))))
for i in range(24):                                                                    # meridians, faint
    a = i / 24 * math.pi
    pts = [P((DC[0] + DR * math.cos(e / 30 * math.pi / 2) * math.cos(a), DC[1] - DR * math.cos(e / 30 * math.pi / 2) * math.sin(a), DC[2] + DR * math.sin(e / 30 * math.pi / 2))) for e in range(31)]
    sd.line(pts, fill=dim(hue(i / 23), 0.12), width=max(1, S))
skin = skin.filter(ImageFilter.GaussianBlur(3 * S))
v.art = ImageChops.add(v.art, skin); v.glow = ImageChops.add(v.glow, skin.point(lambda q: q // 2)); v.ad = ImageDraw.Draw(v.art); v.gd = ImageDraw.Draw(v.glow)
# ---- motes drifting: copies of light ----
for _ in range(160):
    p = (r.uniform(-30, 30), r.uniform(6, 60), r.uniform(0.5, 16))
    if v.depth(p) < 3: continue
    q = P(p); c = hue(r.random()); rr = max(1, v.px(0.12, p))
    v.gd.ellipse([q[0] - rr * 2, q[1] - rr * 2, q[0] + rr * 2, q[1] + rr * 2], fill=dim(c, 0.7)); v.ad.ellipse([q[0] - rr * 0.6, q[1] - rr * 0.6, q[0] + rr * 0.6, q[1] + rr * 0.6], fill=mix(c, WHITE, 0.5))

out = v.render(halo=80)
# ---- everything seen through the dome wavers, as through warped glass ----
dm_ = Image.new('L', (WS, HS)); dmd = ImageDraw.Draw(dm_)
for i in range(30):                                                                    # the dome's outline: its rings filled
    el = i / 30 * math.pi / 2; rr = DR * math.cos(el); z = DC[2] + DR * math.sin(el)
    ring = [(DC[0] + rr * math.cos(a), DC[1] + rr * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 120)]
    ring = [P(p_) for p_ in ring if v.depth(p_) > 1]
    if len(ring) > 2: dmd.polygon(ring, fill=255)
dm_.paste(0, (0, int(v.hz * S) + 2, WS, HS))                                          # above the floor only
dmk = np.asarray(dm_.filter(ImageFilter.GaussianBlur(14 * S)), np.float32) / 255
yy_, xx_ = np.mgrid[0:HS, 0:WS].astype(np.float32)
A_, L1, L2 = 3.2 * S, 23.0 * S, 37.0 * S
sx = xx_ + dmk * A_ * (np.sin(yy_ / L1 + xx_ / (L2 * 3)) + 0.5 * np.sin(yy_ / (L1 * 0.43) - 1.3))
sy = yy_ + dmk * A_ * 0.6 * np.sin(xx_ / L2 + yy_ / (L1 * 2.7))
oa = np.asarray(out, np.float32)
x0 = np.clip(np.floor(sx).astype(int), 0, WS - 2); y0 = np.clip(np.floor(sy).astype(int), 0, HS - 2)
fx = (sx - x0)[..., None]; fy = (sy - y0)[..., None]
wv = (oa[y0, x0] * (1 - fx) + oa[y0, x0 + 1] * fx) * (1 - fy) + (oa[y0 + 1, x0] * (1 - fx) + oa[y0 + 1, x0 + 1] * fx) * fy
out = Image.fromarray(np.clip(wv, 0, 255).astype(np.uint8))
# ---- the floor's reflection ----
hzs = int(v.hz * S)
refl = out.crop((0, max(0, 2 * hzs - HS), WS, hzs)).transpose(Image.FLIP_TOP_BOTTOM)
fade = Image.linear_gradient('L').resize((WS, refl.size[1])).point(lambda q: int((255 - q) * 0.2))
out.paste(refl, (0, hzs), fade)
scene = out.resize((v.W, v.H), Image.LANCZOS)

# ---- the title, as before: three offset colours ----
def splitTitle(Wt, Ht, size, y, spread):
    font = ImageFont.truetype(FONTS + '/Syncopate-Bold.ttf', size)
    sign = np.zeros((Ht, Wt, 3), np.float32); alpha = np.zeros((Ht, Wt), np.float32)
    tw = font.getlength('REFRACTION'); x0 = (Wt - tw) / 2
    for dx, col in ((-spread, PINK), (0, RED), (spread, ORANGE)):
        m = Image.new('L', (Wt, Ht)); ImageDraw.Draw(m).text((x0 + dx, y), 'REFRACTION', font=font, fill=255)
        M = np.asarray(m, np.float32) / 255; gg = np.asarray(m.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
        sign += (M[..., None] + gg[..., None] * 0.6) * np.array(col, np.float32); alpha = np.maximum(alpha, np.maximum(M, gg * 1.5))
    return np.clip(sign, 0, 255), np.clip(alpha, 0, 1)
g['W'], g['H'] = 1100, 1260
s, al = splitTitle(1100, 1260, 104, 140, 8)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    sh = np.zeros((1260, 1100), np.float32)
    res = g['blend'](flat, scene, s, al, sh, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_RF.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.55 + 0.45 * np.clip((xs - 500) / 1000, 0, 1))
    w['finish'](sa, (S_, A_, SH_ * 0), 'RF')
