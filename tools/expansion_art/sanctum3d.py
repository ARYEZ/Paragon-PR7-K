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

# ---- the columns, the arcades down each side, the ribs across ----
for y in COLS:
    for sx in (-1, 1):
        v.cyl(1, (sx * XW, y, 0), (sx * XW, y, HCOL), 1.3, n=12)
        v.box(1, sx * XW - 1.8, sx * XW + 1.8, y - 1.8, y + 1.8, 0, 1.2)           # its base
        v.box(1, sx * XW - 1.7, sx * XW + 1.7, y - 1.7, y + 1.7, HCOL, HCOL + 1.0)   # its capital
# ---- the pews, rows each side of the aisle ----
for yy in range(-14, 70, 7):
    for x0, x1 in ((-13.5, -3.0), (3.0, 13.5)):
        v.box(2, x0, x1, yy, yy + 2.6, 1.5, 2.2, fill=(34, 10, 14))              # the seat
        v.box(2, x0, x1, yy + 2.6, yy + 3.2, 0.0, 4.4, fill=(40, 12, 16))       # the back
        for xe in (x0, x1 - 0.5): v.box(2, xe, xe + 0.5, yy, yy + 3.2, 0, 3.0, fill=(46, 14, 18))
# ---- candle stands down the aisle and on the altar ----
STANDS = [(sx * 2.4, y) for y in (4, 18, 32, 46, 60) for sx in (-1, 1)]
for x, y in STANDS:
    v.rod(2, (x, y, 0), (x, y, 5.5), 0.14)
    v.boxAlong(2, (x - 0.8, y, 5.5), (x + 0.8, y, 5.5), 0.25, 0.2)
    for dx in (-0.7, 0, 0.7): v.cyl(2, (x + dx, y, 5.6), (x + dx, y, 6.6 + (0.4 if dx == 0 else 0)), 0.18, n=8, fill=(150, 120, 110))
v.box(2, -6, 6, YEND - 12, YEND - 8, 0, 4.0, fill=(30, 8, 12))                  # the altar
for dx in (-4.5, -1.5, 1.5, 4.5): v.cyl(2, (dx, YEND - 10, 4.0), (dx, YEND - 10, 6.0), 0.25, n=8, fill=(150, 120, 110))
v.render_faces(); ad, gd = v.ad, v.gd

# lights and lines after the solids: the window's glass, the arcades, the ribs, the flames
cells = [(210, 30, 80), (200, 26, 34), (214, 58, 30), (214, 58, 30), (210, 30, 80), (200, 26, 34), (200, 26, 34), (214, 58, 30), (210, 30, 80)]
cw = 2 * WW / 3; ch = (WT - 2 * WW * 0.866 - WB - 1.0) / 3
for idx, col in enumerate(cells):
    i, j = idx % 3, idx // 3
    x0 = -WW + i * cw; z0 = WB + 0.5 + j * ch
    q = [P((x0 + 0.25, YEND - 0.05, z0 + 0.25)), P((x0 + cw - 0.25, YEND - 0.05, z0 + 0.25)), P((x0 + cw - 0.25, YEND - 0.05, z0 + ch - 0.25)), P((x0 + 0.25, YEND - 0.05, z0 + ch - 0.25))]
    ad.polygon(q, fill=col); gd.polygon(q, fill=dim(col, 0.45))
zs = WT - 2 * WW * 0.866
top = [P((x, YEND - 0.05, z)) for x, z in pointed(0, WW, zs, zs)[2:-1]]
ad.polygon(top, fill=(70, 10, 26))
rc_ = (0, YEND - 0.05, zs + 5.0); rr = 4.0                             # the rose
rq = [P((rr * math.cos(t), YEND - 0.05, rc_[2] + rr * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 40)]
ad.polygon(rq, fill=(255, 120, 100)); gd.polygon(rq, fill=(190, 46, 40))
for k in range(8):
    t = k / 8 * 2 * math.pi
    ad.line([P((0, YEND - 0.06, rc_[2])), P((rr * math.cos(t), YEND - 0.06, rc_[2] + rr * math.sin(t)))], fill=(60, 8, 16), width=2 * S)
for k in range(8):
    t = (k + 0.5) / 8 * 2 * math.pi; q = P((rr * 0.6 * math.cos(t), YEND - 0.07, rc_[2] + rr * 0.6 * math.sin(t))); r2 = v.px(0.7, rc_)
    ad.ellipse([q[0] - r2, q[1] - r2, q[0] + r2, q[1] + r2], fill=(220, 40, 70))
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

# shafts of the window's light through the incense, onto the aisle
beams = Image.new('RGB', (WS, HS)); bd = ImageDraw.Draw(beams)
for k in range(5):
    xa = -WW + 1 + k * (2 * WW - 2) / 4
    q = [P((xa - 0.8, YEND, WB + 30)), P((xa + 0.8, YEND, WB + 30)), P((xa * 1.6 + 4, -10, 0)), P((xa * 1.6 - 4, -10, 0))]
    bd.polygon(q, fill=(170, 50, 40) if k % 2 else (150, 32, 56))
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
