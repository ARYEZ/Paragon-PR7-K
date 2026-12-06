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
    v = View(g, 2840, 570, 2, CAM, TARGET, 330, 2150, 400, hue0=0.55)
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
        if not (fl == 0 and k == 2): v.box(3, xd, xd + 0.95, YF - 0.08, YF, z0 + 0.02, z0 + 2.2)  # a door, proud of the wall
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
# ---- the pool, its diving board and loungers, in front of the motel's left half ----
PX0, PX1, PY0, PY1 = -9.5, -4.0, 10.6, 14.2
v.box(4, PX1 - 0.3, PX1 + 1.6, PY1 - 0.9, PY1 - 0.5, 0.0, 0.42)                    # the board's stand
v.boxAlong(4, (PX1 + 1.4, PY1 - 0.7, 0.45), (PX1 - 1.2, PY1 - 0.7, 0.45), 0.5, 0.08)  # the diving board
for k in range(3):                                                                   # loungers, backs up
    lx = -2.6 + k * 1.1
    v.boxAlong(4, (lx, 12.8, 0.32), (lx, 11.0, 0.32), 0.65, 0.08)
    v.boxAlong(4, (lx, 12.8, 0.32), (lx, 13.4, 0.95), 0.65, 0.08)
    v.box(4, lx - 0.3, lx + 0.3, 11.1, 11.2, 0, 0.3); v.box(4, lx - 0.3, lx + 0.3, 12.6, 12.7, 0, 0.3)
# ---- a vending machine and an ice machine under the stairs ----
MACH = [(10.55, 11.45, 15.0, 15.7, 1.85, 'COLD'), (10.55, 11.45, 13.9, 14.7, 1.2, 'ICE')]
for (m0, m1, y0_, y1_, mh, _) in MACH:
    v.box(4, m0, m1, y0_, y1_, 0, mh)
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
monoF = ImageFont.truetype(os.path.join(FONTS, 'Monoton-Regular.ttf'), 250); micF = ImageFont.truetype(os.path.join(FONTS, 'Michroma-Regular.ttf'), 92)
faceG = Image.new('RGB', (1200, 520)); fgd = ImageDraw.Draw(faceG)
fgd.rectangle([14, 14, 1186, 506], outline=dim(mix(ORANGE, RED, 0.5), 0.6), width=30)
xw = 600 - monoF.getlength('MOTEL') / 2
for ch in 'MOTEL':                                         # the T buzzing, half dead
    lit = 0.22 if ch == 'T' else 1.0
    fd.text((xw, 210), ch, font=monoF, fill=dim((255, 225, 220), lit), anchor='lm')
    fgd.text((xw, 210), ch, font=monoF, fill=dim(PINK, lit * (0.3 if ch == 'T' else 1)), anchor='lm')
    xw += monoF.getlength(ch)
fd.text((660, 430), 'VACANCY', font=micF, fill=mix(ORANGE, RED, 0.3), anchor='mm')
fgd.text((660, 430), 'VACANCY', font=micF, fill=dim(mix(ORANGE, RED, 0.4), 0.6), anchor='mm')
fd.text((205, 430), 'NO', font=micF, fill=dim(PINK, 0.55), anchor='mm')                        # NO, flickering on
fgd.text((205, 430), 'NO', font=micF, fill=dim(PINK, 0.3), anchor='mm')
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

# ---- the lot: parking lines, wet ----
for k in range(3, 12):
    xl = X0 + 2.0 * k
    v.line3d((xl, YF - 2.4, 0.01), (xl, YF - 7.0, 0.01), dim(ORANGE, 0.45), 1.0, 4, steps=6, dimGlow=0.4)
v.line3d((-3.6, YF - 2.4, 0.01), (X1 + 8, YF - 2.4, 0.01), dim(ORANGE, 0.3), 0.8, 3, steps=10, dimGlow=0.3)
# the pool's water, glowing, its edge, its ladder
pq = [P((PX0, PY0, 0.02)), P((PX1, PY0, 0.02)), P((PX1, PY1, 0.02)), P((PX0, PY1, 0.02))]
water = Image.new('RGB', (WS, HS)); wd = ImageDraw.Draw(water)
wd.polygon(pq, fill=(120, 18, 52))
for k in range(14):                                                        # caustics: wavering bright lines
    yy = PY0 + 0.25 + k * (PY1 - PY0 - 0.5) / 13
    pts = [P((x_, yy + 0.08 * math.sin(x_ * 3.1 + k), 0.02)) for x_ in np.linspace(PX0 + 0.2, PX1 - 0.2, 30)]
    wd.line(pts, fill=(220, 70, 110), width=max(1, S))
pm = Image.new('L', (WS, HS)); ImageDraw.Draw(pm).polygon(pq, fill=255)
v.art.paste(water.filter(ImageFilter.GaussianBlur(S)), (0, 0), pm)
v.glow = ImageChops.add(v.glow, water.point(lambda q: q // 2)); v.ad, v.gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); ad, gd = v.ad, v.gd
hd.polygon(pq, fill=(90, 20, 50))
v.tube(pq + [pq[0]], mix(PINK, WHITE, 0.2), 1.6, 7)
for dx in (0.0, 0.45):
    lx = PX1 - 1.0 + dx
    v.tube([P((lx, PY0 - 0.05, 0.0)), P((lx, PY0 - 0.05, 0.8)), P((lx, PY0 + 0.3, 0.95)), P((lx, PY0 + 0.4, 0.0))], dim(WHITE, 0.7), 1.0, 4)
# the open door: red light inside, spilling out across the floor
xo = X0 + pitch * (2 + 0.22)
dq = [P((xo, YF, 0.02)), P((xo + 0.95, YF, 0.02)), P((xo + 0.95, YF, 2.2)), P((xo, YF, 2.2))]
ad.polygon(dq, fill=(200, 34, 40)); gd.polygon(dq, fill=(255, 40, 40))
ad.polygon([P((xo + 0.1, YF, 0.02)), P((xo + 0.4, YF, 0.02)), P((xo + 0.4, YF, 1.7)), P((xo + 0.1, YF, 1.7))], fill=(110, 12, 20))   # a shape inside
spill = [P((xo, YF, 0.01)), P((xo + 0.95, YF, 0.01)), P((xo + 2.2, YF - 3.2, 0.01)), P((xo - 1.0, YF - 3.2, 0.01))]
sp = Image.new('RGB', (WS, HS)); ImageDraw.Draw(sp).polygon(spill, fill=(120, 18, 24))
v.art = ImageChops.add(v.art, sp.filter(ImageFilter.GaussianBlur(4 * S))); v.ad = ImageDraw.Draw(v.art); ad = v.ad
hd.polygon(spill, fill=(110, 20, 26))
# the machines' lit fronts
for (m0, m1, y0_, y1_, mh, label) in MACH:
    fq = [P((m0 + 0.08, y0_ - 0.01, 0.35)), P((m1 - 0.08, y0_ - 0.01, 0.35)), P((m1 - 0.08, y0_ - 0.01, mh - 0.1)), P((m0 + 0.08, y0_ - 0.01, mh - 0.1))]
    col = (230, 70, 90) if label == 'COLD' else (230, 110, 120)
    ad.polygon(fq, fill=dim(col, 0.75)); gd.polygon(fq, fill=col)
    if label == 'COLD':
        for j in range(4):
            zz = 0.55 + j * 0.3; ad.line([P((m0 + 0.15, y0_ - 0.02, zz)), P((m1 - 0.4, y0_ - 0.02, zz))], fill=(60, 8, 18), width=max(1, S))
    c_ = P(((m0 + m1) / 2, y0_ - 0.02, mh - 0.3)); ad.text(c_, label, font=fnt(v.px(0.16, (m0, y0_, 1))), fill=(255, 235, 230), anchor='mm')
    fl_ = P(((m0 + m1) / 2, y0_ - 1.2, 0)); rr = v.px(1.2, (m0, y0_ - 1.2, 0))
    hd.ellipse([fl_[0] - rr, fl_[1] - rr * 0.3, fl_[0] + rr, fl_[1] + rr * 0.3], fill=(80, 20, 30))

# ---- the man leaning on the car, lighting a cigarette ----
# traced from a free Pexels photo (9531398, "Man Leaning on Car Lighting Up a Cigarette", Pexels licence: free to
# change and use; cut out by rembg's u2net_human_seg, kept as bloodwave_9531398.png, the photo's light and its mask):
# dark, the photo's light as a neon rim, standing behind the car so it hides his legs; our own figure.
from PIL import ImageOps
ph = Image.open(os.path.join(HERE, 'bloodwave_9531398.png')); lum0, msk0 = ph.split()
CCf = np.array((-3.0, 6.0)); dvf = np.array((0.5, -0.87)); dvf /= np.linalg.norm(dvf); evf = np.array((-dvf[1], dvf[0]))
FIG = np.array((*(CCf + 1.9 * dvf + 1.25 * evf), 1.82)); FIGH = 1.45                               # where his head's top is; the photo's height in metres
k = v.px(FIGH, FIG) / ph.size[1]
fw, fh = max(2, int(ph.size[0] * k)), max(2, int(ph.size[1] * k))
top_ = P(FIG); ox, oy = int(top_[0] - fw * 0.45), int(top_[1])
lum = np.asarray(lum0.resize((fw, fh), Image.LANCZOS), np.float32) / 255; lum = np.clip(lum / max(1e-3, np.percentile(lum, 99)), 0, 1)
m = msk0.resize((fw, fh), Image.LANCZOS).point(lambda q: 255 if q > 110 else 0).filter(ImageFilter.GaussianBlur(0.6 * S))
M = np.asarray(m, np.float32) / 255
cols = np.array([v.neon(ox + x) for x in range(fw)], np.float32)[None, :, :]
inner = np.asarray(m.filter(ImageFilter.MinFilter(int(4 * S) | 1)), np.float32) / 255
rim = np.clip((lum - 0.3) / 0.7, 0, 1) ** 1.6 * (0.5 + 0.5 * (1 - inner))
body = np.array((6, 1, 4), np.float32) + cols * rim[..., None] * 1.1 + lum[..., None] * np.array((10, 3, 6), np.float32)
outl = np.clip(np.asarray(m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3)), np.float32) / 255 * 3, 0, 1)
body = body + (cols * 0.6 + 90) * outl[..., None] * 0.8
figImg = Image.fromarray(np.clip(body, 0, 255).astype(np.uint8))
v.art.paste(figImg, (ox, oy), m); v.glow.paste(Image.new('RGB', (fw, fh)), (ox, oy), m)
og = Image.fromarray(np.clip(cols * outl[..., None], 0, 255).astype(np.uint8).repeat(1, 0) if False else np.clip(np.broadcast_to(cols, (fh, fw, 3)) * outl[..., None] * 0.6, 0, 255).astype(np.uint8))
v.glow = ImageChops.add(v.glow, Image.new('RGB', (WS, HS)))
v.glow.paste(og, (ox, oy), Image.fromarray((outl * 255).astype(np.uint8)))
v.ad, v.gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); ad, gd = v.ad, v.gd
FIGMASK = Image.new('L', (WS, HS)); FIGMASK.paste(m, (ox, oy))
cig = (ox + 251 / ph.size[0] * fw, oy + 280 / ph.size[1] * fh); cr = max(2, fw * 0.02)
gd.ellipse([cig[0] - cr * 6, cig[1] - cr * 6, cig[0] + cr * 6, cig[1] + cr * 6], fill=(230, 90, 50))
ad.ellipse([cig[0] - cr, cig[1] - cr, cig[0] + cr, cig[1] + cr], fill=(255, 210, 160))
smoke = Image.new('RGB', (WS, HS)); smd = ImageDraw.Draw(smoke); rsm = random.Random(4)
sx_, sy_ = cig
for i in range(40):
    t = i / 39; sx_ += rsm.uniform(-2, 3) * S + math.sin(t * 7) * 2 * S; sy_ -= 6 * S
    rr = (2 + 10 * t) * S; smd.ellipse([sx_ - rr, sy_ - rr, sx_ + rr, sy_ + rr], fill=dim((150, 90, 110), 0.25 * (1 - t)))
v.art = ImageChops.add(v.art, smoke.filter(ImageFilter.GaussianBlur(4 * S))); v.ad = ImageDraw.Draw(v.art); ad = v.ad

# ---- the car: a low wedge sports coupe, parked at an angle, its nose towards us (a generic '80s shape) ----
CC = np.array((-3.0, 6.0)); dvec = np.array((0.5, -0.87)); dvec /= np.linalg.norm(dvec); evec = np.array((-dvec[1], dvec[0]))
def Wc(u, w, z): xy = CC + u * dvec + w * evec; return (xy[0], xy[1], z)
D3, E3 = np.array((dvec[0], dvec[1], 0)), np.array((evec[0], evec[1], 0))
L2 = 2.75
# the profile along its length (u, z), nose to tail: a wedge nose, a raked windshield, a fastback
PROF = [(L2, 0.24), (L2 + 0.05, 0.5), (L2 - 0.15, 0.6), (0.7, 0.8), (-0.35, 1.13), (-1.15, 1.15), (-2.45, 0.9), (-L2, 0.88), (-L2 - 0.02, 0.3), (-L2 + 0.2, 0.22)]
HW = lambda u: 0.93 if u < 1.6 else 0.93 - 0.12 * (u - 1.6) / (L2 - 1.6)          # narrower at the nose
GLASS = {3, 5}                                                                      # windshield and rear glass strips
for sg in (-1, 1):
    pts = [np.array(Wc(u, sg * HW(u), z)) for u, z in PROF]
    v.face(7, pts if sg < 0 else pts[::-1], E3 * sg)
for i in range(len(PROF)):
    (u0, z0), (u1, z1) = PROF[i], PROF[(i + 1) % len(PROF)]
    q = [np.array(Wc(u0, -HW(u0), z0)), np.array(Wc(u1, -HW(u1), z1)), np.array(Wc(u1, HW(u1), z1)), np.array(Wc(u0, HW(u0), z0))]
    t = np.array((u1 - u0, z1 - z0)); nrm2 = np.array((t[1], -t[0])); nrm2 /= np.linalg.norm(nrm2) + 1e-9
    nn = D3 * nrm2[0] + np.array((0, 0, 1.0)) * nrm2[1]
    v.face(7, q, -nn if (i == len(PROF) - 1 or i >= 7) and False else nn, fill=(30, 10, 20) if i in GLASS else None)
# side windows, inset
for sg in (-1, 1):
    wq = [np.array(Wc(u, sg * (HW(u) - 0.06), z)) for u, z in ((0.55, 0.84), (-0.3, 1.08), (-1.15, 1.1), (-2.2, 0.92))]
    v.face(7, [p_ + E3 * sg * 0.065 for p_ in wq] if sg < 0 else [p_ + E3 * sg * 0.065 for p_ in wq][::-1], E3 * sg, fill=(28, 9, 18))
# the rear wing on its struts
for sg in (-0.6, 0.6):
    v.box(7, *sorted((Wc(-2.55, sg, 0)[0], Wc(-2.45, sg + 0.06, 0)[0])), *sorted((Wc(-2.55, sg, 0)[1], Wc(-2.45, sg + 0.06, 0)[1])), 0.88, 1.12)
wq = [np.array(Wc(-2.35, -0.95, 1.12)), np.array(Wc(-2.35, 0.95, 1.12)), np.array(Wc(-2.85, 0.95, 1.17)), np.array(Wc(-2.85, -0.95, 1.17))]
v.face(7, wq, (0, 0, 1)); v.face(7, wq[::-1], (0, 0, -1))
v.face(7, [wq[3], wq[2], wq[2] + np.array((0, 0, -0.07)), wq[3] + np.array((0, 0, -0.07))], -D3)
# pop-up headlights, raised
POPS = []
for sg in (-1, 1):
    w0, w1 = sorted((sg * 0.35, sg * 0.72)); u0, u1 = 1.85, 2.15
    zb = 0.6 + 0.2 * (L2 - 0.15 - (u0 + u1) / 2) / (L2 - 0.15 - 0.7)
    boxpts = lambda u, w, z: np.array(Wc(u, w, z))
    v.face(7, [boxpts(u1, w0, zb), boxpts(u1, w1, zb), boxpts(u1, w1, zb + 0.2), boxpts(u1, w0, zb + 0.2)], D3, fill=(40, 14, 24))
    v.face(7, [boxpts(u0, w0, zb + 0.2), boxpts(u1, w0, zb + 0.2), boxpts(u1, w1, zb + 0.2), boxpts(u0, w1, zb + 0.2)], (0, 0, 1))
    v.face(7, [boxpts(u0, w0, zb), boxpts(u1, w0, zb), boxpts(u1, w0, zb + 0.2), boxpts(u0, w0, zb + 0.2)], -E3)
    POPS.append((u1, w0, w1, zb))
WHEELS = [-L2 + 0.85, L2 - 0.85]
for wu in WHEELS:
    v.cyl(8, Wc(wu, -1.0, 0.33), Wc(wu, -0.7, 0.33), 0.33, n=18)
carMask = v.render_faces(); ad, gd = v.ad, v.gd
# underglow on the wet ground
ug = Image.new('RGB', (WS, HS)); ugd = ImageDraw.Draw(ug)
ugd.polygon([P(Wc(u, w, 0.0)) for u, w in ((L2 - 0.3, -1.3), (L2 - 0.3, 1.3), (-L2 + 0.3, 1.3), (-L2 + 0.3, -1.3))], fill=(200, 30, 110))
ug = ug.filter(ImageFilter.GaussianBlur(14 * S))
v.art = ImageChops.add(v.art, Image.composite(Image.new('RGB', (WS, HS)), ug, carMask)); v.ad = ImageDraw.Draw(v.art); ad = v.ad
v.line3d(Wc(L2 - 0.3, -0.98, 0.2), Wc(-L2 + 0.3, -0.98, 0.2), PINK, 1.4, 10, steps=20)
# a two-tone stripe along the side, strakes, the hood vents
side = lambda u, z: Wc(u, -HW(u) - 0.01, z)
v.tube([P(side(u, 0.6)) for u in np.linspace(L2 - 0.1, -L2 + 0.05, 30)], ORANGE, 1.3, 6)
v.tube([P(side(u, 0.53)) for u in np.linspace(L2 - 0.1, -L2 + 0.05, 30)], PINK, 1.3, 6)
for j in range(5):
    zz = 0.36 + j * 0.07
    v.tube([P(side(-0.3, zz)), P(side(-1.6, zz))], dim(RED, 0.7), 0.8, 3, dimGlow=0.5)
for j in range(4):
    uu = 1.0 + j * 0.16; zz = 0.8 - 0.2 * (uu - 0.7) / (L2 - 0.85) + 0.01
    v.tube([P(Wc(uu, -0.3, zz)), P(Wc(uu, 0.3, zz))], dim(ORANGE, 0.55), 0.8, 3, dimGlow=0.4)
# the headlights lit, their beams on the lot
for (u1, w0, w1, zb) in POPS:
    hq = [P(Wc(u1 + 0.01, w0 + 0.04, zb + 0.04)), P(Wc(u1 + 0.01, w1 - 0.04, zb + 0.04)), P(Wc(u1 + 0.01, w1 - 0.04, zb + 0.16)), P(Wc(u1 + 0.01, w0 + 0.04, zb + 0.16))]
    cxh = np.mean([q[0] for q in hq]); cyh = np.mean([q[1] for q in hq]); hr = v.px(0.17, Wc(L2, 0, 0.66))
    gd.ellipse([cxh - hr * 1.2, cyh - hr * 0.7, cxh + hr * 1.2, cyh + hr * 0.7], fill=(190, 60, 55))
    ad.polygon(hq, fill=(255, 228, 210))
    wm = (w0 + w1) / 2
    hd.polygon([(cxh, cyh), P(Wc(L2 + 8, wm - 2.5, 0)), P(Wc(L2 + 8, wm + 2.5, 0))], fill=(80, 34, 30))
# the windshield's glint, the wing's edge
v.tube([P(Wc(0.65, -0.8, 0.83)), P(Wc(-0.3, -0.75, 1.1))], dim(WHITE, 0.45), 0.8, 3, dimGlow=0.3)
v.tube([P(Wc(-2.85, -0.95, 1.17)), P(Wc(-2.85, 0.95, 1.17))], mix(PINK, WHITE, 0.3), 1.2, 6)
# wheels: wide, a spoked rim
for wu in WHEELS:
    c3 = np.array(Wc(wu, -1.01, 0.33))
    v.tube([P(Wc(wu + 0.33 * math.cos(a), -1.01, 0.33 + 0.33 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 34)], RED, 1.4, 6)
    v.tube([P(Wc(wu + 0.22 * math.cos(a), -1.02, 0.33 + 0.22 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 28)], mix(ORANGE, WHITE, 0.2), 1.1, 4)
    for kk in range(5):
        a = kk * 2 * math.pi / 5 + 0.3
        v.tube([P(Wc(wu + 0.04 * math.cos(a), -1.03, 0.33 + 0.04 * math.sin(a))), P(Wc(wu + 0.21 * math.cos(a), -1.03, 0.33 + 0.21 * math.sin(a)))], mix(ORANGE, WHITE, 0.3), 1.0, 3)
FG = ImageChops.lighter(carMask, FIGMASK)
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
k_ *= 1 - np.asarray(FG.filter(ImageFilter.MaxFilter(5)), np.float32) / 255
refl = refl * (1 - np.asarray(FG, np.float32)[..., None] / 255 * 0)
oa = oa + refl * k_[..., None]
# VHS: thin bands where the picture slips, a colour fringe, tracking noise at the foot
rv = random.Random(72)
signY = (min(p[1] for p in quad) - 10 * S, max(p[1] for p in quad) + 10 * S)
roofY = int(min(P((X0, YF - 2.0, TOP + 0.4))[1], P((X1, YF - 2.0, TOP + 0.4))[1]))     # the slips stay in the sky
for k in range(4):
    y = rv.randint(int(HS * 0.12), roofY - 12 * S)
    while signY[0] < y < signY[1]: y = rv.randint(int(HS * 0.12), roofY - 12 * S)
    h = rv.randint(3 * S, 10 * S); dx = rv.randint(8 * S, 30 * S)
    oa[y:y + h] = np.roll(oa[y:y + h], dx, axis=1); oa[y:y + max(1, S)] = oa[y:y + max(1, S)] * 0.5 + np.array((60, 25, 45)) * 0.5
oa[..., 0] = np.maximum(oa[..., 0], np.roll(oa[..., 0], 2 * S, axis=1) * 0.6)
ny = HS - int(26 * S)
noise = np.random.default_rng(5).random((int(18 * S), WS)) ** 6 * 140
oa[ny:ny + noise.shape[0]] += noise[..., None] * np.array((1.0, 0.6, 0.75))
# rain in the air, catching the neon, and a haze round the lights
haze = Image.fromarray(np.clip(oa, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(40 * S))
oa = oa + np.asarray(haze, np.float32) * 0.22
rain = Image.new('L', (WS, HS)); rd2 = ImageDraw.Draw(rain); rr2 = random.Random(19)
for _ in range(900 if MODE == 'tall' else 1600):
    x, y = rr2.uniform(0, WS), rr2.uniform(0, HS); L = rr2.uniform(10, 26) * S
    rd2.line([(x, y), (x - L * 0.18, y + L)], fill=int(rr2.uniform(60, 160)), width=max(1, S // 2))
light = np.clip(np.asarray(haze.convert('L'), np.float32) / 90, 0.15, 1.0)
oa = oa + (np.asarray(rain, np.float32) * light)[..., None] / 255 * np.array((150, 90, 110), np.float32)
out = Image.fromarray(np.clip(oa, 0, 255).astype(np.uint8))
scene = out.resize((v.W, v.H), Image.LANCZOS)
# CRT scan lines: every few rows darker, a faint bright line between, as an old TV shows it
sa_ = np.asarray(scene, np.float32); per = 3 if MODE == 'tall' else 4
ph_ = np.arange(sa_.shape[0]) % per
rowk = np.where(ph_ == per - 1, 0.55, np.where(ph_ == 0, 1.08, 1.0)).astype(np.float32)
scene = Image.fromarray(np.clip(sa_ * rowk[:, None, None], 0, 255).astype(np.uint8))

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
