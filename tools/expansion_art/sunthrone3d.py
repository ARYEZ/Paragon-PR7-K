# SUNTHRONE's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (an Afrofuturist kingdom of our own: a throne on a stepped dais under a great sun disc
# patterned like woven cloth, towers with flared crowns either side, acacia trees on the savanna, a maglev track
# arcing across), now built in depth (neon3d.py), seen from the foot of the dais. Nothing from any film.
#
#   python3 -I tools/expansion_art/sunthrone3d.py <fonts folder> <out folder> [tall|wide]
#   python3 -I tools/expansion_art/steeltitans3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -26.0, 5.0), (0.0, 100.0, 16.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 640, 550, 700)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 420, 2130, 290, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
hz = v.hz * S
r = random.Random(106)
for y in range(HS):                                                    # dusk over the savanna
    t = max(0.0, min(1.0, (hz - y) / max(1, hz)))
    ad.line([(0, y), (WS, y)], fill=mix((170, 50, 22), (24, 3, 8), t ** 0.55) if y < hz else (12, 3, 3))

# ---- a far city of tall, gently curving towers on the horizon (behind the sun) ----
rc = random.Random(31)
for k in range(40):
    x = rc.choice((-1, 1)) * rc.uniform(330, 1300 if MODE == 'wide' else 950); y = 900; hh = rc.uniform(90, 280) * (1.3 - 0.6 * abs(x) / 420); ww = rc.uniform(9, 18); bend = rc.uniform(-0.25, 0.25)
    pts = [(x - ww, y, 0), (x - ww * 0.35 + bend * hh, y, hh), (x + bend * hh * 1.08, y, hh * 1.12), (x + ww * 0.35 + bend * hh, y, hh), (x + ww, y, 0)]
    q = [P(p_) for p_ in pts]
    ad.polygon(q, fill=(20, 4, 8)); gd.polygon(q, fill=(0, 0, 0))
    v.tube(q, dim(v.neon(q[2][0]), 0.85), 1.3, 5, 0.6)
    for zz in np.arange(6, hh - 4, 7):
        if rc.random() < 0.5:
            a_ = P((x - ww * (1 - 0.65 * zz / hh) * 0.6 + bend * zz, y, zz)); b_ = P((x + ww * (1 - 0.65 * zz / hh) * 0.6 + bend * zz, y, zz))
            ad.line([a_, b_], fill=(255, 90, 60), width=S); gd.line([a_, b_], fill=(120, 24, 12), width=3 * S)
# ---- the great sun disc, patterned like woven cloth ----
sq = P((0, 700, 175)); sr = v.px(250, (0, 700, 0))
hd.ellipse([sq[0] - sr * 1.8, sq[1] - sr * 1.8, sq[0] + sr * 1.8, sq[1] + sr * 1.8], fill=(130, 30, 12))
ad.ellipse([sq[0] - sr, sq[1] - sr, sq[0] + sr, sq[1] + sr], fill=(200, 40, 34)); gd.ellipse([sq[0] - sr, sq[1] - sr, sq[0] + sr, sq[1] + sr], fill=(60, 10, 4))
for ring in range(4):
    rr = sr * (0.89 - ring * 0.2); n = 18 - ring * 3
    for k in range(n):
        t = k / n * 2 * math.pi + ring * 0.3
        a0 = (sq[0] + rr * math.cos(t), sq[1] + rr * math.sin(t)); a1 = (sq[0] + (rr - sr * 0.15) * math.cos(t + math.pi / n), sq[1] + (rr - sr * 0.15) * math.sin(t + math.pi / n)); a2 = (sq[0] + rr * math.cos(t + 2 * math.pi / n), sq[1] + rr * math.sin(t + 2 * math.pi / n))
        ad.polygon([a0, a1, a2], fill=(150, 18, 40) if (k + ring) % 2 else (235, 72, 44))
for k in range(24):
    t = k / 24 * 2 * math.pi; r0, r1 = sr * 1.05, sr * (1.22 + 0.11 * (k % 2))
    v.tube([(sq[0] + r0 * math.cos(t), sq[1] + r0 * math.sin(t)), (sq[0] + r1 * math.cos(t), sq[1] + r1 * math.sin(t))], mix(RED, ORANGE, 0.5), 2, 8)
v.tube([(sq[0] + sr * math.cos(t), sq[1] + sr * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 120)], mix(RED, WHITE, 0.3), 2, 10)

# ---- the savanna: a grid running to the horizon, acacias ----
for k in range(-50, 51):
    v.line3d((k * 3.2, -18, 0), (k * 16, 1200, 0), dim(GRIDC, 0.4), 1, 3, steps=160, dimGlow=0.35)
z_ = -24.0
while z_ < 1200: v.line3d((-800, z_, 0), (800, z_, 0), dim(GRIDC, 0.4), 1, 3, steps=6, dimGlow=0.35); z_ += 2 * (1 + max(0, z_ + 24) / 40)
def acacia(x, y, s_):                                                  # a flat-topped acacia, black against the dusk
    base = P((x, y, 0)); top = P((x + 0.4 * s_, y, 5 * s_)); w_ = max(1, v.px(0.35 * s_, (x, y, 0)))
    ad.line([base, top], fill=(8, 2, 3), width=int(w_)); gd.line([base, top], fill=(0, 0, 0), width=int(w_) + 2); hd.line([base, top], fill=(0, 0, 0), width=int(w_))
    for bx in (-4, -1.5, 2, 4.5):
        b1 = P((x + bx * s_, y, 7 * s_)); ad.line([top, b1], fill=(8, 2, 3), width=max(1, int(w_ * 0.5)))
    ra = random.Random(int(x * 7 + y))
    top = [P((x + (-6.5 + 13 * t) * s_, y, (7.6 + 1.1 * math.sin(math.pi * t) ** 0.7 + 0.25 * ra.random()) * s_)) for t in np.linspace(0, 1, 24)]
    bot = []
    for t in np.linspace(1, 0, 24):                                  # an uneven underside: clumps of leaves
        bot.append(P((x + (-6.5 + 13 * t) * s_, y, (7.0 - 0.9 * abs(math.sin(t * 9 + ra.random())) - 0.3 * ra.random()) * s_)))
    poly = top + bot
    ad.polygon(poly, fill=(8, 2, 3)); gd.polygon(poly, fill=(0, 0, 0)); hd.polygon(poly, fill=(0, 0, 0))
    v.tube(top[2:-2], dim(ORANGE, 0.55), 1, 4)
for x, y, s_ in ((-95, 130, 2.6), (100, 150, 2.8), (-170, 260, 3.4), (190, 300, 3.6), (-60, 420, 3.0), (300, 520, 4.0)): acacia(x, y, s_)
ad, gd = v.ad, v.gd

# ---- the maglev track arcing across, a train on it ----
arc = [(200 * math.cos(t), 170 + 40 * math.sin(t), 4 + 90 * math.sin(t)) for t in np.linspace(0.02, math.pi - 0.02, 120)]
v.tube([P(p) for p in arc], dim(PINK, 0.8), 2, 7)
v.tube([P((x, y + 1.2, z - 1.0)) for x, y, z in arc], dim(PINK, 0.4), 1, 4, 0.5)
for i in range(0, 120, 8):                                             # its pylons
    x, y, z = arc[i]
    if z > 6: v.line3d((x, y, 0), (x, y, z - 1), dim(PINK, 0.35), 1, 3, steps=6, dimGlow=0.4)
for i0, i1 in ((30, 44), (80, 92)):
    v.tube([P(arc[i]) for i in range(i0 - 14, i0)], dim(ORANGE, 0.55), 2, 12, 0.9)          # the light it leaves behind
    v.tube([P(arc[i]) for i in range(i0 - 5, i0)], ORANGE, 3, 14, 0.9)
    v.tube([P(arc[i]) for i in range(i0, i1)], mix(ORANGE, WHITE, 0.4), 6, 16)
for i in range(0, 118, 3): v.tube([P(arc[i]), P(arc[i + 1])], mix(PINK, WHITE, 0.2), 1, 5, 0.5)   # lights along the track

# ---- the towers with flared crowns ----
def tower(cx, cy, h, w):
    base = [(cx - w, cy - w), (cx + w, cy - w), (cx + w, cy + w), (cx - w, cy + w)]
    neck = [(cx - w * 0.65, cy - w * 0.65), (cx + w * 0.65, cy - w * 0.65), (cx + w * 0.65, cy + w * 0.65), (cx - w * 0.65, cy + w * 0.65)]
    crown = [(cx - w * 2, cy - w * 2), (cx + w * 2, cy - w * 2), (cx + w * 2, cy + w * 2), (cx - w * 2, cy + w * 2)]
    nrm = ((0, -1, 0.1), (1, 0, 0.1), (0, 1, 0.1), (-1, 0, 0.1))
    for i in range(4):
        j = (i + 1) % 4
        v.face(1, [(*base[i], 0), (*base[j], 0), (*neck[j], h), (*neck[i], h)], nrm[i], detail=bands)
        v.face(1, [(*neck[i], h), (*neck[j], h), (*crown[j], h + w * 2.4), (*crown[i], h + w * 2.4)], (nrm[i][0], nrm[i][1], -0.6))
    v.face(1, [(*c, h + w * 2.4) for c in crown], (0, 0, 1))
def bands(view, fc, rd, rgd, nc):                                      # rows of light up each tower's face
    pts = fc['pts']
    if fc['n'][1] > -0.5: return
    z0, z1 = pts[0][2], pts[2][2]
    for zz in np.arange(z0 + 3, z1 - 1, 3.2):
        f = (zz - z0) / (z1 - z0); xa = pts[0][0] + (pts[3][0] - pts[0][0]) * f; xb = pts[1][0] + (pts[2][0] - pts[1][0]) * f; y_ = pts[0][1] + (pts[3][1] - pts[0][1]) * f - 0.05
        q0, q1 = view.proj((xa + 0.3, y_, zz)), view.proj((xb - 0.3, y_, zz))
        rd.line([q0, q1], fill=(255, 104, 50, 255), width=max(1, S)); rgd.line([q0, q1], fill=(140, 34, 10), width=3 * S)
TOW = ((-30, 60, 58, 3.6), (30, 60, 58, 3.6), (-56, 92, 42, 3.0), (56, 92, 42, 3.0))
for cx, cy, h, w in TOW: tower(cx, cy, h, w)
def weave(view, fc, rd, rgd, nc):                                       # a woven banner: rows of triangles
    pts = fc['pts']; x0, x1 = pts[0][0], pts[1][0]; zt, zb = pts[3][2], pts[0][2]; y_ = pts[0][1] - 0.05
    n = 9; dz = (zt - zb) / n
    for k in range(n):
        za = zt - k * dz; cols = ((235, 72, 44), (150, 18, 40), (255, 45, 110))
        q = [view.proj((x0 + 0.1, y_, za - 0.15)), view.proj((x1 - 0.1, y_, za - 0.15)), view.proj(((x0 + x1) / 2, y_, za - dz + 0.15))]
        rd.polygon(q, fill=cols[k % 3] + (255,)); rgd.polygon(q, fill=dim(cols[k % 3], 0.35))
    q = [view.proj((x0, y_, zb)), view.proj(((x0 + x1) / 2, y_, zb - 2.0)), view.proj((x1, y_, zb))]
    rd.polygon(q, fill=(60, 10, 16, 255)); rd.line(q, fill=(255, 104, 60, 255), width=S)
for cx, cy, h, w in TOW[:2]:
    bw, ytop, ybot = w * 0.45, h - 2.0, h * 0.42
    yb = cy - w * (1 - 0.35 * 0.0) - 0.6
    v.face(2, [(cx - bw, yb, ybot), (cx + bw, yb, ybot), (cx + bw, yb, ytop), (cx - bw, yb, ytop)], (0, -1, 0), fill=(60, 10, 16), detail=weave)

# ---- the dais and its throne ----
DY = 14.0
for k in range(5):
    wx, dy = 15 - k * 2.2, 7 - k * 1.1
    v.box(2, -wx, wx, DY - dy, DY + dy, k * 1.2 - 3.0, (k + 1) * 1.2 - 3.0)
    v.faces[-4]['detail'] = (lambda kk: (lambda view, fc, rd, rgd, nc: (rd.line([view.proj(fc['pts'][3]), view.proj(fc['pts'][2])], fill=mix(hue(kk / 4), WHITE, 0.3) + (255,), width=2 * S), rgd.line([view.proj(fc['pts'][3]), view.proj(fc['pts'][2])], fill=hue(kk / 4), width=6 * S))))(k)
TZ = 3.0; TY = DY + 1.5
back = [(-2.2, 0), (-2.2, 3.4), (-3.2, 6.2), (-1.4, 5.0), (0, 7.4), (1.4, 5.0), (3.2, 6.2), (2.2, 3.4), (2.2, 0)]
v.face(2, [(x, TY + 0.6, TZ + z) for x, z in back], (0, -1, 0)); v.face(2, [(x, TY + 1.2, TZ + z) for x, z in back][::-1], (0, 1, 0))
v.box(2, -2.2, 2.2, TY - 2.0, TY + 0.6, TZ, TZ + 1.4)                  # the seat
for sx_ in (-2.2, 1.6): v.box(2, sx_, sx_ + 0.6, TY - 2.0, TY + 0.6, TZ + 1.4, TZ + 2.4)
v.render_faces(); ad, gd = v.ad, v.gd

# ---- a lane of fire bowls up to the dais ----
for yy in (-12.0, -4.0, 3.0):
    for sx_ in (-8.5, 8.5):
        v.rod(3, (sx_, yy, -3.0), (sx_, yy, -0.4), 0.18)
        v.cyl(3, (sx_, yy, -0.4), (sx_, yy, 0.25), 0.9, n=12)
v.render_faces(); ad, gd = v.ad, v.gd
rf = random.Random(7)
for yy in (-12.0, -4.0, 3.0):
    for sx_ in (-8.5, 8.5):
        q = P((sx_, yy, 0.25)); fw = v.px(0.85, (sx_, yy, 0)); fh = v.px(2.2, (sx_, yy, 0))
        hd.ellipse([q[0] - fw * 4, q[1] - fh * 2.2, q[0] + fw * 4, q[1] + fh], fill=(110, 26, 8))
        for k, (col, sc_) in enumerate((((200, 34, 22), 1.0), ((255, 84, 40), 0.7), ((255, 170, 120), 0.38))):
            pts = [(q[0] + fw * sc_ * math.sin(t) * (1 - (1 - math.cos(t)) / 2 * 0.0), q[1] - fh * sc_ * (0.5 - 0.5 * math.cos(t)) ** 0.6 * (1 if abs(math.sin(t)) > 0 else 1)) for t in np.linspace(0, 2 * math.pi, 40)]
            pts = [(q[0] + fw * sc_ * math.sin(t) * (1 - u), q[1] - fh * sc_ * u) for t, u in ((t, (1 - math.cos(t)) / 2) for t in np.linspace(-math.pi, math.pi, 40))]
            gd.polygon(pts, fill=dim(col, 0.6)); ad.polygon(pts, fill=col)
# ---- big acacias framing the near corners ----
for x, y, s_ in (((-52, 34, 2.4), (54, 40, 2.6)) if MODE == 'tall' else ((-62, 34, 2.2), (68, 34, 2.2))): acacia(x, y, s_)
ad, gd = v.ad, v.gd
# ---- soft beams from the sun down across the dais, embers in the air ----
beams = Image.new('RGB', (WS, HS)); bd = ImageDraw.Draw(beams)
for k in range(7):
    t = -0.42 + k * 0.14; L = sr * 6.5; wd = 0.035
    q = [sq, (sq[0] + L * math.sin(t - wd), sq[1] + L * math.cos(t - wd)), (sq[0] + L * math.sin(t + wd), sq[1] + L * math.cos(t + wd))]
    bd.polygon(q, fill=(95, 22, 10) if k % 2 else (75, 12, 18))
re = random.Random(55)
for k in range(140):
    x = re.uniform(-30, 30); y = re.uniform(-10, 40); z = re.uniform(0, 22) * re.random()
    q = P((x, y, z)); rr = max(1.0, v.px(0.09, (x, y, z)))
    col = (255, 120, 60) if re.random() < 0.6 else (255, 60, 90)
    gd.ellipse([q[0] - rr * 3, q[1] - rr * 3, q[0] + rr * 3, q[1] + rr * 3], fill=dim(col, 0.5)); ad.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=col)
v.tube([P((x, TY + 0.55, TZ + z)) for x, z in back], mix(PINK, RED, 0.5), 3, 10)
gq = P((0, TY + 0.5, TZ + 6.4)); gr = v.px(0.45, (0, TY, TZ))
gd.ellipse([gq[0] - gr, gq[1] - gr, gq[0] + gr, gq[1] + gr], fill=WHITE); ad.ellipse([gq[0] - gr * 0.6, gq[1] - gr * 0.6, gq[0] + gr * 0.6, gq[1] + gr * 0.6], fill=mix(PINK, WHITE, 0.6))
for cx, cy, h, w in TOW:
    q = P((cx, cy, h + w * 2.4 + 1.2)); rr = v.px(0.5, (cx, cy, h))
    gd.ellipse([q[0] - rr * 2, q[1] - rr * 2, q[0] + rr * 2, q[1] + rr * 2], fill=PINK); ad.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=mix(PINK, WHITE, 0.4))
# the polished floor gives back the dais, the throne and the towers
fa = np.asarray(v.art, np.float32); hzi = int(hz); band = fa[:hzi][::-1]
n_ = min(band.shape[0], fa.shape[0] - hzi)
rows = np.arange(n_)[:, None, None]; fade = 0.32 * np.exp(-rows / (0.35 * n_))
shift = (np.sin(rows[:, 0, 0] * 0.09) * 3 * S).astype(int)
refl = np.stack([np.roll(band[i], shift[i], axis=0) for i in range(n_)])
fa[hzi:hzi + n_] = np.maximum(fa[hzi:hzi + n_], refl * fade)
v.art = Image.fromarray(np.clip(fa, 0, 255).astype(np.uint8)); v.ad = ImageDraw.Draw(v.art)
out = v.render(halo=70)
out = ImageChops.add(out, beams.filter(ImageFilter.GaussianBlur(14 * S)))
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
TARGS = ('SUNTHRONE', 'Tektur%5Bwdth,wght%5D.ttf', 112, 90, 'stripe'); TKW = {'spacing': 8, 'variation': [100, 800]}
s, al, sh = g['title'](*TARGS, **TKW)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_SU.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('title', TARGS, TKW))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.2 + 0.8 * np.clip((xs_ - 1250) / 400, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'SU')
