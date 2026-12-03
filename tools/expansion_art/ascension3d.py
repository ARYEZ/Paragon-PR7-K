# ASCENSION's pictures (the owner's design, after a fan picture the owner sent of the game's night sky: the game's own
# ring left out, everything else in our own way): a deep starry night with a nebula band across it, an enormous
# planet rising behind jagged mountains, its edge lit, snow on the peaks catching its light, haze between the
# ridges, twin leaning spires with beams of light rising from them, and a dark pine treeline in front. Built in
# depth (neon3d.py): the ridges are heightfields at three distances seen by one camera, the spires solid.
#
#   python3 -I tools/expansion_art/ascension3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, 0.0, 4.0), (0.0, 100.0, 4.0)                                     # level: verticals stay upright
F = 560.0                                                                               # places are given as they look
if MODE == 'tall':                                                                      # from here: px across and up
    v = View(g, 1100, 1260, 2, CAM, TARGET, F, 550, 900)                                # from the horizon, at the tall
else:                                                                                   # picture's scale
    v = View(g, 2840, 570, 2, CAM, TARGET, F * 0.8, 2150, 370, hue0=0.55)
Q = lambda xp, Y, zp: (xp * Y / F, Y, CAM[2] + zp * Y / F)
S, WS, HS = v.S, v.WS, v.HS
P = v.proj
r = random.Random(57)
XMAX = 3700 if MODE == 'wide' else 700

# ---- the night: stars, a nebula band ----
for y in range(HS): v.ad.line([(0, y), (WS, y)], fill=mix((3, 0, 6), (50, 10, 30), (y / HS) ** 1.6))
band = (lambda t: P(Q(-XMAX * 0.95 + t * XMAX * 1.9, 900, 80 + t * 760))) if MODE == 'tall' else (lambda t: P(Q(-900 + t * 2600, 900, 40 + t * 520)))            # the band, low left to high right
neb = Image.new('RGB', (WS, HS)); nd = ImageDraw.Draw(neb)
for _ in range(420):
    q = band(r.random()); rr = r.uniform(30, 110) * S; q = (q[0] + r.gauss(0, 60 * S), q[1] + r.gauss(0, 60 * S))
    nd.ellipse([q[0] - rr, q[1] - rr * 0.6, q[0] + rr, q[1] + rr * 0.6], fill=mix((90, 14, 60), (200, 80, 60), r.random() ** 2))
for _ in range(180):
    q = band(r.random()); rr = r.uniform(10, 40) * S; q = (q[0] + r.gauss(0, 35 * S), q[1] + r.gauss(0, 35 * S))
    nd.ellipse([q[0] - rr, q[1] - rr * 0.5, q[0] + rr, q[1] + rr * 0.5], fill=(10, 0, 6))
v.art = ImageChops.add(v.art, neb.filter(ImageFilter.GaussianBlur(28 * S))); v.ad = ImageDraw.Draw(v.art)
for _ in range(int(3000 * WS / 2200)):
    if r.random() < 0.5: q = band(r.random()); x, y = q[0] + r.gauss(0, 90 * S), q[1] + r.gauss(0, 90 * S)
    else: x, y = r.uniform(0, WS), r.uniform(0, HS * 0.75)
    b = r.random() ** 3; c = mix((0, 0, 0), mix(WHITE, hue(x / WS), 0.3), 0.25 + 0.75 * b)
    v.ad.ellipse([x - S * 0.5, y - S * 0.5, x + S * 0.5, y + S * 0.5], fill=c)
    if b > 0.85: v.gd.ellipse([x - 2 * S, y - 2 * S, x + 2 * S, y + 2 * S], fill=c)
for _ in range(3):                                                                    # a few shooting stars
    x, y = r.uniform(0.1, 0.9) * WS, r.uniform(0.05, 0.4) * HS; L = r.uniform(60, 140) * S
    v.gd.line([(x, y), (x - L, y + L * 0.35)], fill=(120, 60, 60), width=S); v.ad.line([(x, y), (x - L * 0.3, y + L * 0.1)], fill=(255, 220, 210), width=S)

# ---- the planet rising behind the mountains ----
PC = Q(55, 1400, -110); pc = P(PC); pr = v.px(520 * 1400 / F, PC)
pl = Image.new('RGB', (WS, HS)); pd = ImageDraw.Draw(pl)
pd.ellipse([pc[0] - pr, pc[1] - pr, pc[0] + pr, pc[1] + pr], fill=(40, 10, 22))
for k in range(30):
    y = pc[1] - pr + k * pr * 2 / 30; half = math.sqrt(max(0, pr ** 2 - (y - pc[1]) ** 2))
    pd.line([(pc[0] - half, y), (pc[0] + half, y)], fill=mix((40, 10, 22), (120, 50, 50), r.random() * 0.6), width=max(1, int(pr / 15 * r.uniform(0.4, 1))))
for _ in range(6):                                                                    # storms swirling in its bands
    a = r.uniform(-0.7, 0.4); dd = r.uniform(0.2, 0.8); q = (pc[0] + pr * dd * math.cos(a + 3.6), pc[1] + pr * dd * math.sin(a + 3.6)); rr = pr * r.uniform(0.03, 0.08)
    pd.ellipse([q[0] - rr * 1.8, q[1] - rr, q[0] + rr * 1.8, q[1] + rr], fill=(140, 60, 56))
pl = pl.filter(ImageFilter.GaussianBlur(6 * S))
yy, xx = np.mgrid[0:HS, 0:WS].astype(np.float32)
d = np.sqrt((xx - pc[0]) ** 2 + (yy - pc[1]) ** 2) / pr
lit = np.clip((-(xx - pc[0]) * 0.55 - (yy - pc[1]) * 0.85) / pr, 0, 1) ** 1.6
inside = (d < 1).astype(np.float32)
pa = np.asarray(pl, np.float32) * (0.35 + 1.4 * lit[..., None]) * inside[..., None]
pa += (np.exp(-((d - 1) / 0.008) ** 2) * (0.3 + 1.7 * lit))[..., None] * np.array([255, 150, 120], np.float32) * 0.6
v.art = Image.fromarray(np.clip(np.asarray(v.art, np.float32) * (1 - inside[..., None]) + pa, 0, 255).astype(np.uint8)); v.ad = ImageDraw.Draw(v.art)
pm = Image.fromarray((inside * 255).astype(np.uint8)); v.glow.paste((0, 0, 0), (0, 0), pm); v.gd = ImageDraw.Draw(v.glow)   # no stars through it
v.hd.ellipse([pc[0] - pr * 1.2, pc[1] - pr * 1.2, pc[0] + pr * 1.2, pc[1] + pr * 1.2], fill=(70, 22, 34))
v.gd.arc([pc[0] - pr, pc[1] - pr, pc[0] + pr, pc[1] + pr], 190, 290, fill=(200, 90, 80), width=3 * S)

# ---- the ridges, far to near: heightfields at three distances ----
def heights(seed, n, amp, peaks):
    rr = random.Random(seed); ys = [0.0] * n; step = n - 1; sc_ = amp
    while step > 1:
        for i in range(0, n - 1, step): ys[i + step // 2] = (ys[i] + ys[i + step]) / 2 + rr.uniform(-sc_, sc_)
        step //= 2; sc_ *= 0.62
    return ys
def ridge(Y, z0, amp, seed, col, edge, peaks, snow=False):
    n = 257; ys = heights(seed, n, amp, peaks); pts = []; tops = []
    for i in range(n):
        xp = -XMAX + i * 2 * XMAX / (n - 1); zp = z0 - ys[i]
        for (px_, ph, pw) in peaks: zp += ph * max(0, 1 - abs(xp - px_) / pw) ** 1.3
        pts.append(P(Q(xp, Y, zp))); tops.append((xp, zp))
    poly = pts + [(pts[-1][0], HS + 10), (pts[0][0], HS + 10)]
    v.ad.polygon(poly, fill=col); v.gd.polygon(poly, fill=(0, 0, 0)); v.hd.polygon(poly, fill=(0, 0, 0))
    v.tube(pts, dim(edge, 0.6), 1.2, 6)
    if snow:                                                                       # snow on the peaks, lit from the left
        for i in range(2, n - 2):
            if pts[i][1] < pts[i - 2][1] and pts[i][1] < pts[i + 2][1] and pts[i][1] < HS * 0.75:
                for k in range(4):
                    L = r.uniform(8, 26) * S; dx = r.uniform(-0.6, -0.1)
                    a = (pts[i][0] + r.uniform(-4, 2) * S, pts[i][1] + r.uniform(2, 8) * S)
                    v.ad.line([a, (a[0] + dx * L, a[1] + L)], fill=dim((255, 200, 200), r.uniform(0.25, 0.55)), width=max(1, S))
    return pts
ridge(300, 10, 170, 3, (34, 8, 20), PINK, ((10, 230, 260), (-400, 90, 160), (410, 120, 180), (-1300, 160, 300), (1500, 140, 300)), snow=True)
yh = P(Q(0, 300, 10))[1]; v.hd.rectangle([0, yh - 10 * S, WS, yh + 90 * S], fill=(34, 10, 18))

def spires(xp, Y, zp, hp, wp, beamTop):
    base = Q(xp, Y, zp); h = hp * Y / F; w = wp * Y / F
    for s in (-1, 1):
        a = (base[0] + s * w * 1.5, base[1], base[2]); b = (base[0] + s * w * 0.7, base[1], base[2] + h)
        v.boxAlong(2, a, b, w * 0.8, w * 0.7, up=(0, 1, 0))
        v.boxAlong(2, b, (b[0] - s * w * 0.15, b[1], b[2] + h * 0.12), w * 0.45, w * 0.4, up=(0, 1, 0))
    v.render_faces()
    top = P((base[0], base[1], base[2] + h * 0.9)); bt = (top[0], -50 if beamTop == 0 else P(Q(xp, Y, beamTop))[1]); W_ = max(2, v.px(w * 0.12, base))
    v.gd.polygon([(top[0] - W_ * 2.5, top[1]), (top[0] + W_ * 2.5, top[1]), (bt[0] + W_ * 1.5, bt[1]), (bt[0] - W_ * 1.5, bt[1])], fill=(255, 110, 80))
    v.ad.polygon([(top[0] - W_ * 0.5, top[1]), (top[0] + W_ * 0.5, top[1]), (bt[0] + W_ * 0.3, bt[1]), (bt[0] - W_ * 0.3, bt[1])], fill=(255, 225, 195))
    v.hd.ellipse([top[0] - W_ * 30, top[1] - W_ * 20, top[0] + W_ * 30, top[1] + W_ * 20], fill=(170, 60, 40))
    for _ in range(18):                                                            # sparks rising in the beam
        t = r.random() ** 1.5; q = (top[0] + (bt[0] - top[0]) * t + r.uniform(-3, 3) * W_, top[1] + (bt[1] - top[1]) * t)
        v.gd.ellipse([q[0] - W_, q[1] - W_, q[0] + W_, q[1] + W_], fill=(255, 190, 140))

spires(330, 300, 35, 150, 9, 480)                                                       # the far pair, right
ridge(150, -100, 90, 7, (20, 4, 12), RED, ((-320, 130, 220), (330, 150, 200), (-1400, 120, 300), (1300, 150, 300)))
yh = P(Q(0, 150, -100))[1]; v.hd.rectangle([0, yh - 10 * S, WS, yh + 70 * S], fill=(26, 8, 14))
spires(-320, 150, 24, 320, 17, 0)                                                      # the near pair, left, on its peak
ZG = -1.1                                                                               # the floor, a little below us
zpAt = lambda Y: (ZG - CAM[2]) * F / Y                                                  # how high it looks at Y
ridge(70, zpAt(70) + 30, 22, 11, (10, 2, 6), ORANGE, ())                                # foothills, where the floor ends
yh = P(Q(0, 70, zpAt(70)))[1]; v.hd.rectangle([0, yh - 160 * S, WS, yh + 10 * S], fill=(70, 20, 32))
# ---- the grid floor, from our feet to the foothills ----
GC = g['GRIDC']; XG = XMAX * 0.11
for k in range(-int(XG / 2.0), int(XG / 2.0) + 1):
    x = k * 2.0
    for Y0, Y1 in ((4, 20), (20, 40), (40, 69)):
        f = 1 - Y0 / 75
        v.line3d((x, Y0, ZG), (x, Y1, ZG), dim(GC, 0.25 + 0.55 * f), 1.0, 4, steps=10, dimGlow=0.45 * f)
Yk = 4.0
while Yk < 69:
    f = 1 - Yk / 75
    v.line3d((-XG, Yk, ZG), (XG, Yk, ZG), dim(GC, 0.25 + 0.55 * f), 1.0, 4, steps=4, dimGlow=0.45 * f); Yk += 2.0 + Yk * 0.06

out = v.render(halo=80)
# ---- the pines in front, dark against the haze ----
TREES = []; rt = random.Random(5); xp = -XMAX - 20
while xp < XMAX + 20:
    Yt = rt.uniform(46, 62); hp = rt.uniform(110, 210) * (1 if MODE == 'tall' else 0.7); base = P(Q(xp, Yt, zpAt(Yt))); hp *= v.FOC / S / F; w = hp * S * 0.3; hpS = hp * S
    pts = [(base[0] - w * 0.06, base[1])]
    for k in range(7, 0, -1):
        yk = base[1] - hpS * (7 - k) / 7.5 - hpS * 0.08; wk = w * 0.5 * (k / 7) ** 0.9
        pts += [(base[0] - wk, yk), (base[0] - wk * 0.35, yk - hpS * 0.1)]
    tip = (base[0], base[1] - hpS); right = [(2 * base[0] - p[0], p[1]) for p in reversed(pts)]
    TREES.append((pts + [tip] + right, base[0])); xp += rt.uniform(18, 46) * (1 if abs(xp) > 260 else 2.2) * (1 if MODE == 'tall' else 1.8)               # fewer in the middle
tm = Image.new('L', (WS, HS)); tmd = ImageDraw.Draw(tm)
for poly, x0 in TREES: tmd.polygon(poly, fill=255)
out = Image.composite(Image.new('RGB', (WS, HS), (6, 1, 4)), out, tm); od = ImageDraw.Draw(out)
for poly, x0 in TREES: od.line(poly[1:-1], fill=dim(v.neon(x0), 0.45), width=max(1, S))
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('ASCENSION', 'MarcellusSC-Regular.ttf', 136, 130, 'carved', spacing=14)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_AS.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.5 + 0.5 * np.clip((xs - 500) / 1000, 0, 1))                         # the sky behind the title dimmed
    w['finish'](sa, (S_, A_, SH_ * 0), 'AS')
