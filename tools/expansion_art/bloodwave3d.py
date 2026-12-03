# BLOODWAVE's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (Florida, 1989, after midnight: a two-storey motel under a neon sign, palms, a long car
# parked out front, the moon low, VHS tracking slips rolling through it), now built in depth (neon3d.py): the motel
# solid, seen a little from the side, its doors and windows proud of the wall, a walkway with posts, a railing and
# stairs, the sign on its pole with its lettering laid on in perspective, palms, a boxy car, the wet lot mirroring it.
# Our own design: no game's characters, masks or places.
#
#   python3 -I tools/expansion_art/bloodwave3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (-4.0, 0.0, 1.6), (3.0, 30.0, 1.6)            # level: the walls stay upright
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 600, 550, 940)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 400, 2150, 470, hue0=0.55)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
r = random.Random(72)
HZ = int(v.hz * S)

# ---- the sky, the moon, a few stars ----
for y in range(HS):
    if y < HZ:
        t = (y / HZ) ** 1.7; ad.line([(0, y), (WS, y)], fill=mix((6, 0, 6), (110, 14, 50), t))
    else:
        t = min(1.0, (y - HZ) / (HS - HZ)); ad.line([(0, y), (WS, y)], fill=mix((34, 4, 18), (5, 0, 3), t ** 0.6))
moon = np.array((-16.0, 90.0, 50.0)); mc = P(moon); mr = v.px(4.0, moon)
hd.ellipse([mc[0] - mr * 4, mc[1] - mr * 4, mc[0] + mr * 4, mc[1] + mr * 4], fill=(90, 24, 40))
gd.ellipse([mc[0] - mr * 1.3, mc[1] - mr * 1.3, mc[0] + mr * 1.3, mc[1] + mr * 1.3], fill=(110, 26, 40))
for k in range(18):
    t = k / 17; rr = mr * (1 - 0.5 * t)
    ad.ellipse([mc[0] - rr, mc[1] - rr, mc[0] + rr, mc[1] + rr], fill=mix((220, 70, 90), (255, 175, 150), t))
rs = random.Random(3)
for _ in range(90 if MODE == 'tall' else 200):
    ad.point((rs.uniform(0, WS), rs.uniform(0, HZ * 0.6)), fill=dim(WHITE, rs.uniform(0.2, 0.5)))

# ---- the motel ----
X0, X1, YF, YB, FL, TOP = -10.0, 10.0, 18.0, 25.0, 3.3, 7.0
v.box(2, X0, X1, YF, YB, 0, TOP)                                     # the building
v.box(2, X0 - 0.4, X1 + 0.4, YF - 2.0, YB, TOP, TOP + 0.35)          # the roof, overhanging the walkway
NDOOR = 6; pitch = (X1 - X0) / NDOOR; WIN = []
for fl in range(2):
    z0 = fl * FL
    for k in range(NDOOR):
        xd = X0 + pitch * (k + 0.22)
        v.box(3, xd, xd + 0.95, YF - 0.08, YF, z0 + 0.02, z0 + 2.2)  # a door, proud of the wall
        lit = r.random() < 0.5
        v.box(3, xd + 1.35, xd + 2.25, YF - 0.06, YF, z0 + 1.1, z0 + 1.9,
              fill=(150, 60, 40) if lit else None)                     # its window, lit or dark
        WIN.append((xd, z0, fl, k, lit))
v.box(4, X0, X1, YF - 1.8, YF, FL - 0.25, FL)                          # the walkway
for k in range(NDOOR + 1):                                            # its posts, down to the ground and up to the roof
    xp = X0 + pitch * k
    v.box(4, xp - 0.12, xp + 0.12, YF - 1.75, YF - 1.55, 0, TOP)
v.box(4, X0, X1, YF - 1.78, YF - 1.62, FL + 0.95, FL + 1.05)           # the railing's top rail
for (a, b) in ((X1 + 0.1, X1 + 1.5),):                                 # the stairs at the right end, up to the walkway
    v.boxAlong(4, (X1 + 1.0, YF - 7.5, 0.1), (X1 + 1.0, YF - 1.8, FL - 0.1), 1.1, 0.25, up=(0, -0.5, 1))
v.box(4, X1 + 0.38, X1 + 0.5, YF - 7.5, YF - 7.3, 0, 1.0)
# ---- the sign on its pole ----
SX, SY = 2.0, 10.5
v.cyl(5, (SX, SY, 0), (SX, SY, 9.4), 0.18, n=10)
v.box(5, SX - 3.0, SX + 3.0, SY - 0.25, SY + 0.25, 9.4, 12.2)
# ---- palms ----
PALMS = [(-10.5, 13.0, 11.5, 1.4), (11.5, 12.5, 10.0, -1.2), (13.0, 15.0, 7.8, -0.6)]
if MODE == 'wide': PALMS += [(-16.0, 24.0, 10.0, 0.8), (18.0, 20.0, 10.5, -1.0)]
TOPS = []
for (px_, py_, ph, lean) in PALMS:
    prev = np.array((px_, py_, 0.0))
    for i in range(1, 13):
        t = i / 12; cur = np.array((px_ + lean * t ** 1.6, py_, ph * t))
        v.cyl(6, prev, cur, 0.28 - 0.12 * t, n=8, caps=False); prev = cur
    TOPS.append(prev)
# ---- the car: a long boxy coupe, parked side-on ----
CX0, CX1, CY = -5.2, 0.4, 9.0
v.box(7, CX0, CX1, CY - 0.9, CY + 0.9, 0.32, 0.86)                    # body
c0, c1 = CX0 + 1.5, CX1 - 1.6                                          # the cabin, its glass sloped
cab = lambda x, z, s: (x, CY + s * 0.8, z)
for s_ in (-1, 1):
    v.face(7, [cab(c0, 0.86, s_), cab(c1 + 0.4, 0.86, s_), cab(c1, 1.32, s_), cab(c0 + 0.5, 1.32, s_)], (0, s_, 0), fill=(26, 8, 14))
v.face(7, [cab(c0 + 0.5, 1.32, -1), cab(c1, 1.32, -1), cab(c1, 1.32, 1), cab(c0 + 0.5, 1.32, 1)], (0, 0, 1))
v.face(7, [cab(c1 + 0.4, 0.86, -1), cab(c1 + 0.4, 0.86, 1), cab(c1, 1.32, 1), cab(c1, 1.32, -1)], (1, 0, 0.4), fill=(30, 10, 18))
v.face(7, [cab(c0, 0.86, 1), cab(c0, 0.86, -1), cab(c0 + 0.5, 1.32, -1), cab(c0 + 0.5, 1.32, 1)], (-1, 0, 0.6), fill=(30, 10, 18))
WHEELS = [CX0 + 1.05, CX1 - 1.05]
for wx in WHEELS:
    v.cyl(8, (wx, CY - 0.95, 0.34), (wx, CY - 0.75, 0.34), 0.34, n=16)
mask = v.render_faces(); ad, gd = v.ad, v.gd

# ---- door numbers, the windows' glow, the railing's balusters ----
fnt = lambda size: ImageFont.truetype(os.path.join(FONTS, 'Michroma-Regular.ttf'), max(6, int(size)))
for (xd, z0, fl, k, lit) in WIN:
    q = P((xd + 0.48, YF - 0.09, z0 + 1.9)); sz = v.px(0.22, (xd, YF, z0))
    ad.text(q, f'{fl + 1}{k + 1}', font=fnt(sz), fill=dim(WHITE, 0.55), anchor='mm')
    if lit:
        wq = [P((xd + 1.35, YF - 0.07, z0 + 1.1)), P((xd + 2.25, YF - 0.07, z0 + 1.1)), P((xd + 2.25, YF - 0.07, z0 + 1.9)), P((xd + 1.35, YF - 0.07, z0 + 1.9))]
        gd.polygon(wq, fill=(150, 60, 40))
for xb in np.arange(X0 + 0.25, X1, 0.42):
    v.line3d((xb, YF - 1.7, FL), (xb, YF - 1.7, FL + 0.95), dim(ORANGE, 0.45), 0.8, 2.5, steps=2, dimGlow=0.35)
v.line3d((X0, YF - 1.7, FL + 1.0), (X1, YF - 1.7, FL + 1.0), dim(ORANGE, 0.8), 1.2, 5, steps=30)
for xx in np.arange(X0 + 0.4, X1, 1.6):                               # a neon strip under the walkway
    pass
v.line3d((X0, YF - 1.85, FL - 0.3), (X1, YF - 1.85, FL - 0.3), dim(PINK, 0.8), 1.2, 6, steps=30)
v.line3d((X0, YF - 2.05, TOP - 0.05), (X1, YF - 2.05, TOP - 0.05), PINK, 1.6, 8, steps=30)
# pools of light under the walkway, on the doorsteps
for k in range(NDOOR):
    c = P((X0 + pitch * (k + 0.5), YF - 0.9, 0.0)); rr = v.px(1.4, (0, YF - 0.9, 0))
    hd.ellipse([c[0] - rr, c[1] - rr * 0.3, c[0] + rr, c[1] + rr * 0.3], fill=(60, 22, 24))

# ---- the sign's face: MOTEL and VACANCY laid on in perspective, and its arrow ----
def onQuad(img, quad, glowDim=0.6):
    w_, h_ = img.size
    xs = [p[0] for p in quad]; ys = [p[1] for p in quad]
    bx0, by0, bx1, by1 = int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1
    # PIL's QUAD maps the output box's corners (UL, LL, LR, UR) from the source: invert by solving per pixel
    A = []; B = []
    src_ = [(0, 0), (0, h_), (w_, h_), (w_, 0)]
    for (X, Y), (u, vv) in zip([quad[0], quad[3], quad[2], quad[1]], src_):
        A.append([X, Y, 1, 0, 0, 0, -u * X, -u * Y]); B.append(u)
        A.append([0, 0, 0, X, Y, 1, -vv * X, -vv * Y]); B.append(vv)
    coef = np.linalg.solve(np.array(A, float), np.array(B, float))
    warped = img.transform((WS, HS), Image.PERSPECTIVE, tuple(coef), Image.BICUBIC)
    return warped
SF = (SY - 0.26)
quad = [P((SX - 2.85, SF, 12.05)), P((SX + 2.85, SF, 12.05)), P((SX + 2.85, SF, 9.55)), P((SX - 2.85, SF, 9.55))]
face = Image.new('RGB', (1200, 520)); fd = ImageDraw.Draw(face)
fd.rectangle([14, 14, 1186, 506], outline=mix(ORANGE, RED, 0.45), width=14)
fd.text((600, 210), 'MOTEL', font=ImageFont.truetype(os.path.join(FONTS, 'Monoton-Regular.ttf'), 250), fill=(255, 225, 220), anchor='mm')
fd.text((600, 430), 'VACANCY', font=ImageFont.truetype(os.path.join(FONTS, 'Michroma-Regular.ttf'), 92), fill=mix(ORANGE, RED, 0.3), anchor='mm')
faceG = Image.new('RGB', (1200, 520)); fgd = ImageDraw.Draw(faceG)
fgd.rectangle([14, 14, 1186, 506], outline=dim(mix(ORANGE, RED, 0.5), 0.6), width=30)
fgd.text((600, 210), 'MOTEL', font=ImageFont.truetype(os.path.join(FONTS, 'Monoton-Regular.ttf'), 250), fill=PINK, anchor='mm')
fgd.text((600, 430), 'VACANCY', font=ImageFont.truetype(os.path.join(FONTS, 'Michroma-Regular.ttf'), 92), fill=dim(mix(ORANGE, RED, 0.4), 0.6), anchor='mm')
v.art = ImageChops.add(v.art, onQuad(face, quad)); v.glow = ImageChops.add(v.glow, onQuad(faceG, quad))
v.ad, v.gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); ad, gd = v.ad, v.gd
arrow = [(-2.4, 8.5), (0.6, 8.5), (0.6, 8.85), (1.6, 8.05), (0.6, 7.25), (0.6, 7.6), (-2.4, 7.6)]
ap = [P((SX + ax, SY - 0.3, az)) for ax, az in arrow]
v.tube(ap + [ap[0]], PINK, 2.2, 10)
hd.ellipse([quad[0][0] - 60 * S, quad[0][1] - 40 * S, quad[2][0] + 60 * S, quad[2][1] + 60 * S], fill=(100, 30, 40))

# ---- palm fronds, drooping in 3D ----
rf = random.Random(11)
for ti, top in enumerate(TOPS):
    for k in range(11):
        a = 2 * math.pi * k / 11 + rf.uniform(-0.2, 0.2); L = rf.uniform(2.6, 3.8)
        pts = []
        for t in np.linspace(0, 1, 14):
            pts.append(top + np.array((L * t * math.cos(a), L * t * math.sin(a) * 0.8, 0.9 * t - 2.2 * t * t)))
        q = [P(p) for p in pts]
        v.tube(q, dim(v.neon(q[-1][0]), 0.85), 1.6, 6, dimGlow=0.55)
        for j in range(2, 13, 2):                                       # its leaflets
            p = pts[j]; d = pts[j + 1] - pts[j - 1]; side = np.cross(d, (0, 0, 1.0)); side /= np.linalg.norm(side) + 1e-9
            for sg in (-1, 1):
                e = p + side * sg * 0.45 * (1 - j / 14) + np.array((0, 0, -0.35))
                v.tube([P(p), P(e)], dim(v.neon(P(p)[0]), 0.55), 0.8, 3, dimGlow=0.35)
    v.tube([P(top + np.array((0, 0, -0.1)))], RED, 1, 1)

# ---- the car's lights, chrome line and wheels ----
cn = v.neon(P((CX1, CY, 0.6))[0])
v.line3d((CX0, CY - 0.92, 0.62), (CX1, CY - 0.92, 0.62), mix(PINK, WHITE, 0.3), 1.4, 7, steps=20)
tl = P((CX0 + 0.05, CY - 0.6, 0.7)); tr_ = v.px(0.12, (CX0, CY, 0.7))
gd.rectangle([tl[0] - tr_ * 2, tl[1] - tr_, tl[0] + tr_ * 2, tl[1] + tr_], fill=(255, 40, 40)); ad.rectangle([tl[0] - tr_, tl[1] - tr_ * 0.4, tl[0] + tr_, tl[1] + tr_ * 0.4], fill=(255, 140, 130))
hl = P((CX1 - 0.02, CY - 0.6, 0.66)); hr = v.px(0.13, (CX1, CY, 0.66))
gd.ellipse([hl[0] - hr * 2.5, hl[1] - hr * 1.5, hl[0] + hr * 2.5, hl[1] + hr * 1.5], fill=(220, 120, 90)); ad.ellipse([hl[0] - hr, hl[1] - hr * 0.6, hl[0] + hr, hl[1] + hr * 0.6], fill=(255, 225, 205))
hd.polygon([hl, P((CX1 + 9, CY - 3, 0)), P((CX1 + 9, CY + 2, 0))], fill=(70, 30, 26))
for wx in WHEELS:
    pts = [P((wx + 0.34 * math.cos(a), CY - 0.96, 0.34 + 0.34 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 30)]
    v.tube(pts, RED, 1.4, 6)

# ---- the lot: parking lines, wet ----
for k in range(-4, 9):
    xl = X0 + 2.0 * k
    v.line3d((xl, YF - 2.4, 0.01), (xl, YF - 7.0, 0.01), dim(ORANGE, 0.45), 1.0, 4, steps=6, dimGlow=0.4)
v.line3d((X0 - 8, YF - 2.4, 0.01), (X1 + 8, YF - 2.4, 0.01), dim(ORANGE, 0.3), 0.8, 3, steps=10, dimGlow=0.3)
out = v.render(halo=90)

# the wet lot mirrors the motel, the sign and the moon, rippling
oa = np.asarray(out, np.float32); refl = np.zeros_like(oa)
baseY = int(P((0, YF - 1.5, 0))[1])                                    # the mirror line: the motel's foot
rows = np.arange(baseY + 1, HS); dy = rows - baseY
srcR = np.clip(baseY - dy, 0, HS - 1)
shift = (np.sin(dy / (2.6 * S) + 0.7 * np.sin(dy / (13.0 * S))) * (1.0 + dy / (35.0 * S)) * S).astype(int)
xsI = np.arange(WS)
for i, rr_ in enumerate(rows):
    refl[rr_] = oa[srcR[i], np.clip(xsI + shift[i], 0, WS - 1)]
fade = np.clip(1 - dy / (380.0 * S), 0, 1) ** 1.4
k_ = np.zeros((HS, WS), np.float32); k_[baseY + 1:] = fade[:, None] * 0.28
oa = oa + refl * k_[..., None]
# VHS: thin bands where the picture slips, a colour fringe, tracking noise at the foot
rv = random.Random(72)
signY = (min(p[1] for p in quad) - 10 * S, max(p[1] for p in quad) + 10 * S)
for k in range(6):
    y = rv.randint(int(HS * 0.15), HS - 60 * S)
    while signY[0] < y < signY[1]: y = rv.randint(int(HS * 0.15), HS - 60 * S)
    h = rv.randint(3 * S, 10 * S); dx = rv.randint(8 * S, 30 * S)
    oa[y:y + h] = np.roll(oa[y:y + h], dx, axis=1); oa[y:y + max(1, S)] = oa[y:y + max(1, S)] * 0.5 + np.array((60, 25, 45)) * 0.5
oa[..., 0] = np.maximum(oa[..., 0], np.roll(oa[..., 0], 2 * S, axis=1) * 0.6)
ny = HS - int(26 * S)
noise = np.random.default_rng(5).random((int(18 * S), WS)) ** 6 * 140
oa[ny:ny + noise.shape[0]] += noise[..., None] * np.array((1.0, 0.6, 0.75))
out = Image.fromarray(np.clip(oa, 0, 255).astype(np.uint8))
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('Bloodwave', 'KaushanScript-Regular.ttf', 170, 90, 'tube')
s = np.maximum(s, np.roll(s, 9, axis=1) * np.array([0.9, 0.2, 0.4]))
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_BW.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.5 + 0.5 * np.clip((xs - 500) / 1000, 0, 1))
    w['finish'](sa, (S_, A_, SH_ * 0), 'BW')
