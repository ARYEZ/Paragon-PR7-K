# PANGEA's pictures in 3D (1.65.0, MAESTRO renamed; the owner's theme: a lost world of giants scored as a heroic
# adventure with its moments of quiet wonder). Built in depth (neon3d.py), seen from low in a valley at dusk: a volcano
# smoking far behind under a vast sun, long-necked giants wading through the valley, winged creatures crossing the sky,
# giant ferns and palms framing it all, THE GRID as the valley floor. Our own design: nothing from any film (no gate,
# logo, vehicle or creature of its design).
#
#   python3 -I tools/expansion_art/pangea3d.py <fonts folder> <out folder> [tall|wide]
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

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
mix, dim, WHITE = g['mix'], g['dim'], g['WHITE']
PINK, RED, ORANGE, GRIDC = g['PINK'], g['RED'], g['ORANGE'], g['GRIDC']

CAM, TARGET = (0.0, -30.0, 6.0), (0.0, 100.0, 14.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 640, 550, 760)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 470, 2130, 330, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
hz = v.hz * S
R = random.Random(65)

# ---- the dusk sky: red at the horizon, black above; a vast sun low behind the volcano ----
for y in range(HS):
    t = max(0.0, min(1.0, (hz - y) / max(1, hz)))
    ad.line([(0, y), (WS, y)], fill=mix((150, 30, 26), (10, 1, 6), t ** 0.6) if y < hz else (10, 2, 6))
sq = P((60, 3000, 700)); sr = v.px(560, (0, 3000, 0))
hd.ellipse([sq[0] - sr * 1.9, sq[1] - sr * 1.9, sq[0] + sr * 1.9, sq[1] + sr * 1.9], fill=(130, 28, 18))
ad.ellipse([sq[0] - sr, sq[1] - sr, sq[0] + sr, sq[1] + sr], fill=(220, 60, 36))
gd.ellipse([sq[0] - sr, sq[1] - sr, sq[0] + sr, sq[1] + sr], fill=(70, 12, 6))
for k in range(5):                                                   # thin cloud bands across the sun
    y = sq[1] - sr * 0.35 + k * sr * 0.2
    ad.line([(sq[0] - sr * 1.4, y), (sq[0] + sr * 1.4, y + sr * 0.05)], fill=mix((40, 6, 10), (150, 30, 26), 0.2 + 0.12 * k), width=int(sr * 0.045))

# ---- the volcano far behind, a glowing crater and lava, smoke rising ----
VY = 620
cone = [(-560, VY, 0), (-280, VY, 120), (-110, VY, 225), (-46, VY, 246), (40, VY, 246), (105, VY, 222),
        (300, VY, 112), (600, VY, 0)]
ridge = [P(p) for p in cone]
ad.polygon(ridge, fill=(34, 5, 10)); gd.polygon(ridge, fill=(0, 0, 0)); v.tube(ridge, dim(PINK, 0.55), 1.2, 5)
rim = [(-46, VY - 1, 246), (-30, VY - 1, 252), (-12, VY - 1, 244), (6, VY - 1, 254), (24, VY - 1, 245), (40, VY - 1, 246)]
v.tube([P(p) for p in rim], mix(ORANGE, WHITE, 0.4), 2.2, 14)            # the crater's glowing lip
for pts in (((-26, 248), (-44, 205), (-38, 160), (-62, 112), (-70, 60)), ((14, 250), (30, 200), (22, 150), (48, 96)),
            ((32, 246), (64, 196), (92, 150))):                          # lava running down its side
    v.tube([P((x, VY - 2, z)) for x, z in pts], mix(ORANGE, WHITE, 0.12), 1.6, 8)
smoke = Image.new('L', (WS, HS)); sd = ImageDraw.Draw(smoke)
for k in range(12):
    c = P((-6 - k * 22 - 4 * k * k, VY, 270 + k * 52)); rr = v.px(34 + k * 20, (0, VY, 0))
    sd.ellipse([c[0] - rr, c[1] - rr * 0.75, c[0] + rr, c[1] + rr * 0.75], fill=170 - k * 11)
smoke = smoke.filter(ImageFilter.GaussianBlur(10 * S))
sm_ = np.asarray(smoke, np.float32)[..., None] / 255.0
art = np.asarray(v.art, np.float32)
lit = np.linspace(1.0, 0.35, HS, dtype=np.float32)[:, None, None]       # lit from below by the crater
art = art * (1 - 0.9 * sm_) + np.array((105, 34, 34), np.float32) * lit * 0.9 * sm_
v.art = Image.fromarray(np.clip(art, 0, 255).astype(np.uint8)); v.ad = ImageDraw.Draw(v.art); ad = v.ad

# ---- far hills either side, layered ----
for side in (-1, 1):
    for k, (y, h, c) in enumerate(((600, 90, (24, 4, 9)), (380, 60, (18, 3, 7)))):
        pts = [(side * 140, y, 0)]
        for i in range(9):
            pts.append((side * (140 + i * 70), y, h * (0.6 + 0.4 * math.sin(i * 1.3 + k)) * (1 - i / 12)))
        pts.append((side * 900, y, 0))
        q = [P(p) for p in pts]
        ad.polygon(q, fill=c); gd.polygon(q, fill=(0, 0, 0)); v.tube(q[1:-1], dim(RED, 0.45 - 0.1 * k), 1.0, 4)

# ---- THE GRID: the valley floor ----
for k in range(-60, 61):
    v.line3d((k * 6.0, -24.0, 0), (k * 6.0, 900, 0), dim(GRIDC, 0.45), 0.8, 3, steps=40, dimGlow=0.35)
yy = -24.0
while yy < 900:
    v.line3d((-400, yy, 0), (400, yy, 0), dim(GRIDC, 0.45), 0.8, 3, steps=30, dimGlow=0.35); yy += 3.0 * (1 + max(0.0, yy) / 25)

# ---- a river winding to us across the grid, glowing ----
river = [(10 * math.sin(y_ / 34.0) - 4 + y_ * 0.02, y_, 0.03) for y_ in np.linspace(-2, 520, 120)]
for w_, col, wd in ((1.0, dim(ORANGE, 0.5), 3.0), (0.4, mix(ORANGE, WHITE, 0.3), 1.2)):
    v.tube([P(p) for p in river], col, wd, 10)

# ---- the giants: long-necked, wading through the valley (2D silhouettes placed in depth) ----
GIANT = [(-4.6, -0.9), (-3.4, -1.25), (-2.4, -1.55), (-1.0, -1.95), (0.6, -1.9), (1.2, -1.75), (1.65, -2.6), (1.95, -3.45),
         (2.25, -3.9), (2.65, -3.98), (2.95, -3.82), (2.65, -3.66), (2.2, -3.35), (1.85, -2.5), (1.6, -1.55), (1.35, -1.15),
         (1.3, -0.4), (1.32, 0.0), (0.8, 0.0), (0.82, -0.4), (0.8, -0.85), (-0.4, -0.9), (-0.7, -0.8), (-0.72, -0.4),
         (-0.7, 0.0), (-1.25, 0.0), (-1.3, -0.4), (-1.45, -0.95), (-2.2, -1.05), (-3.4, -0.98)]
def smooth(pts, n=4):
    out_ = []; L = len(pts)
    for a in range(L):
        p0, p1, p2, p3 = (np.array(pts[(a + d) % L]) for d in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, n, endpoint=False):
            out_.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out_
def giant(x, y, size, flip, col):
    foot = P((x, y, 0)); m = v.px(size, (x, y, 0))
    pts = [(foot[0] + flip * m * px, foot[1] + m * py) for px, py in smooth(GIANT)]
    ad.polygon(pts, fill=(12, 2, 6)); gd.polygon(pts, fill=(0, 0, 0))
    v.tube(pts + [pts[0]], col, 1.4, 6)
    eye = (foot[0] + flip * m * 2.38, foot[1] - m * 3.86)
    gd.ellipse([eye[0] - 3 * S, eye[1] - 3 * S, eye[0] + 3 * S, eye[1] + 3 * S], fill=mix(ORANGE, WHITE, 0.4))
giant(70, 210, 6.5, -1, dim(ORANGE, 0.7))
giant(44, 140, 7.5, -1, dim(mix(PINK, ORANGE, 0.45), 0.9))
giant(-44, 95, 9.0, 1, mix(PINK, WHITE, 0.25))

# ---- winged creatures crossing the sky ----
for bx, by, s_ in ((-0.12, 0.33, 1.6), (0.06, 0.29, 1.2), (0.2, 0.36, 1.0), (0.32, 0.25, 0.8), (-0.26, 0.27, 0.9), (0.4, 0.4, 1.3)):
    c0 = (v.CX + WS * bx * (0.5 if MODE == 'tall' else 0.18), HS * by); k_ = s_ * 18 * S
    wing = [(c0[0] - 3.2 * k_, c0[1] - 0.6 * k_), (c0[0] - 1.2 * k_, c0[1] - 0.2 * k_), (c0[0], c0[1] + 0.3 * k_),
            (c0[0] + 1.2 * k_, c0[1] - 0.2 * k_), (c0[0] + 3.2 * k_, c0[1] - 0.6 * k_), (c0[0] + 1.0 * k_, c0[1] + 0.5 * k_),
            (c0[0], c0[1] + 0.8 * k_), (c0[0] - 1.0 * k_, c0[1] + 0.5 * k_)]
    ad.polygon(wing, fill=(10, 1, 4)); gd.line(wing + [wing[0]], fill=dim(RED, 0.6), width=max(1, int(1.2 * S)))
    ad.line([(c0[0], c0[1] + 0.3 * k_), (c0[0] + 1.3 * k_, c0[1] - 0.5 * k_)], fill=(10, 1, 4), width=max(2, int(0.35 * k_)))   # the crested head

# ---- foreground: giant ferns and palms framing the valley (silhouettes with neon edges) ----
def frond(base, angle, length, leaves, col, droop=0.35):
    spine = []
    for i in range(16):
        t = i / 15
        a = angle - droop * t * t
        spine.append((base[0] + math.cos(a) * length * t, base[1] - math.sin(a) * length * t))
    ad.line(spine, fill=(8, 1, 4), width=max(2, int(length * 0.02)))
    v.tube(spine, dim(col, 0.8), 1.0, 4)
    for i in range(2, 16):
        t = i / 15; p = spine[i]; a = angle - droop * t * t
        lw = length * 0.22 * math.sin(math.pi * t) * leaves
        for sgn in (-1, 1):
            q = (p[0] + math.cos(a + sgn * 1.2) * lw, p[1] - math.sin(a + sgn * 1.2) * lw)
            ad.line([p, q], fill=(8, 1, 4), width=max(2, int(length * 0.012)))
            gd.line([p, q], fill=dim(col, 0.35), width=max(1, int(S)))
def palm(x, ground, height, col):
    top = (x + height * 0.12, ground - height)
    trunk = [(x + (top[0] - x) * t + math.sin(t * 3) * height * 0.02, ground + (top[1] - ground) * t) for t in np.linspace(0, 1, 12)]
    ad.line(trunk, fill=(8, 1, 4), width=int(height * 0.035)); v.tube(trunk, dim(col, 0.6), 1.0, 4)
    for k in range(7):
        frond(top, math.radians(20 + k * 23), height * 0.42, 0.9, col, droop=0.9)
if MODE == 'tall':
    for k in range(7):
        frond((WS * (0.02 + 0.035 * k), HS * 1.01), math.radians(78 - k * 8), HS * (0.42 - 0.025 * k), 1.0, PINK)
        frond((WS * (0.98 - 0.035 * k), HS * 1.01), math.radians(102 + k * 8), HS * (0.4 - 0.025 * k), 1.0, ORANGE)
else:
    for k in range(5):
        frond((WS * (0.72 + 0.03 * k), HS * 1.01), math.radians(68 - k * 8), HS * 0.6, 1.0, PINK)
        frond((WS * (0.995 - 0.03 * k), HS * 1.01), math.radians(112 + k * 8), HS * 0.55, 1.0, ORANGE)

out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('PANGEA', 'EricaOne-Regular.ttf', 150, 96, 'carved', spacing=10)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_PA.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'PA')
