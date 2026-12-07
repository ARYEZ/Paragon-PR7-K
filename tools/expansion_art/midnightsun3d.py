# MIDNIGHT SUN's pictures in 3D (approved by the owner, waiting for the bank to be built; title in Staatliches: a late-'90s New York club and rave night with a gothic,
# vampires-and-werewolves edge): down a rain-soaked street at midnight, brownstones either side with fire escapes and
# water tanks on their roofs, an elevated train crossing on its girders, and at the street's end a club in an old
# gothic church, lasers fanning out of its rose window, a crowd queueing at its door. Over it all the MIDNIGHT SUN, a
# black eclipsed sun in a burning corona, and on one roof a wolf howling at it. Our own city and club: no film's places,
# characters, logos or shots.
#
#   python3 -I tools/expansion_art/midnightsun3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = ((0.0, -14.0, 3.0), (0.0, 100.0, 3.0)) if MODE == 'tall' else ((0.0, -34.0, 3.0), (0.0, 100.0, 3.0))          # a level camera down the street
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 760, 550, 940)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 620, 2130, 440, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
HZ = P((0, 5000, 0))[1]
for y in range(HS): ad.line([(0, y), (WS, y)], fill=mix((3, 0, 4), (56, 8, 26), min(1, max(0, y / HZ)) ** 1.7) if y < HZ else (6, 1, 4))

# ---- the MIDNIGHT SUN: a black sun eclipsed, its corona burning, high over the club ----
CY_ = 120.0
sq = (550 * S, 470 * S) if MODE == 'tall' else (1720 * S, 150 * S); sr = 125 * S if MODE == 'tall' else 84 * S   # placed on the picture
rs = random.Random(3)
for k in range(140):                                           # the corona's streamers
    a = rs.uniform(0, 2 * math.pi); L = sr * rs.uniform(1.15, 1.9) * (1.3 if abs(math.sin(a)) < 0.3 else 1.0)
    c = hue(0.5 + 0.5 * math.cos(a)); w_ = rs.randint(1, 3) * S
    p0 = (sq[0] + sr * 0.98 * math.cos(a), sq[1] + sr * 0.98 * math.sin(a)); p1 = (sq[0] + L * math.cos(a), sq[1] + L * math.sin(a))
    gd.line([p0, p1], fill=dim(c, rs.uniform(0.25, 0.6)), width=w_ * 2)
    ad.line([p0, p1], fill=dim(mix(c, WHITE, 0.2), rs.uniform(0.15, 0.4)), width=w_)
hd.ellipse([sq[0] - sr * 2.6, sq[1] - sr * 2.6, sq[0] + sr * 2.6, sq[1] + sr * 2.6], fill=(90, 14, 26)); hd.ellipse([sq[0] - sr * 0.9, sq[1] - sr * 0.9, sq[0] + sr * 0.9, sq[1] + sr * 0.9], fill=(0, 0, 0))
gd.ellipse([sq[0] - sr * 1.12, sq[1] - sr * 1.12, sq[0] + sr * 1.12, sq[1] + sr * 1.12], fill=(255, 90, 60))
ad.ellipse([sq[0] - sr * 1.04, sq[1] - sr * 1.04, sq[0] + sr * 1.04, sq[1] + sr * 1.04], fill=(255, 196, 150))   # the burning rim
ad.ellipse([sq[0] - sr, sq[1] - sr, sq[0] + sr, sq[1] + sr], fill=(4, 0, 3))                                     # the black disc
gd.ellipse([sq[0] - sr * 0.99, sq[1] - sr * 0.99, sq[0] + sr * 0.99, sq[1] + sr * 0.99], fill=(0, 0, 0))
bq = (sq[0] + sr * 0.72, sq[1] - sr * 0.70); br = 4 * S                                                         # a bead of light breaking through
gd.ellipse([bq[0] - br * 6, bq[1] - br * 6, bq[0] + br * 6, bq[1] + br * 6], fill=(255, 150, 110)); ad.ellipse([bq[0] - br, bq[1] - br, bq[0] + br, bq[1] + br], fill=(255, 240, 225))

# ---- the club at the street's end: a gothic church front, two towers, a rose window ----
CYF, CW = 62.0, 13.0
v.box(1, -CW, CW, CYF, CYF + 30, 0, 32, fill=(12, 2, 7))
v.face(1, [(-CW, CYF, 32), (CW, CYF, 32), (0, CYF, 45)], (0, -1, 0), fill=(13, 3, 8))
for sd in (-1, 1):
    x0 = sd * CW
    v.box(1, min(x0, x0 + sd * 8), max(x0, x0 + sd * 8), CYF - 1, CYF + 8, 0, 50, fill=(12, 2, 7))       # the towers
    for k in range(4):
        a0, a1 = math.pi / 2 * k + math.pi / 4, math.pi / 2 * (k + 1) + math.pi / 4; cx = x0 + sd * 4; cy = CYF + 3.5
        v.face(1, [(cx + 5.6 * math.cos(a0), cy + 5.6 * math.sin(a0), 50), (cx + 5.6 * math.cos(a1), cy + 5.6 * math.sin(a1), 50), (cx, cy, 66)], None, fill=(14, 3, 8))
v.render_faces(); ad, gd = v.ad, v.gd
fy = CYF - 0.05
v.tube([P((-CW, fy, 0)), P((-CW, fy, 32)), P((0, fy, 45)), P((CW, fy, 32)), P((CW, fy, 0))], dim(PINK, 0.8), 1.4, 6)
for sd in (-1, 1):
    x0 = sd * CW; x1 = sd * (CW + 8); cx = sd * (CW + 4)
    v.tube([P((x0, CYF - 1.05, 0)), P((x0, CYF - 1.05, 50)), P((x1, CYF - 1.05, 50)), P((x1, CYF - 1.05, 0))], dim(ORANGE, 0.7), 1.3, 5)
    v.tube([P((cx, CYF - 1.05, 66)), P((cx, CYF - 1.05, 70))], ORANGE, 1.0, 3)
    for z0 in (16, 28, 40):                                       # the towers' lancet windows, red light behind
        q = [P((cx - 1.2, CYF - 1.06, z0)), P((cx - 1.2, CYF - 1.06, z0 + 5)), P((cx, CYF - 1.06, z0 + 6.6)), P((cx + 1.2, CYF - 1.06, z0 + 5)), P((cx + 1.2, CYF - 1.06, z0))]
        ad.polygon(q, fill=(120, 20, 30)); gd.polygon(q, fill=(110, 14, 22)); v.tube(q + [q[0]], RED, 1.0, 3)
rc3 = np.array((0.0, fy, 26.0)); rr = 7.0                         # the rose window, the club's lights inside
rose = [P(rc3 + (rr * math.cos(t), 0, rr * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 60)]
ad.polygon(rose, fill=(150, 30, 60)); gd.polygon(rose, fill=(200, 40, 80))
for k in range(12):
    t = 2 * math.pi * k / 12
    v.tube([P(rc3), P(rc3 + (rr * math.cos(t), 0, rr * math.sin(t)))], mix(PINK, WHITE, 0.3), 1.0, 3)
    pc = rc3 + (rr * 0.62 * math.cos(t + math.pi / 12), 0, rr * 0.62 * math.sin(t + math.pi / 12)); q = P(pc); r_ = v.px(1.1, pc)
    ad.ellipse([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], outline=mix(PINK, WHITE, 0.4), width=max(1, S))
v.tube(rose, mix(PINK, WHITE, 0.45), 1.6, 8)
dq = [P((-3.2, fy, 0)), P((-3.2, fy, 7.5)), P((0, fy, 11)), P((3.2, fy, 7.5)), P((3.2, fy, 0))]   # the open door, light pouring out
ad.polygon(dq, fill=(255, 170, 140)); gd.polygon(dq, fill=(255, 120, 90)); v.tube(dq, ORANGE, 1.4, 6)
spill = Image.new('L', (WS, HS)); ImageDraw.Draw(spill).polygon([P((-3.2, fy, 0)), P((3.2, fy, 0)), P((9, CYF - 22, 0)), P((-9, CYF - 22, 0))], fill=60)
v.art = ImageChops.add(v.art, Image.merge('RGB', [spill.filter(ImageFilter.GaussianBlur(10 * S)).point(lambda c, m=m: int(c * m)) for m in (1.0, 0.55, 0.45)])); v.ad = ImageDraw.Draw(v.art); ad = v.ad
# lasers fanning out of the rose window and the towers' tops into the rain
for k, a in enumerate(np.linspace(-1.15, 1.15, 13)):
    d3 = np.array((math.sin(a), 0.45, math.cos(a))); s3 = rc3 + (0, -0.2, 0)
    p1 = s3 + d3 * 90
    c = hue(0.5 + 0.45 * math.sin(a))
    v.line3d(s3, p1, mix(c, WHITE, 0.25), 0.7, 3, steps=30, dimGlow=0.55)
for sd in (-1, 1):
    s3 = np.array((sd * (CW + 4), CYF - 1, 56.0))
    for a in (0.35, 0.65, 0.95):
        d3 = np.array((sd * math.sin(a), 0.4, math.cos(a))); v.line3d(s3, s3 + d3 * 80, dim(ORANGE, 0.85), 0.6, 3, steps=30, dimGlow=0.5)

# the queue at the door: figures in long coats, a bouncer by the rope
def figure(base, h, col, coat=True):
    q = P(base); s_ = v.px(h, base)
    X = lambda dx, dy: (q[0] + dx * s_, q[1] - dy * s_)
    body = [X(-0.16 if coat else -0.1, 0), X(-0.12, 0.55), X(-0.13, 0.78), X(-0.05, 0.84), X(-0.04, 0.88), X(0.04, 0.88), X(0.05, 0.84), X(0.13, 0.78), X(0.12, 0.55), X(0.16 if coat else 0.1, 0)]
    ad.polygon(body, fill=(4, 0, 3)); gd.polygon(body, fill=(0, 0, 0))
    hcx, hcy = X(0, 0.94); r_ = 0.065 * s_; ad.ellipse([hcx - r_, hcy - r_ * 1.15, hcx + r_, hcy + r_ * 1.15], fill=(4, 0, 3))
    w_ = max(1, int(S * 0.8)); ad.line(body + [body[0]], fill=dim(col, 0.7), width=w_)
rq = random.Random(12)
for k in range(22):
    y = CYF - 3 - k * 1.15; x = 4.2 + 0.9 * math.sin(k * 0.9) + rq.uniform(-0.2, 0.2)
    figure((x, y, 0), rq.uniform(1.6, 1.9), v.neon(P((x, y, 0))[0]))
figure((-4.2, CYF - 2.5, 0), 2.05, ORANGE, coat=False)
for k in range(6): v.line3d((3.2, CYF - 2 - k * 2.0, 0.9), (3.2, CYF - 4 - k * 2.0, 0.9), dim(RED, 0.8), 1.0, 3, steps=6)   # the velvet rope

# ---- the elevated train: girders across the street, a train going over ----
EY, EZ = 34.0, 9.0
XT = 60 if MODE == 'tall' else 36                                  # (the wide one's girder no wider than the street's blocks)
for x in np.arange(-XT, XT + 1, 12.0):
    v.box(2, x - 0.4, x + 0.4, EY - 0.4, EY + 0.4, 0, EZ, fill=(10, 2, 6)); v.box(2, x - 0.4, x + 0.4, EY + 5.6, EY + 6.4, 0, EZ, fill=(10, 2, 6))
v.box(2, -XT - 10, XT + 10, EY - 0.6, EY + 6.6, EZ, EZ + 1.6, fill=(12, 3, 7))
for k in range(5):
    x0 = -46 + k * 14.5
    v.box(2, x0, x0 + 14, EY + 0.6, EY + 5.4, EZ + 1.6, EZ + 5.2, fill=(13, 3, 8))
v.render_faces(); ad, gd = v.ad, v.gd
v.tube([P((-XT - 10, EY - 0.65, EZ)), P((XT + 10, EY - 0.65, EZ))], dim(RED, 0.6), 1.2, 4)
v.tube([P((-XT - 10, EY - 0.65, EZ + 1.6)), P((XT + 10, EY - 0.65, EZ + 1.6))], dim(PINK, 0.6), 1.2, 4)
for x in np.arange(-XT - 10, XT + 10, 2.0):                       # the girder's lattice
    v.tube([P((x, EY - 0.65, EZ)), P((x + 1.0, EY - 0.65, EZ + 1.6)), P((x + 2.0, EY - 0.65, EZ))], dim(RED, 0.35), 0.8, 0)
for k in range(5):
    x0 = -46 + k * 14.5
    v.tube([P((x0, EY + 0.55, EZ + 1.6)), P((x0, EY + 0.55, EZ + 5.2)), P((x0 + 14, EY + 0.55, EZ + 5.2)), P((x0 + 14, EY + 0.55, EZ + 1.6))], dim(ORANGE, 0.8), 1.2, 4)
    for wx in np.arange(x0 + 1.0, x0 + 13, 1.9):
        q = [P((wx, EY + 0.55, EZ + 3.0)), P((wx + 1.2, EY + 0.55, EZ + 3.0)), P((wx + 1.2, EY + 0.55, EZ + 4.4)), P((wx, EY + 0.55, EZ + 4.4))]
        ad.polygon(q, fill=(255, 190, 150)); gd.polygon(q, fill=(200, 90, 60))
sp = P((-46 + 5 * 14.5 + 1, EY + 3, EZ + 1.6)); gd.ellipse([sp[0] - 14 * S, sp[1] - 8 * S, sp[0] + 14 * S, sp[1] + 8 * S], fill=(255, 200, 220))   # a spark off the rail

# ---- brownstones either side: stoops, fire escapes, water tanks ----
rc = random.Random(31); BL = []
for sd in (-1, 1):
    y = -4.0
    while y < 52:
        d = rc.uniform(6, 9); h = rc.uniform(10, 15); x0 = sd * 12.0
        BL.append((sd, x0, y, d, h)); v.box(3, min(x0, x0 + sd * 12), max(x0, x0 + sd * 12), y, y + d, 0, h, fill=(11, 2, 6)); y += d + rc.uniform(0.0, 0.6)
v.render_faces(); ad, gd = v.ad, v.gd
rw = random.Random(4); TANKS = []
for sd, x0, y0, d, h in BL:
    v.tube([P((x0, y0, h)), P((x0, y0 + d, h))], dim(v.neon(P((x0, y0, h))[0]), 0.75), 1.3, 5)
    for zz in np.arange(3.0, h - 1.5, 3.0):                       # windows, a few lit
        for yy in np.arange(y0 + 1.0, y0 + d - 1.0, 1.8):
            q = [P((x0, yy, zz)), P((x0, yy + 0.9, zz)), P((x0, yy + 0.9, zz + 1.6)), P((x0, yy, zz + 1.6))]
            ad.polygon(q, fill=dim(ORANGE, rw.uniform(0.35, 0.65)) if rw.random() < 0.25 else (16, 4, 9))
    xe = x0 - sd * 0.9                                             # the fire escape: landings and zigzag stairs
    for zz in np.arange(4.5, h - 2, 3.0):
        v.tube([P((xe, y0 + 1.0, zz)), P((xe, y0 + d - 1.0, zz))], dim(RED, 0.65), 1.0, 3)
        v.tube([P((xe, y0 + 1.0, zz + 0.9)), P((xe, y0 + d - 1.0, zz + 0.9))], dim(RED, 0.45), 0.7, 0)
        v.tube([P((xe, y0 + 1.2, zz)), P((xe, y0 + d - 1.2, zz + 3.0))], dim(RED, 0.5), 0.8, 2)
    if rw.random() < 0.55: TANKS.append((x0 + sd * rw.uniform(3, 8), y0 + d / 2, h))
for x, y, h in TANKS:                                              # water tanks on legs, conical roofs
    for dx in (-0.8, 0.8): v.tube([P((x + dx, y, h)), P((x + dx, y, h + 2.0))], dim(RED, 0.6), 0.9, 2)
    bod = [P((x - 1.3, y, h + 2.0)), P((x + 1.3, y, h + 2.0)), P((x + 1.3, y, h + 5.0)), P((x - 1.3, y, h + 5.0))]
    ad.polygon(bod, fill=(12, 2, 7)); v.tube(bod + [bod[0]], dim(ORANGE, 0.7), 1.0, 3)
    roof = [P((x - 1.5, y, h + 5.0)), P((x, y, h + 6.6)), P((x + 1.5, y, h + 5.0))]
    ad.polygon(roof, fill=(12, 2, 7)); v.tube(roof, dim(ORANGE, 0.7), 1.0, 3)
# the wolf, on the nearest tank on the left, howling at the black sun
wt = min([t for t in TANKS if t[0] < 0 and t[1] > 16] or [(-16.0, 20.0, 13.0)], key=lambda t: t[1])
wq = P((wt[0], wt[1], wt[2] + 6.6)); ws = v.px(2.6, (wt[0], wt[1], wt[2]))
W = lambda dx, dy: (wq[0] + dx * ws, wq[1] - dy * ws)
wolf = [W(-0.55, 0), W(-0.5, 0.18), W(-0.62, 0.32), W(-0.7, 0.5), W(-0.62, 0.42), W(-0.45, 0.36), W(-0.3, 0.4), W(0.05, 0.42), W(0.2, 0.5),
        W(0.28, 0.72), W(0.3, 0.95), W(0.4, 1.2), W(0.5, 1.35), W(0.48, 1.18), W(0.56, 1.1), W(0.42, 0.98), W(0.4, 0.8), W(0.36, 0.5),
        W(0.3, 0.28), W(0.34, 0), W(0.26, 0), W(0.18, 0.22), W(0.0, 0.2), W(-0.2, 0.22), W(-0.34, 0.12), W(-0.4, 0)]
ad.polygon(wolf, fill=(3, 0, 2)); gd.polygon(wolf, fill=(0, 0, 0))
ad.line(wolf + [wolf[0]], fill=mix(PINK, WHITE, 0.35), width=max(1, int(1.2 * S)))
gd.line(wolf + [wolf[0]], fill=dim(PINK, 0.8), width=4 * S)
# steam from a manhole, lit by the club
mq_ = P((1.5, 14.0, 0)); st = Image.new('L', (WS, HS)); sd_ = ImageDraw.Draw(st); rst = random.Random(8)
for k in range(30):
    t = k / 30; r_ = (6 + 40 * t) * S; c = (mq_[0] + rst.uniform(-10, 10) * S * t * 3, mq_[1] - 260 * S * t)
    sd_.ellipse([c[0] - r_, c[1] - r_ * 0.6, c[0] + r_, c[1] + r_ * 0.6], fill=int(28 * (1 - t)))
st = st.filter(ImageFilter.GaussianBlur(14 * S))
v.art = ImageChops.add(v.art, Image.merge('RGB', [st.point(lambda c, m=m: int(c * m)) for m in (1.0, 0.55, 0.62)])); v.ad = ImageDraw.Draw(v.art); ad = v.ad
for sd in (-1, 1):                                                 # the street's edges and its grid
    v.line3d((sd * 8.0, -4, 0.01), (sd * 8.0, CYF, 0.01), dim(ORANGE, 0.45), 1.2, 4, steps=60)
for x in np.arange(-12.0, 12.01, 2.0): v.line3d((x, -4, 0.01), (x, CYF, 0.01), dim(g['GRIDC'], 0.4), 1.0, 3, steps=40, dimGlow=0.35)
for y in np.arange(-4.0, CYF, 3.0): v.line3d((-12, y, 0.01), (12, y, 0.01), dim(g['GRIDC'], 0.32), 1.0, 2, steps=12, dimGlow=0.3)

out = v.render()
hz = int(HZ); top = out.crop((0, max(0, 2 * hz - HS), WS, hz)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur((2 * S, 9 * S)))
refl = ImageChops.multiply(top, Image.new('RGB', top.size, (80, 80, 80)))
out.paste(ImageChops.add(out.crop((0, hz, WS, hz + refl.size[1])), refl), (0, hz))
rd = ImageDraw.Draw(out); rr_ = random.Random(19)                   # rain
for _ in range(900 if MODE == 'tall' else 1100):
    x, y, L, b = rr_.uniform(-50, WS), rr_.uniform(-60, HS), rr_.uniform(18, 60) * S, rr_.random()
    c = dim(v.neon(x), 0.12 + 0.45 * b * b); rd.line([(x, y), (x + L * 0.2, y + L)], fill=c, width=1 if b < 0.85 else 2)
scene = out.resize((v.W, v.H), Image.LANCZOS)

FONT = os.environ.get('MS_FONT', 'Staatliches-Regular.ttf')
g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('MIDNIGHT SUN', FONT, 100, 95, 'tube', spacing=6)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_MN.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('title', ('MIDNIGHT SUN', FONT, 100, 95, 'tube'), {'spacing': 6}))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs_ - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'MN')
