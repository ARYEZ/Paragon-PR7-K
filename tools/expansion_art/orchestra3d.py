# ORCHESTRA's pictures in 3D (1.78.0, the owner's ask: PR7-O folded into PR7-K as one orchestral bank). Built in depth
# (neon3d.py), seen from the hall a little above the stalls: a concert stage with a neon acoustic shell arching behind it,
# a pipe organ's pipes on the back wall, tiered risers in arcs with chairs and lit music stands, timpani on the top tier,
# a harp and double basses standing as silhouettes, the conductor's podium in front with a lit score, spotlights from
# above, THE GRID as the hall floor. Our own design: no real hall, orchestra or product.
#
#   python3 -I tools/expansion_art/orchestra3d.py <fonts folder> <out folder> [tall|wide]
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

# The stage's centre (the podium) at (0, 30, 0); the camera in the stalls, a little raised.
CAM, TARGET = (0.0, 2.0, 15.0), (0.0, 44.0, 6.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 760, 550, 730)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 560, 2130, 300, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
R = random.Random(78)
CY = 34.0   # the arcs' centre: the conductor's place

# ---- the hall in the dark: a faint red glow over the stage ----
for y in range(HS):
    t = y / HS
    ad.line([(0, y), (WS, y)], fill=mix((6, 1, 4), (40, 6, 12), max(0.0, 1 - abs(t - 0.42) * 2.4) ** 1.5))

# ---- the back wall: a pipe organ, pipes rising in a fan, their mouths lit ----
WALLY = 62.0
for i in range(-26, 27):
    x = i * 1.15
    h = 16 + 9 * math.cos(i / 26 * math.pi / 2) ** 2 + (2.5 if i % 2 == 0 else 0)
    w = 0.42 if abs(i) % 3 else 0.55
    v.box('organ', x - w, x + w, WALLY, WALLY + 0.8, 7.0, 7.0 + h, fill=(14, 3, 7))
v.box('organ', -32, 32, WALLY + 0.8, WALLY + 2, 0, 7.0, fill=(10, 2, 5))
v.render_faces(); ad, gd = v.ad, v.gd
for i in range(-26, 27):
    mouth = P((i * 1.15, WALLY - 0.05, 8.6))
    gd.ellipse([mouth[0] - 2 * S, mouth[1] - 1.2 * S, mouth[0] + 2 * S, mouth[1] + 1.2 * S], fill=dim(ORANGE, 0.55))

# ---- the acoustic shell: arches of light over the stage, nested towards the back ----
for k in range(6):
    depth = WALLY - 3 - k * 4.0
    rad = 31 - k * 2.2
    top = 30 - k * 2.4
    pts = [P((rad * math.cos(a), depth, top * math.sin(a))) for a in np.linspace(0.04, math.pi - 0.04, 60)]
    v.tube(pts, dim(mix(RED, ORANGE, k / 5), 0.85 - 0.08 * k), 2.0 - 0.15 * k, 8, dimGlow=0.5)

# ---- spotlights from above: soft cones onto the stage ----
beams = Image.new('L', (WS, HS)); bd = ImageDraw.Draw(beams)
for bx, by in ((-14, 44), (0, 40), (14, 44), (-7, 50), (7, 50)):
    a = P((bx * 0.4, CY + 6, 40)); b0 = P((bx - 4.5, by, 0.6)); b1 = P((bx + 4.5, by, 0.6))
    bd.polygon([a, b0, b1], fill=38)
beams = beams.filter(ImageFilter.GaussianBlur(14 * S))
bm = np.asarray(beams, np.float32)[..., None] / 255.0
art = np.asarray(v.art, np.float32) + np.array((255, 150, 120), np.float32) * bm
v.art = Image.fromarray(np.clip(art, 0, 255).astype(np.uint8)); v.ad = ImageDraw.Draw(v.art); ad = v.ad

# ---- the stage: a curved platform and three risers in arcs round the podium ----
def arc(r, z, a0=0.1, a1=math.pi - 0.1, n=70):
    return [(r * math.cos(a), CY + r * math.sin(a) * 0.9, z) for a in np.linspace(a0, a1, n)]
front = [(x, CY - 2.0 + 0.0 * x, 1.2) for x in np.linspace(-30, 30, 2)]
stage = [P((-31, CY - 3.0, 1.2)), P((31, CY - 3.0, 1.2)), P((31, WALLY, 1.2)), P((-31, WALLY, 1.2))]
ad.polygon(stage, fill=(16, 3, 7)); gd.polygon(stage, fill=(0, 0, 0))
v.tube([P((-31, CY - 3.0, 1.2)), P((31, CY - 3.0, 1.2))], mix(PINK, WHITE, 0.2), 2.2, 12)   # the stage's front edge
for k, (r, z) in enumerate(((10.0, 1.8), (15.5, 2.6), (21.0, 3.4))):
    edge = [P(p) for p in arc(r, z)]
    shelf = edge + [P(p) for p in reversed(arc(r + 5.5, z))]
    ad.polygon(shelf, fill=(20 + 4 * k, 4, 9))
    v.tube(edge, dim(mix(PINK, ORANGE, k / 2), 0.85), 1.4, 7)

# ---- chairs and music stands in arcs (the first tier and the stage floor), each stand's sheet lit ----
sheets = []
def stand(x, y, z):
    v.rod('stands', (x, y, z), (x, y, z + 1.3), 0.05, fill=(8, 2, 5))
    sheets.append((x, y, z))
def sheetOf(x, y, z):
    sheet = [P((x - 0.42, y - 0.12, z + 1.3)), P((x + 0.42, y - 0.12, z + 1.3)), P((x + 0.42, y + 0.15, z + 1.85)), P((x - 0.42, y + 0.15, z + 1.85))]
    ad.polygon(sheet, fill=(255, 200, 170)); gd.polygon(sheet, fill=dim(mix(ORANGE, WHITE, 0.5), 0.5))
def chair(x, y, z):
    v.box('chairs', x - 0.3, x + 0.3, y + 0.4, y + 1.0, z, z + 0.65, fill=(12, 2, 6))
    v.box('chairs', x - 0.3, x + 0.3, y + 0.9, y + 1.0, z + 0.65, z + 1.4, fill=(12, 2, 6))
for r, z, n in ((6.0, 1.2, 9), (12.5, 1.8, 13), (18.0, 2.6, 17)):
    for a in np.linspace(0.32, math.pi - 0.32, n):
        x, y = r * math.cos(a), CY + r * math.sin(a) * 0.9
        chair(x, y, z); stand(x - 0.2 * math.cos(a), y - 1.2, z)

# ---- timpani on the top tier ----
for x in (-6.5, -3.2, 3.2, 6.5):
    y = CY + 22.5
    v.cyl('timpani', (x, y, 3.4), (x, y, 4.6), 1.15, n=18, fill=(26, 6, 10))
    rim = [P((x + 1.15 * math.cos(a), y + 1.15 * math.sin(a), 4.62)) for a in np.linspace(0, 2 * math.pi, 40)]
    v.tube(rim, mix(ORANGE, WHITE, 0.25), 1.3, 8)

v.render_faces(); ad, gd = v.ad, v.gd
for x, y, z in sheets:
    sheetOf(x, y, z)

# ---- a harp (right) and double basses (left) standing as silhouettes ----
def silhouette(pts, col):
    ad.polygon(pts, fill=(10, 2, 5)); gd.polygon(pts, fill=(0, 0, 0)); v.tube(pts + [pts[0]], col, 1.4, 6)
hb = P((15.5, CY + 8, 1.2)); hh = v.px(5.6, (15.5, CY + 8, 0))
harp = [(hb[0] - 0.15 * hh, hb[1]), (hb[0] + 0.12 * hh, hb[1]), (hb[0] + 0.05 * hh, hb[1] - 0.95 * hh),
        (hb[0] - 0.25 * hh, hb[1] - 1.02 * hh), (hb[0] - 0.55 * hh, hb[1] - 0.86 * hh), (hb[0] - 0.5 * hh, hb[1] - 0.8 * hh),
        (hb[0] - 0.12 * hh, hb[1] - 0.12 * hh)]
silhouette(harp, mix(ORANGE, WHITE, 0.15))
for k in range(9):   # its strings
    t = 0.12 + k * 0.08
    top = (hb[0] - 0.5 * hh + t * hh * 0.5, hb[1] - 0.84 * hh - t * hh * 0.1)
    gd.line([top, (hb[0] - 0.12 * hh + t * 0.08 * hh, hb[1] - 0.12 * hh - t * 0.4 * hh)], fill=dim(ORANGE, 0.5), width=max(1, int(S)))
BASS = [(0, 0), (-0.18, -0.08), (-0.28, -0.3), (-0.22, -0.42), (-0.28, -0.52), (-0.2, -0.66), (-0.06, -0.7), (-0.05, -1.0),
        (0.05, -1.0), (0.06, -0.7), (0.2, -0.66), (0.28, -0.52), (0.22, -0.42), (0.28, -0.3), (0.18, -0.08)]
for bx, by in ((-17.0, CY + 9.5), (-19.5, CY + 12.5), (-14.5, CY + 13.5)):
    b0 = P((bx, by, 1.8 if by > CY + 11 else 1.2)); m = v.px(4.6, (bx, by, 0))
    silhouette([(b0[0] + m * px, b0[1] + m * py) for px, py in BASS], dim(PINK, 0.85))

# ---- the conductor's podium in front, a lit score and a baton ----
v2 = None
pod = [P((-1.4, CY - 1.6, 1.2)), P((1.4, CY - 1.6, 1.2)), P((1.4, CY - 1.6, 2.0)), P((-1.4, CY - 1.6, 2.0))]
ad.polygon(pod, fill=(22, 5, 9)); v.tube(pod + [pod[0]], mix(PINK, WHITE, 0.3), 1.4, 8)
score = [P((-0.9, CY - 0.6, 3.1)), P((0.9, CY - 0.6, 3.1)), P((0.9, CY - 0.2, 3.7)), P((-0.9, CY - 0.2, 3.7))]
ad.polygon(score, fill=(255, 225, 200)); gd.polygon(score, fill=mix(ORANGE, WHITE, 0.6))
v.line3d((0.3, CY - 1.0, 3.9), (2.2, CY + 0.6, 6.6), mix(WHITE, ORANGE, 0.2), 1.0, 8, steps=8)   # the baton, raised

# ---- floating staff lines and notes rising from the stage into the shell ----
for k in range(5):
    y0 = CY + 30
    pts = [P((x, y0, 14 + k * 0.9 + 2.5 * math.sin(x / 6))) for x in np.linspace(-24, 24, 60)]
    v.tube(pts, dim(mix(PINK, ORANGE, k / 4), 0.35), 0.7, 4)
for x, k in ((-17, 2), (-9, 0), (-2, 3), (6, 1), (13, 4), (20, 2)):
    c = P((x, CY + 30, 14 + k * 0.9 + 2.5 * math.sin(x / 6)))
    r_ = v.px(0.55, (x, CY + 30, 0))
    gd.ellipse([c[0] - r_ * 1.3, c[1] - r_, c[0] + r_ * 1.3, c[1] + r_], fill=mix(ORANGE, WHITE, 0.3))
    gd.line([(c[0] + r_ * 1.2, c[1]), (c[0] + r_ * 1.2, c[1] - r_ * 5)], fill=mix(ORANGE, WHITE, 0.3), width=max(1, int(1.2 * S)))

# ---- THE GRID: the hall floor ----
for k in range(-50, 51):
    v.line3d((k * 2.5, 4.0, 0), (k * 2.5, CY - 3.2, 0), dim(GRIDC, 0.45), 0.8, 3, steps=20, dimGlow=0.35)
yy = 4.5
while yy < CY - 3.2:
    v.line3d((-130, yy, 0), (130, yy, 0), dim(GRIDC, 0.45), 0.8, 3, steps=30, dimGlow=0.35); yy += 1.6 * (1 + max(0.0, yy - 4) / 18)

out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('ORCHESTRA', 'Cormorant%5Bwght%5D.ttf', 132, 96, 'metal', spacing=12, variation=[700])
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_OR.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'OR')
