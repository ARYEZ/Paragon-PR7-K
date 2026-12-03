# PARADOX's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND): the
# picture as approved (a dark pine forest, a rock with a cave mouth at its heart where rings of light turn, a power
# station's cooling tower breathing steam behind it, all of it doubled in a still lake; the title carved and mirrored),
# now built in depth (neon3d.py): the rock a faceted mound with the cave cut into it, the rings receding down its
# throat; the tower a real curved shell; the pines cones in tiers standing at every distance along the shore; the lake
# a mirror (the whole scene seen again from under the water), rippled. Our own design: nothing from the series.
#
#   python3 -I tools/expansion_art/paradox3d.py <fonts folder> <out folder> [tall|wide]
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

CAMH = 2.0
SHORE = 28.0                                               # the far shore, where the rock stands
XW = 45.0 if MODE == 'tall' else 95.0

def build(camz):
    """The scene seen from a camera at height camz (negative: from under the water, for the lake's mirror)."""
    if MODE == 'tall':
        v = View(g, 1100, 1260, 2, (0, 0, camz), (0, 60, camz), 1400, 550, 800)
    else:
        v = View(g, 2840, 570, 2, (0, 0, camz), (0, 60, camz), 900, 2240, 380, hue0=0.55)
    S, WS, HS = v.S, v.WS, v.HS
    P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
    hzr = v.CY
    for y in range(HS):                                    # the night sky, a deep red low down
        t = max(0.0, min(1.0, (hzr - y) / hzr)) if y < hzr else 0
        ad.line([(0, y), (WS, y)], fill=mix((48, 6, 22), (3, 0, 3), t ** 0.6) if y < hzr else (4, 0, 3))
    rs = random.Random(7)
    for _ in range(int(160 * WS / 2200)):                  # a few stars
        x, y = rs.uniform(0, WS), rs.uniform(0, hzr * 0.8); b = rs.random() ** 2
        ad.point((x, y), fill=dim(mix(WHITE, hue(x / WS), 0.4), 0.3 + 0.6 * b))

    v.face(1, [(-XW * 3, SHORE, 0), (XW * 3, SHORE, 0), (XW * 3, 400, 0), (-XW * 3, 400, 0)], (0, 0, 1), seams=False, fill=(5, 1, 3))   # the far shore's land
    # ---- the cooling tower, set back left of the rock, its top behind the title ----
    tx, ty, th = -12.5, 62.0, (28.0 if MODE == 'tall' else 23.0)
    def towerR(t): return 4.6 + 3.4 * ((t - 0.74) / 0.74) ** 2
    n = 20; rings = []
    for k in range(13):
        t = k / 12; r_ = towerR(t)
        rings.append([np.array((tx + r_ * math.cos(a), ty + r_ * math.sin(a), th * t)) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]])
    for k in range(12):
        for i in range(n):
            a0, a1, b0, b1 = rings[k][i], rings[k][(i + 1) % n], rings[k + 1][i], rings[k + 1][(i + 1) % n]
            nn = (a0 + a1) / 2 - np.array((tx, ty, (a0[2] + b0[2]) / 2))
            v.face(2, [a0, a1, b1], nn, seams=False, fill=(12, 2, 6)); v.face(2, [a0, b1, b0], nn, seams=False, fill=(12, 2, 6))
    # ---- the pines, cones in tiers at every distance along the shore ----
    trees = []
    rt = random.Random(21)
    for _ in range(95 if MODE == 'tall' else 150):
        y = rt.uniform(SHORE + 1, 95); x = rt.uniform(-XW if MODE == 'tall' else -XW * 0.42, XW) * (y / 50)
        if abs(x) < 7 and y < SHORE + 7: continue          # the rock's place
        if abs(x - tx) < 7 and abs(y - ty) < 8: continue
        trees.append((x, y, rt.uniform(7, 13) * (0.8 + y / 120)))
    if MODE != 'tall':                                  # the forest thinning out towards the title
        for _ in range(26):
            y = rt.uniform(SHORE + 4, 95); u = rt.random() ** 0.6
            trees.append((-XW * (0.42 + 0.4 * u) * (y / 50), y, rt.uniform(7, 13) * (0.8 + y / 120) * (1 - 0.4 * u)))
    for _ in range(int(14 * XW / 45)):                      # the nearest ones on the shore itself
        sd = rt.choice((-1, 1)) if MODE == 'tall' else rt.choice((-1, 1, 1)); x = sd * rt.uniform(8, XW * (0.6 if MODE == 'tall' else 0.3)); y = rt.uniform(SHORE - 1.5, SHORE + 3)
        trees.append((x, y, rt.uniform(8, 12)))
    tiers = []
    for (x, y, h) in trees:
        w = 0.22 * h; c = np.array((x, y, 0.0))
        for j in range(4):                                  # four tiers, each a cone over the one below
            z0 = h * (0.2 * j) - (0.3 if j == 0 else 0); z1 = z0 + h * 0.42; rr = w * (1 - 0.2 * j)
            if j == 3: z1 = h
            base = [c + (rr * math.cos(a), rr * math.sin(a), z0) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
            tip = c + (0, 0, z1)
            for i in range(8):
                nn = (base[i] + base[(i + 1) % 8]) / 2 - c; nn[2] = rr * 0.6
                v.face(3, [base[i], base[(i + 1) % 8], tip], nn, seams=False, fill=(4, 0, 2))
            tiers.append((base, tip, y))
        for tri in (((-0.12, 0, 0), (0.12, 0, 0), (0.12, 0, h * 0.14)), ((-0.12, 0, 0), (0.12, 0, h * 0.14), (-0.12, 0, h * 0.14))):
            v.face(3, [c + t_ for t_ in tri], (0, -1, 0), seams=False, fill=(4, 0, 2))
    A = v.render_faces(); ad, gd = v.ad, v.gd
    # outlines of the tower and the pines, where their shapes turn away
    def silhouette(ringsPts, col, width, glowW):
        lo = [min(r, key=lambda p: P(p)[0]) for r in ringsPts]; hi = [max(r, key=lambda p: P(p)[0]) for r in ringsPts]
        v.tube([P(p) for p in lo], col, width, glowW); v.tube([P(p) for p in hi], col, width, glowW)
    silhouette(rings, dim(ORANGE, 0.6), 1.3, 6)
    top = rings[-1]; v.tube([P(p) for p in top + [top[0]]], dim(ORANGE, 0.55), 1.2, 5)
    for k in (3, 6, 9):                                     # the shell's bands, only their near half
        near = [p for p in rings[k] if p[1] < ty]
        near.sort(key=lambda p: P(p)[0]); v.tube([P(p) for p in near], dim(RED, 0.3), 1, 3)
    for base, tip, y in tiers:
        lo = min(base, key=lambda p: P(p)[0]); hi = max(base, key=lambda p: P(p)[0])
        col = dim(v.neon(P(tip)[0]), 0.18 + 0.42 * min(1.0, 34.0 / y) ** 1.5)
        v.tube([P(lo), P(tip), P(hi)], col, 1.0, 4)
    # ---- the rock: a low-poly mound on the shore, its facets catching the light ----
    rr_ = random.Random(15)
    RC, RX, RY, RZ = np.array((0.3, SHORE + 3.0, 0.0)), 6.4, 4.0, 7.6
    lat = [0.0, 0.3, 0.58, 0.82, 1.0]; nl = 12
    grid = []
    for li, e in enumerate(lat[:-1]):
        ring = []
        for k in range(nl):
            az = 2 * math.pi * k / nl + (0.13 if li % 2 else 0)
            c_ = math.cos(e * math.pi / 2); jit = rr_.uniform(0.88, 1.1) if li else rr_.uniform(0.95, 1.08)
            ring.append(RC + (RX * c_ * math.cos(az) * jit, RY * c_ * math.sin(az) * jit, RZ * math.sin(e * math.pi / 2) * rr_.uniform(0.92, 1.06)))
        grid.append(ring)
    topP = RC + (0.6, -0.3, RZ * 1.02)
    for li in range(len(grid) - 1):
        for k in range(nl):
            a0, a1, b0, b1 = grid[li][k], grid[li][(k + 1) % nl], grid[li + 1][k], grid[li + 1][(k + 1) % nl]
            for tri in ((a0, a1, b1), (a0, b1, b0)):
                n_ = np.mean(tri, 0) - RC; v.face(4, list(tri), n_, fill=(14, 3, 6))
    for k in range(nl):
        tri = (grid[-1][k], grid[-1][(k + 1) % nl], topP); v.face(4, list(tri), np.mean(tri, 0) - RC, fill=(14, 3, 6))
    v.render_faces(); ad, gd = v.ad, v.gd           # the rock over the forest behind it
    # steam rising from the tower's mouth, drifting right
    rsx = random.Random(3)
    for k in range(9):
        cxp, czp = tx + 2.2 * k, th + 3.0 + 3.2 * k
        r_ = 4.0 + 1.9 * k
        arc = [P((cxp + r_ * math.cos(a), ty, czp + r_ * 0.55 * math.sin(a))) for a in np.linspace(0.2, 2.9, 24)]
        v.tube(arc, dim(PINK, 0.32 - 0.03 * k), 1, 5)
        q = P((cxp, ty, czp)); rr = v.px(r_, (cxp, ty, czp))
        hd.ellipse([q[0] - rr, q[1] - rr * 0.6, q[0] + rr, q[1] + rr * 0.6], fill=(34, 8, 14))
    hd.ellipse([P((tx, ty, th))[0] - v.px(7, (tx, ty, th)), P((tx, ty, th))[1] - v.px(3, (tx, ty, th)),
                P((tx, ty, th))[0] + v.px(7, (tx, ty, th)), P((tx, ty, th))[1] + v.px(3, (tx, ty, th))], fill=(70, 24, 24))
    # ---- the cave mouth, cut into the rock, and the rings turning down its throat ----
    cyF = SHORE - 1.2
    arch = [(x * 0.85 + 0.3, z * 0.85) for x, z in [(-2.4, 0), (-2.35, 3.2), (-1.3, 5.0), (0, 5.8), (1.3, 5.0), (2.35, 3.2), (2.4, 0)]]
    mouth = [P((x, cyF, z)) for x, z in arch]
    ad.polygon(mouth, fill=(0, 0, 0)); gd.polygon(mouth, fill=(0, 0, 0))
    hd.polygon(mouth, fill=(150, 50, 40))
    for k in range(6):                                      # the throat: the arch again, further in, smaller
        d = cyF + 1.2 + 1.3 * k; s_ = 1 - 0.09 * k
        ring = [P(((x - 0.3) * s_ + 0.3, d, z * s_)) for x, z in arch]
        v.tube(ring, dim(ORANGE, 0.55 - 0.07 * k), 1.0, 4)
    v.tube(mouth, dim(ORANGE, 0.85), 2.0, 8)
    rc = np.array((0.3, cyF + 5.0, 2.2))
    for k, rad in enumerate((1.6, 1.15, 0.75)):               # the rings of light, three times, one inside the next
        circ = [P(rc + (rad * math.cos(a), -k * 0.6, rad * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 72)]
        v.tube(circ, hue(k / 2), 2.0, 10)
    q = P(rc); rr = v.px(0.35, rc)
    gd.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=WHITE); ad.ellipse([q[0] - rr * 0.6, q[1] - rr * 0.6, q[0] + rr * 0.6, q[1] + rr * 0.6], fill=WHITE)
    hd.ellipse([q[0] - rr * 9, q[1] - rr * 9, q[0] + rr * 9, q[1] + rr * 9], fill=(150, 56, 50))
    # the shore line
    v.line3d((-XW * 2, SHORE + 0.2, 0), (XW * 2, SHORE + 0.2, 0), dim(PINK, 0.5), 1.0, 4, steps=60)
    return v

vu = build(CAMH)
up = np.asarray(vu.render(), np.float32)
vd = build(-CAMH)
down = np.asarray(vd.render(), np.float32)
S, WS, HS = vu.S, vu.WS, vu.HS
hzr = int(round(vu.CY))
# ---- the lake: the scene from under the water, flipped about the shore's line, rippled and dimmed ----
out = up.copy()
shoreRow = int(round(vu.proj((0, SHORE, 0))[1]))
rows = np.arange(shoreRow, HS)
src_rows = np.clip(2 * hzr - rows, 0, HS - 1)
mir = down[src_rows]                                        # a point at height z shows at 2 x horizon - its row from below
xs = np.arange(WS)
rp = random.Random(9)
lake = np.zeros_like(mir)
for i, r in enumerate(rows):
    d = (r - shoreRow) / max(1, HS - shoreRow)
    shift = int(round((1 + 5 * d) * S * math.sin(r * 0.21 / S + 1.7) * math.sin(r * 0.037 / S)))
    lake[i] = np.roll(mir[i], shift, axis=0)
fade = (0.62 - 0.32 * ((rows - shoreRow) / max(1, HS - shoreRow)))[:, None, None]
out[shoreRow:] = up[shoreRow:] * 0.4 + lake * fade
img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
dl = ImageDraw.Draw(img)
for k in range(int(16 * WS / 2200)):                        # ripples catching the light
    y = shoreRow + 8 * S + (HS - shoreRow) * (rp.random() ** 1.6)
    x0 = rp.uniform(-200, WS); l = rp.uniform(120, 500) * S * (0.4 + (y - shoreRow) / (HS - shoreRow))
    dl.line([(x0, y), (x0 + l, y)], fill=dim(vu.neon(x0), 0.18), width=S)
scene = img.resize((vu.W, vu.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('PARADOX', 'PlayfairDisplay%5Bwght%5D.ttf', 140, 100, 'carved', spacing=22, variation=[500])
if MODE == 'tall':
    s2 = s[::-1]; a2 = al[::-1]                             # its reflection, dim, under it (as approved)
    bot = int(np.nonzero(al.max(axis=1) > 0.5)[0].max())
    shift = 2 * bot + 14 - 1260
    s = np.maximum(s, np.roll(s2, shift, axis=0) * 0.3); al = np.maximum(al, np.roll(a2, shift, axis=0) * 0.3)
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_PX.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'PX')
