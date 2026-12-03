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
y0 = -6.0 if MODE == 'tall' else 5.0
while y0 < CL:
    L = r.uniform(3.0, 5.0)
    for sx in (-1, 1):
        x_in = sx * CW; x_out = sx * (CW + 1.6)
        h = CH - r.uniform(0, 1.4)
        a, b = (x_in, y0, 0), (x_in, y0 + L - 0.2, 0)
        v.face(3, [(x_in, y0, 0), (x_in, y0 + L - 0.2, 0), (x_in, y0 + L - 0.2, h), (x_in, y0, h)] if sx < 0 else
               [(x_in, y0 + L - 0.2, 0), (x_in, y0, 0), (x_in, y0, h), (x_in, y0 + L - 0.2, h)], (-sx, 0, 0), detail=codeFace)
        v.face(3, [(x_in, y0, h), (x_in, y0 + L - 0.2, h), (x_out, y0 + L - 0.2, h), (x_out, y0, h)], (0, 0, 1))
        v.face(3, [(x_in, y0, 0), (x_out, y0, 0), (x_out, y0, h), (x_in, y0, h)], (0, -1, 0))
    y0 += L
for yb in np.arange(6.0, CL, 6.0):                              # beams overhead
    v.box(2, -CW - 1.6, CW + 1.6, yb, yb + 0.4, CH + 0.4, CH + 0.9)
# the door of light at the end
DY = CL
v.box(2, -CW - 1.6, -2.2, DY, DY + 0.5, 0, CH + 0.9); v.box(2, 2.2, CW + 1.6, DY, DY + 0.5, 0, CH + 0.9); v.box(2, -2.2, 2.2, DY, DY + 0.5, 4.8, CH + 0.9)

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
MY0 = 15.0                                                      # old monitors stacked in a gap on the right
MON = []
for k, (z0, z1, dy) in enumerate(((0.0, 1.5, 0.0), (1.5, 2.9, 0.15), (2.9, 4.2, -0.1))):
    for j in range(2):
        ya, yb_ = MY0 + j * 1.9 + dy, MY0 + j * 1.9 + 1.75 + dy
        v.box(4, CW - 1.5, CW - 0.05, ya, yb_, z0, z1 - 0.05)
        MON.append((ya, yb_, z0, z1 - 0.05))
for sx in (-1, 1):                                              # cable bundles along the floor at the racks' feet
    for k, off in enumerate((0.25, 0.55, 0.85)):
        for ys in np.arange(-6.0 if MODE == 'tall' else 5.0, CL, 4.0):
            x_ = sx * (CW - off) if not (sx > 0 and MY0 - 1 < ys < MY0 + 4) else sx * (CW - 1.5 - off)
            v.rod(4, (x_, ys, 0.12 + 0.05 * k), (x_, ys + 4.0, 0.12 + 0.05 * k), 0.1)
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

for ya, yb_, z0, z1 in MON:                                     # the monitors' screens, glowing with code
    q = [P((CW - 1.52, ya + 0.2, z0 + 0.2)), P((CW - 1.52, yb_ - 0.2, z0 + 0.2)), P((CW - 1.52, yb_ - 0.2, z1 - 0.2)), P((CW - 1.52, ya + 0.2, z1 - 0.2))]
    c = v.neon(q[0][0]); ad.polygon(q, fill=dim(c, 0.6)); gd.polygon(q, fill=dim(c, 0.7))
    rm_ = random.Random(int(ya * 10 + z0))
    for k in range(5):
        zz = z1 - 0.35 - k * (z1 - z0 - 0.5) / 5; L_ = rm_.uniform(0.3, 1.0)
        ad.line([P((CW - 1.53, ya + 0.3, zz)), P((CW - 1.53, ya + 0.3 + L_, zz))], fill=mix(c, WHITE, 0.4), width=max(1, S))
dfx = 0.9; dfp = lambda x, z: P((x, DY - 0.3, z))                  # someone waiting in the door's light, a silhouette
fig2 = [dfp(dfx - 0.35, 0), dfp(dfx - 0.42, 1.6), dfp(dfx - 0.3, 2.1), dfp(dfx - 0.12, 2.25), dfp(dfx - 0.14, 2.5), dfp(dfx, 2.65), dfp(dfx + 0.14, 2.5),
        dfp(dfx + 0.12, 2.25), dfp(dfx + 0.3, 2.1), dfp(dfx + 0.42, 1.6), dfp(dfx + 0.35, 0)]

rsp = random.Random(13); sp0 = np.array((1.6, 10.0, CH + 0.1))      # sparks dropping from a broken cable
for _ in range(45):
    vx, vy = rsp.uniform(-1.8, 1.8), rsp.uniform(-1.2, 1.2); T = rsp.uniform(0.12, 0.55)
    pts = [P(tuple(sp0 + np.array((vx * t, vy * t, -0.5 * 9.0 * t * t * 0.9)))) for t in np.linspace(0, T, 8)]
    c = mix((255, 80, 36), (255, 180, 150), rsp.random())
    gd.line(pts, fill=dim(c, 0.5), width=3 * S); ad.line(pts[-3:], fill=c, width=max(1, S))
e = P(tuple(sp0)); gd.ellipse([e[0] - 8 * S, e[1] - 8 * S, e[0] + 8 * S, e[1] + 8 * S], fill=(200, 70, 40))
ad.ellipse([e[0] - 2 * S, e[1] - 2 * S, e[0] + 2 * S, e[1] + 2 * S], fill=(255, 245, 230))

# ---- cables sagging between the beams ----
rc = random.Random(7)
for yb in np.arange(6.0, CL - 6, 6.0):
    for _ in range(3):
        x0_ = rc.uniform(-CW, CW); x1_ = x0_ + rc.uniform(-1.5, 1.5); sag = rc.uniform(0.6, 1.8)
        pts = [P((x0_ + (x1_ - x0_) * t, yb + 0.2 + 6 * t, CH + 0.4 - sag * 4 * t * (1 - t))) for t in np.linspace(0, 1, 24)]
        if v.depth((x0_, yb, CH)) < 1: continue
        c = v.neon(pts[12][0]); ad.line(pts, fill=(10, 2, 6), width=max(2, int(v.px(0.08, (x0_, yb + 3, CH)))))
        gd.line(pts, fill=dim(c, 0.2), width=3 * S); ad.line(pts, fill=dim(c, 0.45), width=max(1, S // 2 + 1))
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
for _ in range(6 if MODE == 'tall' else 9):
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
