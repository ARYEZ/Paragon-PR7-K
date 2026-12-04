# SANCTUM's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the candlelit sanctum as approved (a stone nave of pointed arches going back to a tall stained-glass window, shafts
# of its light through the incense, candles on their stands), now built in depth (neon3d.py). The hooded figures
# are left out (the owner prefers pictures without people): pews stand in their place. Nothing from any band or film.
#
#   python3 -I tools/expansion_art/sanctum3d.py <fonts folder> <out folder> [tall|wide]
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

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


CAM, TARGET = (0.0, -32.0, 9.0), (0.0, 140.0, 22.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 600, 550, 700)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 400, 2130, 300, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
hz = v.hz * S
for y in range(HS):                                                    # the dark of the nave
    ad.line([(0, y), (WS, y)], fill=mix((22, 4, 9), (6, 1, 3), min(1.0, abs(y - hz) / HS * 2)))

XW, YEND, HCOL = 17.0, 104.0, 26.0                                    # the nave's half width, its end, the columns' height
COLS = list(range(-4, 97, 16))

# ---- the floor: stone flags, an aisle runner ----
for k in range(-6, 7):
    v.line3d((k * 4, -30, 0), (k * 4, YEND, 0), dim(GRIDC, 0.4), 1, 3, steps=60, dimGlow=0.3)
for yy in range(-28, int(YEND), 4):
    v.line3d((-XW - 4, yy, 0), (XW + 4, yy, 0), dim(GRIDC, 0.4), 1, 3, steps=6, dimGlow=0.3)
q = [P((-1.6, -30, 0.02)), P((1.6, -30, 0.02)), P((1.6, YEND - 14, 0.02)), P((-1.6, YEND - 14, 0.02))]
ad.polygon(q, fill=(70, 10, 22)); gd.polygon(q, fill=(40, 4, 12))

# ---- the end wall, its tall window and rose ----
XO = XW + 7.0                                                          # the walls close the nave in
def wall(pts, col):                                                    # plain dark walls: no neon edge
    q = []
    for p_ in pts:
        if v.depth(p_) > 0.5: q.append(P(p_))
    ad.polygon(q, fill=col); gd.polygon(q, fill=(0, 0, 0))
wall([(-XO, YEND, 0), (XO, YEND, 0), (XO, YEND, 400), (-XO, YEND, 400)], (16, 3, 7))
for sx in (-1, 1): wall([(sx * XO, -20, 0), (sx * XO, YEND, 0), (sx * XO, YEND, 400), (sx * XO, -20, 400)], (12, 2, 5))
WW, WB, WT = 11.0, 6.0, 62.0
def pointed(cx, w, zb, zs, n=24, hs=1.0):                                       # a pointed arch's outline: up one side, the two arcs, down
    pts = [(cx - w, zb), (cx - w, zs)]
    for t in np.linspace(0, 1, n):                                     # left arc centred on the right springer
        a = math.pi - t * math.radians(60); pts.append((cx + w + 2 * w * math.cos(a), zs + hs * 2 * w * math.sin(a)))
    for t in np.linspace(0, 1, n):
        a = math.radians(60) - t * math.radians(60); pts.append((cx - w + 2 * w * math.cos(a), zs + hs * 2 * w * math.sin(a)))
    return pts + [(cx + w, zb)]
win = pointed(0, WW, WB, WT - 2 * WW * 0.866)
SIDEWIN = []
for k, (y0, y1) in enumerate(zip(COLS[:-1], COLS[1:])):
    cy = (y0 + y1) / 2
    for sx in (-1, 1):
        pts = pointed(cy, 2.6, 9.0, 18.0, 12)
        q = [P((sx * (XO - 0.05), u, z)) for u, z in pts]
        col = ((210, 30, 80), (200, 26, 34), (214, 58, 30))[(k + (sx > 0)) % 3]
        ad.polygon(q, fill=dim(col, 0.8)); gd.polygon(q, fill=dim(col, 0.45))
        ad.line([P((sx * (XO - 0.06), cy, 9.0)), P((sx * (XO - 0.06), cy, 22.0))], fill=(40, 6, 14), width=S)
        ad.line(q + [q[0]], fill=mix(col, WHITE, 0.3), width=S)
        SIDEWIN.append((sx, cy, col))

# ---- the columns, the arcades down each side, the ribs across ----
for y in COLS:
    for sx in (-1, 1):
        v.cyl(1, (sx * XW, y, 0), (sx * XW, y, HCOL), 1.3, n=12)
        v.box(1, sx * XW - 1.8, sx * XW + 1.8, y - 1.8, y + 1.8, 0, 1.2)           # its base
        v.box(1, sx * XW - 1.7, sx * XW + 1.7, y - 1.7, y + 1.7, HCOL, HCOL + 1.0)   # its capital
# ---- the pews, rows each side of the aisle ----
for yy in range(-7, 70, 7):
    for x0, x1 in ((-13.5, -3.0), (3.0, 13.5)):
        v.box(2, x0, x1, yy, yy + 2.6, 1.5, 2.2, fill=(20, 5, 8))                # the seat
        v.box(2, x0, x1, yy + 2.6, yy + 3.2, 0.0, 4.4, fill=(24, 6, 9))         # the back
        for xe in (x0, x1 - 0.5): v.box(2, xe, xe + 0.5, yy, yy + 3.2, 0, 3.0, fill=(28, 7, 10))
# ---- candle stands down the aisle and on the altar ----
STANDS = [(sx * 2.4, y) for y in (4, 18, 32, 46, 60) for sx in (-1, 1)]
for x, y in STANDS:
    v.rod(2, (x, y, 0), (x, y, 5.5), 0.14)
    v.boxAlong(2, (x - 0.8, y, 5.5), (x + 0.8, y, 5.5), 0.25, 0.2)
    for dx in (-0.7, 0, 0.7): v.cyl(2, (x + dx, y, 5.6), (x + dx, y, 6.6 + (0.4 if dx == 0 else 0)), 0.18, n=8, fill=(150, 120, 110))
v.box(2, -6, 6, YEND - 12, YEND - 8, 0, 4.0, fill=(30, 8, 12))                  # the altar
for dx in (-4.5, -1.5, 1.5, 4.5): v.cyl(2, (dx, YEND - 10, 4.0), (dx, YEND - 10, 6.0), 0.25, n=8, fill=(150, 120, 110))
PIPES = []
for sx in (-1, 1):                                                     # a pipe organ either side of the window
    n_ = 6
    for k in range(n_):
        x = sx * (WW + 1.6 + k * 0.95); hgt = 54 - 18 * k / (n_ - 1) - 3 * (k % 2)
        v.cyl(1, (x, YEND - 1.6, 4.0), (x, YEND - 1.6, hgt), 0.42, n=10, fill=(40, 10, 18))
        PIPES.append((x, hgt))
    v.box(1, sx * (WW + 1.6) if sx > 0 else -XO + 0.5, XO - 0.5 if sx > 0 else -(WW + 1.6), YEND - 3, YEND - 0.2, 0, 4.0, fill=(30, 8, 12))
def emblem(view, fc, rd, rgd, nc):                                      # a banner's diamond and its pointed tail
    pts = fc['pts']; x_ = pts[0][0] - 0.05 * math.copysign(1, -pts[0][0])
    ya, yb = pts[0][1], pts[1][1]; zt, zb = pts[2][2], pts[0][2]; ym = (ya + yb) / 2; zm = (zt + zb) / 2 + 1.5
    q = [view.proj((x_, ym, zm + 2.2)), view.proj((x_, ym + 1.1, zm)), view.proj((x_, ym, zm - 2.2)), view.proj((x_, ym - 1.1, zm))]
    rd.polygon(q, fill=(255, 110, 70, 255)); rgd.polygon(q, fill=(170, 40, 20))
    q = [view.proj((x_, ya, zb)), view.proj((x_, ym, zb - 2.0)), view.proj((x_, yb, zb))]
    rd.polygon(q, fill=(70, 10, 20, 255)); rd.line(q, fill=(255, 80, 70, 255), width=S)
for y0, y1 in list(zip(COLS[:-1], COLS[1:]))[:4]:                      # banners hung in the arcades
    cy = (y0 + y1) / 2
    for sx in (-1, 1):
        xb = sx * (XW - 0.4)
        v.face(2, [(xb, cy - 1.6, 13.0), (xb, cy + 1.6, 13.0), (xb, cy + 1.6, 27.0), (xb, cy - 1.6, 27.0)], (-sx, 0, 0), fill=(70, 10, 24), detail=emblem)
v.render_faces(); ad, gd = v.ad, v.gd

# lights and lines after the solids: the window's glass, the arcades, the ribs, the flames
zs = WT - 2 * WW * 0.866
YW = YEND - 0.05
def inside(pt, poly):                                                  # ray casting
    x, y = pt; c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): c = not c
    return c
wq = [P((x, YW, z)) for x, z in win]
ad.polygon(wq, fill=(44, 7, 16)); gd.polygon(wq, fill=(0, 0, 0))     # the stone of the tracery
GLASS = ((210, 30, 80), (200, 26, 34), (214, 58, 30))
for li, lc in enumerate((-5.4, 5.4)):                                  # two tall lancets of diamond panes
    lan = pointed(lc, 4.6, WB + 0.8, 32.0, 16)
    lq = [P((x, YW, z)) for x, z in lan]
    ad.polygon(lq, fill=(60, 8, 20))
    dw, dh = 1.15, 1.7
    for row in range(int((44 - WB) / (dh / 2)) + 1):
        zc = WB + 0.8 + row * dh / 2
        for col in range(-5, 6):
            xc = lc + col * dw + (dw / 2 if row % 2 else 0)
            d = [(xc, zc + dh / 2 * 0.86), (xc + dw / 2 * 0.86, zc), (xc, zc - dh / 2 * 0.86), (xc - dw / 2 * 0.86, zc)]
            if all(inside(c_, lan) for c_ in d):
                k = (row * 3 + col * 2 + li) % 7
                g_ = GLASS[0] if k < 2 else GLASS[1] if k < 5 else GLASS[2]
                q = [P((x, YW, z)) for x, z in d]
                ad.polygon(q, fill=g_); gd.polygon(q, fill=dim(g_, 0.4))
    v.tube(lq, dim(ORANGE, 0.75), 1.2, 4)
rc_ = (0, YW, 49.5); rr = 6.0                                          # the rose: eight petals round a centre
for k in range(8):
    t = k / 8 * 2 * math.pi; cx_, cz_ = rr * 0.6 * math.cos(t), rc_[2] + rr * 0.6 * math.sin(t); pr = rr * 0.36
    q = [P((cx_ + pr * math.cos(a), YW, cz_ + pr * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 24)]
    g_ = GLASS[k % 3]; ad.polygon(q, fill=g_); gd.polygon(q, fill=dim(g_, 0.45)); ad.line(q + [q[0]], fill=(255, 140, 110), width=S)
q = [P((rr * 0.24 * math.cos(a), YW, rc_[2] + rr * 0.24 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 24)]
ad.polygon(q, fill=(255, 150, 120)); gd.polygon(q, fill=(200, 60, 40))
v.tube([P((rr * math.cos(a), YW, rc_[2] + rr * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 60)], dim(ORANGE, 0.8), 1.4, 5)
for cx_ in (-8.3, 8.3):                                                # small trefoils in the spandrels
    for k in range(3):
        t = k / 3 * 2 * math.pi + math.pi / 2; c2 = (cx_ + 0.9 * math.cos(t), 40.5 + 0.9 * math.sin(t))
        q = [P((c2[0] + 0.8 * math.cos(a), YW, c2[1] + 0.8 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 16)]
        ad.polygon(q, fill=GLASS[k]); gd.polygon(q, fill=dim(GLASS[k], 0.4))
v.tube([P((x, YEND - 0.05, z)) for x, z in win], ORANGE, 2.2, 9)
qc = P((0, YEND, 30)); rr = v.px(26, (0, YEND, 0)); hd.ellipse([qc[0] - rr, qc[1] - rr * 1.4, qc[0] + rr, qc[1] + rr * 1.2], fill=(130, 34, 30))
v.tube([P((x, YEND - 0.05, z)) for x, z in pointed(0, WW + 2.2, 0, zs + 0.0)], dim(RED, 0.7), 1.6, 7)
for y0, y1 in zip(COLS[:-1], COLS[1:]):                                # the arcades: pointed arches column to column
    for sx in (-1, 1):
        cy, w = (y0 + y1) / 2, (y1 - y0) / 2
        pts = pointed(cy, w, HCOL + 1, HCOL + 1, 16)[1:-1]
        v.tube([P((sx * XW, y_, z_)) for y_, z_ in pts], dim(v.neon(P((sx * XW, cy, HCOL))[0]), 0.9), 1.8, 7)
for y in COLS[1:]:                                                     # the ribs over the nave
    pts = pointed(0, XW, HCOL + 1, HCOL + 1, 20, 0.5)[1:-1]
    v.tube([P((x_, y, z_)) for x_, z_ in pts], dim(hue(0.5 + 0.5 * math.sin(y / 30)), 0.85 * min(1, 30 / (y + 40))), 2.0, 8)
    for sx in (-1, 1): v.line3d((sx * XW, y - 1.3, 1.2), (sx * XW, y - 1.3, HCOL), dim(v.neon(P((sx * XW, y, 10))[0]), 0.6), 1, 4, steps=4)
def flame(x, y, z, s_=1.0):
    q = P((x, y, z)); fw = v.px(0.22 * s_, (x, y, z)); fh = v.px(0.75 * s_, (x, y, z))
    hd.ellipse([q[0] - fh * 2.4, q[1] - fh * 2.8, q[0] + fh * 2.4, q[1] + fh * 1.2], fill=(90, 26, 10))
    for col, sc_ in (((220, 50, 24), 1.0), ((255, 120, 60), 0.65), ((255, 200, 170), 0.35)):
        pts = [(q[0] + fw * sc_ * math.sin(t) * (1 - u), q[1] - fh * sc_ * u) for t, u in ((t, (1 - math.cos(t)) / 2) for t in np.linspace(-math.pi, math.pi, 30))]
        gd.polygon(pts, fill=dim(col, 0.7)); ad.polygon(pts, fill=col)
for x, y in STANDS:
    for dx in (-0.7, 0, 0.7): flame(x + dx, y, 6.6 + (0.4 if dx == 0 else 0))
for dx in (-4.5, -1.5, 1.5, 4.5): flame(dx, YEND - 10, 6.0, 1.3)
for x, hgt in PIPES:                                                   # the pipes' mouths and tops lit
    v.line3d((x - 0.3, YEND - 2.05, hgt), (x + 0.3, YEND - 2.05, hgt), ORANGE, 1.2, 4, steps=2)
    for ex in (-0.42, 0.42): v.line3d((x + ex, YEND - 1.6, 4.0), (x + ex, YEND - 1.6, hgt), dim(v.neon(P((x, YEND, 20))[0]), 0.95), 1.2, 5, steps=3)
    v.line3d((x - 0.25, YEND - 2.05, 8), (x + 0.25, YEND - 2.05, 8), PINK, 1.2, 4, steps=2)
for yy in range(-7, 70, 7):                                            # a candle on each pew's aisle end
    for sx in (-1, 1):
        x = sx * 3.25; v.line3d((x, yy + 1.6, 4.4), (x, yy + 1.6, 5.2), (230, 200, 180), 1.4, 2, steps=2, dimGlow=0.2)
        flame(x, yy + 1.6, 5.2, 1.1)
for cy in (4,):                                                        # a chandelier on its chain (the far two hid the window)
    zc = 27.0; RC = 5.0
    v.line3d((0, cy, zc + 1), (0, cy, HCOL + 1 + XW * 0.866), dim(RED, 0.6), 1, 3, steps=6)
    for k in range(3): v.line3d((0, cy, zc + 8), (RC * math.cos(k * 2.094), cy + RC * math.sin(k * 2.094), zc), dim(RED, 0.5), 0.8, 2, steps=4)
    v.tube([P((RC * math.cos(t), cy + RC * math.sin(t), zc)) for t in np.linspace(0, 2 * math.pi, 60)], ORANGE, 2.0, 7)
    v.tube([P((RC * 0.92 * math.cos(t), cy + RC * 0.92 * math.sin(t), zc - 0.5)) for t in np.linspace(0, 2 * math.pi, 60)], dim(RED, 0.7), 1.2, 4)
    for k in range(10):
        t = k / 10 * 2 * math.pi; flame(RC * math.cos(t), cy + RC * math.sin(t), zc + 0.3, 1.1)

# shafts of the window's light through the incense, onto the aisle
beams = Image.new('RGB', (WS, HS)); bd = ImageDraw.Draw(beams)
for k in range(5):
    xa = -WW + 1 + k * (2 * WW - 2) / 4
    q = [P((xa - 0.8, YEND, WB + 30)), P((xa + 0.8, YEND, WB + 30)), P((xa * 1.2 + 3, 30, 0)), P((xa * 1.2 - 3, 30, 0))]
    bd.polygon(q, fill=(170, 50, 40) if k % 2 else (150, 32, 56))
for sx, cy, col in SIDEWIN:
    q = [P((sx * XO, cy - 2.4, 18)), P((sx * XO, cy + 2.4, 18)), P((sx * (XO - 9), cy + 4.5, 0)), P((sx * (XO - 9), cy - 0.5, 0))]
    bd.polygon(q, fill=dim(col, 0.32))
ri = random.Random(41)
for k in range(70):                                                    # incense drifting in the light
    x = ri.uniform(-9, 9); y = ri.uniform(10, YEND - 15); z = ri.uniform(4, 30)
    q = P((x, y, z)); rr = v.px(ri.uniform(2.5, 6), (x, y, z))
    bd.ellipse([q[0] - rr * 1.6, q[1] - rr * 0.7, q[0] + rr * 1.6, q[1] + rr * 0.7], fill=(36, 10, 12))
out = v.render(halo=60)
out = ImageChops.add(out, beams.filter(ImageFilter.GaussianBlur(11 * S)))
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
TARGS = ('SANCTUM', 'UncialAntiqua-Regular.ttf', 130, 84, 'carved'); TKW = {'spacing': 10}
s, al, sh = g['title'](*TARGS, **TKW)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_SN.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('title', TARGS, TKW))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.2 + 0.8 * np.clip((xs_ - 1250) / 400, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'SN')
