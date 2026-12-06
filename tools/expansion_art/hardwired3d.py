# HARDWIRED's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the corridor as approved (falling code in the family's colours, a door of white light at the end of the grid, a
# lone figure in a long coat walking to it, the terminal's title), now built in depth (neon3d.py): walls of racks
# with code running down their faces, cables sagging between the beams overhead, a glossy floor carrying the door's
# light, the figure solid and rim-lit. Our own design: no film's imagery (no green, no mirrored kana).
#
#   python3 -I tools/expansion_art/hardwired3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -7.0, 2.3), (0.0, 50.0, 3.2)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 760, 550, 760)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 580, 2300, 330, hue0=0.55)
S, WS, HS, hz = v.S, v.WS, v.HS, v.hz
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
r = random.Random(41)
hzS = int(hz * S)
GLYPHS = '0123456789ABCDEF<>=+*#:;|/\\'
FONTCACHE = {}
def font(px):
    px = max(6, int(px))
    if px not in FONTCACHE: FONTCACHE[px] = ImageFont.truetype(FONTS + '/ShareTechMono-Regular.ttf', px)
    return FONTCACHE[px]

# ---- behind everything: black, falling code far off (as before) ----
for y in range(HS):
    ad.line([(0, y), (WS, y)], fill=mix((14, 0, 4), (2, 0, 1), min(1, abs(y - hzS) / max(1, hzS))))
for depth_, size, gap, bright in ((2, 14, 20, 0.3), (1, 20, 30, 0.5)):
    f = font(size * S)
    for col in range(-1, WS // (gap * S) + 1):
        x = col * gap * S + r.randint(-4, 4) * S; length = r.randint(6, 26); head = r.randint(-200, HS // S) * S
        for k in range(length):
            y = head - k * size * S
            if y < -size * S or y > hzS: continue
            t = k / length; c = mix(WHITE, PINK, 0.15) if k == 0 else dim(hue(x / WS), bright * (1 - t) ** 1.3)
            ad.text((x, y), r.choice(GLYPHS), font=f, fill=c)

# ---- the floor: the grid, glossy ----
for k in range(-60, 61):
    a, b = (k * 1.5, -8, 0), (k * 1.5, 400, 0)
    ad.line([P(a), P(b)], fill=dim(GRIDC, 0.7), width=max(1, S)); gd.line([P(a), P(b)], fill=dim(GRIDC, 0.2), width=3 * S)
for k in range(-4, 160):
    a, b = (-90, k * 1.5, 0), (90, k * 1.5, 0)
    if v.depth(a) > 1: ad.line([P(a), P(b)], fill=dim(GRIDC, 0.65), width=max(1, S)); gd.line([P(a), P(b)], fill=dim(GRIDC, 0.18), width=3 * S)

# ---- the corridor: racks either side with code running down their faces ----
CW, CH, CL = 4.2, 6.0, 64.0                                     # half its width, its height, its length
def codeFace(view, fc, rd, rgd, nc):
    """Columns of code falling down a rack's face, sized by its distance."""
    p0, p1, p2, p3 = [np.asarray(p, float) for p in fc['pts']]
    rr = random.Random(int(abs(p0[1]) * 37 + abs(p0[0]) * 11))
    for k in range(9):                                           # a row of status lights near the top, blinking
        u = 0.08 + 0.84 * k / 8; pos = (p3 + (p2 - p3) * u) * 0.94 + (p0 + (p1 - p0) * u) * 0.06
        q = view.proj(pos); lr = max(1.0, view.px(0.05, pos))
        if lr > 2.5 * S: continue
        if rr.random() < 0.55:
            c_ = rr.choice(((255, 60, 90), (255, 140, 60), (255, 220, 200)))
            rd.ellipse([q[0] - lr, q[1] - lr, q[0] + lr, q[1] + lr], fill=c_ + (255,)); rgd.ellipse([q[0] - 3 * lr, q[1] - 3 * lr, q[0] + 3 * lr, q[1] + 3 * lr], fill=dim(c_, 0.5))
    cols = 5
    for c in range(cols):
        u = (c + 0.5) / cols; bot = p0 + (p1 - p0) * u; top = p3 + (p2 - p3) * u
        size = view.px(0.42, (bot + top) / 2)
        if size < 3 or (MODE != 'tall' and size > 34 * S): continue
        fnt = font(size); n = int(np.linalg.norm(top - bot) / 0.45); head = rr.randint(0, n + 6); L = rr.randint(4, 14)
        for k in range(n):
            pos = bot + (top - bot) * (1 - (k + 0.5) / n)
            dist = head - k
            if dist < 0 or dist > L: continue
            q = view.proj(pos); t = dist / L
            col = (255, 240, 235) if dist == 0 else dim(view.neon(q[0]), 0.9 * (1 - t) ** 1.2)
            rd.text((q[0] - size * 0.3, q[1] - size * 0.5), rr.choice(GLYPHS), font=fnt, fill=col + (255,))
            if dist == 0: rgd.ellipse([q[0] - size * 0.3, q[1] - size * 0.3, q[0] + size * 0.3, q[1] + size * 0.3], fill=dim(nc, 0.35))
# ---- far off in the void: dim wireframe structures, built of light ----
def wire(pts, edges, c, k=0.32):
    for a, b in edges:
        A, B = P(pts[a]), P(pts[b])
        ad.line([A, B], fill=dim(c, k), width=max(1, S)); gd.line([A, B], fill=dim(c, k * 0.5), width=3 * S)
rw = random.Random(7)
for x0, y0, kind, hgt in ((-120, 210, 0, 40), (-55, 260, 1, 55), (60, 240, 0, 34), (130, 200, 1, 46), (-200, 230, 1, 38), (210, 260, 0, 50), (-300, 250, 0, 44), (-420, 270, 1, 60)):
    if MODE == 'tall' and abs(x0) > 160: continue
    c = v.neon(P((x0, y0, 0))[0]); w_ = hgt * 0.35
    if kind == 0:                                                  # a tower: a box, ringed every few storeys
        bs = [(x0 - w_, y0 - w_), (x0 + w_, y0 - w_), (x0 + w_, y0 + w_), (x0 - w_, y0 + w_)]
        pts = [(bx, by, 0) for bx, by in bs] + [(bx, by, hgt) for bx, by in bs]
        wire(pts, [(0, 4), (1, 5), (2, 6), (3, 7), (4, 5), (5, 6), (6, 7), (7, 4)], c)
        for k in range(1, 6):
            z = hgt * k / 6; wire([(bx, by, z) for bx, by in bs], [(0, 1), (1, 2), (2, 3), (3, 0)], c, 0.18)
    else:                                                          # a pyramid of light
        bs = [(x0 - w_ * 1.4, y0 - w_ * 1.4), (x0 + w_ * 1.4, y0 - w_ * 1.4), (x0 + w_ * 1.4, y0 + w_ * 1.4), (x0 - w_ * 1.4, y0 + w_ * 1.4)]
        pts = [(bx, by, 0) for bx, by in bs] + [(x0, y0, hgt)]
        wire(pts, [(0, 1), (1, 2), (2, 3), (3, 0), (0, 4), (1, 4), (2, 4), (3, 4)], c)
        for k in range(1, 4):
            f = k / 4; wire([(x0 + (bx - x0) * (1 - f), y0 + (by - y0) * (1 - f), hgt * f) for bx, by in bs], [(0, 1), (1, 2), (2, 3), (3, 0)], c, 0.16)

# ---- the path: a faint line of light on the grid from the figure's feet to the door ----
def pathAt(t):                                                     # the trail behind the figure, then on to the door
    y = -4.0 + (64.0 + 4.0) * t
    x = -1.0 if y < 3.2 else -1.0 + (y - 3.2) / (64.0 - 3.2)
    return (x, y, 0.01)
for k in range(120):
    t0, t1 = k / 120, (k + 1) / 120
    a, b = pathAt(t0), pathAt(t1)
    near = max(0.0, 1 - a[1] / 30)
    cc = dim((255, 150, 160), 0.425)
    ad.line([P(a), P(b)], fill=cc, width=max(1, int(S * (1 + 3 * near)))); gd.line([P(a), P(b)], fill=dim(cc, 0.55), width=int(S * (3 + 12 * near)))

# ---- cyberspace: code falling all around, column by column, far to near ----
rcz = random.Random(19); COLS = []
for _ in range(260 if MODE == 'tall' else 520):
    COLS.append((rcz.uniform(-70, 70) if MODE == 'tall' else rcz.uniform(-160, 70), rcz.uniform(3, 110), rcz.uniform(6, 16), rcz.randint(5, 22), rcz.random()))
for _ in range(170 if MODE == 'tall' else 260):                  # tall columns, raining from high in the sky
    COLS.append((rcz.uniform(-90, 90) if MODE == 'tall' else rcz.uniform(-200, 90), rcz.uniform(40, 130), rcz.uniform(30, 95), rcz.randint(25, 70), rcz.random()))
for _ in range(40 if MODE == 'tall' else 60):                    # nearer columns, falling round the figure
    COLS.append((rcz.choice((-1, 1)) * rcz.uniform(2.5, 14), rcz.uniform(4, 22), rcz.uniform(5, 9), rcz.randint(6, 14), rcz.random()))
COLS.sort(key=lambda c: -c[1])
for x, y, ztop, L, ph in COLS:
    if abs(x) < 3.2 and y > 30: continue                           # keep the way to the door clear
    size = v.px(0.55, (x, y, ztop / 2))
    if size < 3 or size > (48 if MODE == 'tall' else 24) * S: continue
    fnt = font(size); head = ztop * (0.2 + 0.8 * ph); step = 0.6
    rg_ = random.Random(int(x * 100 + y * 10))
    for k in range(L):
        z = head + k * step
        if z > ztop + 6 or z < 0.2: continue
        q = P((x, y, z)); t = k / L
        col = (255, 240, 235) if k == 0 else dim(v.neon(q[0]), 0.85 * (1 - t) ** 1.2)
        ch = rg_.choice(GLYPHS)
        ad.text((q[0] - size * 0.3, q[1] - size * 0.5), ch, font=fnt, fill=col)
        if y < 40 and z < 5:                                       # its reflection in the glossy floor
            qr = P((x, y, -z)); ad.text((qr[0] - size * 0.3, qr[1] - size * 0.5), ch, font=fnt, fill=dim(col, 0.18 * (1 - z / 5)))
        if k == 0: gd.ellipse([q[0] - size * 0.4, q[1] - size * 0.4, q[0] + size * 0.4, q[1] + size * 0.4], fill=dim(v.neon(q[0]), 0.45))
# code landing on the grid near the figure: a bright glyph and its ripples
rl = random.Random(23)
for _ in range(14 if MODE == 'tall' else 18):
    lx = rl.choice((-1, 1)) * rl.uniform(1.6, 9 if MODE == 'tall' else 14); ly = rl.uniform(4.5, 22)
    if MODE == 'wide' and lx > 0: lx = -lx * 1.2 + rl.uniform(-2, 6)
    c = v.neon(P((lx, ly, 0))[0])
    for ri, rr in enumerate((0.35, 0.8, 1.35)):
        ring = [P((lx + rr * math.cos(a_), ly + rr * 0.9 * math.sin(a_), 0.01)) for a_ in np.linspace(0, 2 * math.pi, 40)]
        ad.line(ring, fill=dim(c, 0.75 - 0.22 * ri), width=max(1, S)); gd.line(ring, fill=dim(c, 0.4 - 0.1 * ri), width=4 * S)
    q = P((lx, ly, 0.15)); sz = v.px(0.55, (lx, ly, 0.2))
    ad.text((q[0] - sz * 0.3, q[1] - sz * 0.7), rl.choice(GLYPHS), font=font(sz), fill=(255, 235, 230))
    gd.ellipse([q[0] - sz * 0.4, q[1] - sz * 0.2, q[0] + sz * 0.4, q[1] + sz * 0.2], fill=dim(c, 0.35))
# the door of light at the end
DY = CL
v.box(2, -2.5, -2.2, DY, DY + 0.3, 0, 5.1); v.box(2, 2.2, 2.5, DY, DY + 0.3, 0, 5.1); v.box(2, -2.5, 2.5, DY, DY + 0.3, 4.8, 5.1)   # just a thin frame round the door

# ---- the figure in the long coat, back to us, walking to the door ----
FX, FY = -1.0, 3.2
def coat(group):
    """A long coat flaring towards its hem, split at the back."""
    rings = [(0.25, 0.62, 0.42), (1.0, 0.48, 0.32), (1.7, 0.42, 0.28), (2.2, 0.46, 0.27)]   # (z, half width, half depth)
    for (z0, w0, d0), (z1, w1, d1) in zip(rings, rings[1:]):
        B = [(FX - w0, FY - d0, z0), (FX + w0, FY - d0, z0), (FX + w0, FY + d0, z0), (FX - w0, FY + d0, z0)]
        T = [(FX - w1, FY - d1, z1), (FX + w1, FY - d1, z1), (FX + w1, FY + d1, z1), (FX - w1, FY + d1, z1)]
        for i in range(4):
            j = (i + 1) % 4; e1 = np.subtract(B[j], B[i]); e2 = np.subtract(T[i], B[i]); n = np.cross(e1, e2)
            v.face(group, [B[i], B[j], T[j], T[i]], tuple(n))
    v.face(group, [(FX - 0.46, FY - 0.27, 2.2), (FX + 0.46, FY - 0.27, 2.2), (FX + 0.46, FY + 0.27, 2.2), (FX - 0.46, FY + 0.27, 2.2)], (0, 0, 1))
dq = [P((-2.2, DY + 0.1, 0)), P((2.2, DY + 0.1, 0)), P((2.2, DY + 0.1, 4.8)), P((-2.2, DY + 0.1, 4.8))]
ad.polygon(dq, fill=(255, 240, 232)); gd.polygon(dq, fill=(255, 255, 255))
dqr = [P((-2.2, DY + 0.1, 0)), P((2.2, DY + 0.1, 0)), P((2.2, DY + 0.1, -4.8)), P((-2.2, DY + 0.1, -4.8))]   # its reflection
ad.polygon(dqr, fill=(120, 70, 74)); gd.polygon(dqr, fill=(110, 60, 70))
coat(6)
for sx, st in ((-1, 0.18), (1, -0.18)):                         # legs in stride
    v.boxAlong(6, (FX + sx * 0.18, FY + st, 0.0), (FX + sx * 0.16, FY, 0.6), 0.2, 0.22, up=(0, 1, 0))
v.boxAlong(6, (FX, FY, 2.2), (FX, FY + 0.02, 2.36), 0.14, 0.14, up=(0, 1, 0))   # the neck
v.sphere(6, (FX, FY + 0.02, 2.52), 0.19)
for sx in (-1, 1): v.boxAlong(6, (FX + sx * 0.46, FY, 2.1), (FX + sx * 0.55, FY + 0.05, 1.25), 0.16, 0.16, up=(0, 1, 0))   # arms down
mask = v.render_faces()
ad, gd = v.ad, v.gd

# ---- the door's light: its face, its glow, its streak down the floor ----
dc = P((0, DY, 2.4)); dr = v.px(7.0, (0, DY, 2.4))
hd.ellipse([dc[0] - dr, dc[1] - dr * 1.3, dc[0] + dr, dc[1] + dr * 1.3], fill=(255, 190, 170))
streak = Image.new('RGB', (WS, HS)); std = ImageDraw.Draw(streak)
for k in range(40):
    t = k / 39; yy = DY - t * (DY + 6); w_ = 1.4 * (1 - 0.6 * t)
    q = [P((-w_, yy, 0.01)), P((w_, yy, 0.01)), P((w_, yy - 1.6, 0.01)), P((-w_, yy - 1.6, 0.01))]
    std.polygon(q, fill=dim((255, 170, 160), 0.35 * (1 - t) ** 1.5))
streak = streak.filter(ImageFilter.GaussianBlur(4 * S))
v.art = ImageChops.add(v.art, streak); v.glow = ImageChops.add(v.glow, streak.point(lambda q: q // 2))
ad, gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); v.ad, v.gd = ad, gd

dfx = 0.9; dfp = lambda x, z: P((x, DY - 0.3, z))                  # someone waiting in the door's light, a silhouette
fig2 = [dfp(dfx - 0.35, 0), dfp(dfx - 0.42, 1.6), dfp(dfx - 0.3, 2.1), dfp(dfx - 0.12, 2.25), dfp(dfx - 0.14, 2.5), dfp(dfx, 2.65), dfp(dfx + 0.14, 2.5),
        dfp(dfx + 0.12, 2.25), dfp(dfx + 0.3, 2.1), dfp(dfx + 0.42, 1.6), dfp(dfx + 0.35, 0)]

# the coat's rim, lit by the door
rim = [P((FX - 0.46, FY + 0.28, 2.2)), P((FX - 0.48, FY + 0.33, 1.0)), P((FX - 0.62, FY + 0.43, 0.25))]
rim2 = [P((FX + 0.46, FY + 0.28, 2.2)), P((FX + 0.48, FY + 0.33, 1.0)), P((FX + 0.62, FY + 0.43, 0.25))]
for rr_ in (rim, rim2):
    ad.line(rr_, fill=(255, 210, 200), width=max(1, S)); gd.line(rr_, fill=(220, 90, 110), width=5 * S)
hc = P((FX, FY + 0.02, 2.52)); hr = v.px(0.2, (FX, FY, 2.52))
ad.arc([hc[0] - hr, hc[1] - hr, hc[0] + hr, hc[1] + hr], 200, 340, fill=(255, 210, 200), width=max(1, S))
fb = [P((FX - 0.8, FY, 0)), P((FX + 0.8, FY, 2.8))]                  # keep the door's glow off the figure: a dark shape before the light
box_ = (int(min(fb[0][0], fb[1][0])), int(min(fb[0][1], fb[1][1])), int(max(fb[0][0], fb[1][0])), int(max(fb[0][1], fb[1][1])))
figM = Image.new('L', (WS, HS)); figM.paste(mask.crop(box_), box_[:2])
v.halo.paste((0, 0, 0), (0, 0), figM.filter(ImageFilter.GaussianBlur(2 * S)))
gl = v.glow; v.glow = Image.composite(Image.new('RGB', (WS, HS)), gl, figM.filter(ImageFilter.MinFilter(5)))
for rr_ in (rim, rim2):                                            # the rims again, on top
    gd_ = ImageDraw.Draw(v.glow); gd_.line(rr_, fill=(220, 90, 110), width=5 * S)
out = v.render(halo=90)
ImageDraw.Draw(out).polygon(fig2, fill=(24, 6, 10))                 # the figure in the doorway, dark against the light
rgl = random.Random(66); oa = np.asarray(out).copy()               # the signal glitching: a few bands knocked sideways
for _ in range(2 if MODE == 'tall' else 3):
    y = rgl.randint(int(HS * 0.35), int(HS * 0.95)); h = rgl.randint(2, 9) * S; sh_ = rgl.randint(-40, 40) * S
    band = oa[y:y + h].copy(); band = np.roll(band, sh_, axis=1)
    band[..., 0] = np.minimum(255, band[..., 0].astype(int) + 30); oa[y:y + h] = band
out = Image.fromarray(oa)
scene = out.resize((v.W, v.H), Image.LANCZOS)

# ---- the title, as before: a terminal's, with its cursor ----
g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('HARDWIRED_', 'VT323-Regular.ttf', 190, 120, 'terminal', spacing=2, shadeExtra=0.3)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_HW.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    w['finish'](np.asarray(scene, np.float32), w['wideTitle'](('drawn', (s, al), {})), 'HW')
