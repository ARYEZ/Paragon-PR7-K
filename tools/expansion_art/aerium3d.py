# AERIUM's pictures in 3D (1.75.0, the owner's theme: Altered Carbon). Built in depth (neon3d.py): night above a sea of
# cloud, lit from below by Bay City's glow; the Meths' towers rising out of it, their tops lit, an air-car's light trail
# threading between them; over everything a cortical stack, a glowing disc above a column of vertebrae, like a second
# moon; on THE GRID the walkway out to the nearest tower. Our own design, not from any frame of the series. Kept clear
# of OFFWORLD's rain-and-neon street: this is above the clouds, cold and clean.
#
#   python3 -I tools/expansion_art/aerium3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -30.0, 44.0), (0.0, 100.0, 52.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 640, 550, 820)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 470, 2130, 360, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
hz = v.hz * S
R = random.Random(75)

def dot(p, r, col, layer=None):
    (layer or gd).ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)

# ---- the sky: deep night, a faint glow over the cloud tops, stars ----
for y in range(int(hz) + 1):
    t = max(0.0, min(1.0, (hz - y) / max(1, hz)))
    ad.line([(0, y), (WS, y)], fill=mix((70, 18, 40), (3, 1, 5), t ** 0.6))
ad.rectangle([0, hz, WS, HS], fill=(8, 2, 6))
for k in range(380):
    x = R.uniform(0, WS); y = R.uniform(0, hz * 0.8)
    dot((x, y), S * R.uniform(0.4, 1.2), mix(PINK, WHITE, R.uniform(0.4, 0.9)))

# ---- the stack: a glowing disc over a column of vertebrae, hung in the sky like a second moon ----
if MODE == 'tall':
    SC, SR = (WS * 0.74, HS * 0.27), 46 * S
else:
    SC, SR = (WS * 0.60, HS * 0.24), 34 * S
hd.ellipse([SC[0] - SR * 2.6, SC[1] - SR * 2.6, SC[0] + SR * 2.6, SC[1] + SR * 2.6], fill=(120, 30, 50))
ad.ellipse([SC[0] - SR, SC[1] - SR, SC[0] + SR, SC[1] + SR], fill=(18, 4, 10)); gd.ellipse([SC[0] - SR, SC[1] - SR, SC[0] + SR, SC[1] + SR], fill=(0, 0, 0))
v.tube([(SC[0] + SR * math.cos(a), SC[1] + SR * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 72)], mix(PINK, WHITE, 0.25), 1.6, 12)
for k, rr in enumerate((0.72, 0.46)):                                   # its inner rings
    v.tube([(SC[0] + SR * rr * math.cos(a), SC[1] + SR * rr * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 60)], dim(ORANGE if k else RED, 0.85), 1.0, 6)
dot(SC, SR * 0.16, mix(ORANGE, WHITE, 0.5))
for k in range(8):                                                      # the data lines round it
    a = 2 * math.pi * k / 8 + 0.2
    v.tube([(SC[0] + SR * 0.5 * math.cos(a), SC[1] + SR * 0.5 * math.sin(a)), (SC[0] + SR * 0.95 * math.cos(a), SC[1] + SR * 0.95 * math.sin(a))], dim(PINK, 0.6), 0.6, 3)
for k in range(7):                                                      # the vertebrae beneath it
    y_ = SC[1] + SR * (1.35 + 0.42 * k)
    w_ = SR * (0.55 - 0.035 * k)
    seg = [(SC[0] - w_, y_), (SC[0] + w_, y_), (SC[0] + w_ * 0.7, y_ + SR * 0.24), (SC[0] - w_ * 0.7, y_ + SR * 0.24)]
    ad.polygon(seg, fill=(16, 4, 9)); gd.polygon(seg, fill=(0, 0, 0))
    v.tube(seg + [seg[0]], dim(mix(PINK, ORANGE, k / 6), 0.8 - 0.06 * k), 0.8, 4)

# ---- the Meths' towers rising out of the cloud: slim, tall, their tops lit ----
def tower(x, y, top, w=9.0, col=PINK):
    cloud = 24.0
    base = [P((x - w / 2, y, cloud)), P((x + w / 2, y, cloud)), P((x + w / 2, y, top)), P((x - w / 2, y, top))]
    ad.polygon(base, fill=(14, 3, 8)); gd.polygon(base, fill=(0, 0, 0))
    v.tube([base[0], base[3]], dim(col, 0.75), 0.8, 4)
    v.tube([base[1], base[2]], dim(col, 0.55), 0.8, 4)
    # its crown: a lit band and a spire
    crown = [P((x - w * 0.7, y, top)), P((x + w * 0.7, y, top)), P((x + w * 0.45, y, top + 4.0)), P((x - w * 0.45, y, top + 4.0))]
    ad.polygon(crown, fill=(30, 8, 16)); gd.polygon(crown, fill=(0, 0, 0))
    v.tube(crown + [crown[0]], mix(col, WHITE, 0.3), 1.2, 8)
    v.line3d((x, y, top + 4.0), (x, y, top + 4.0 + w * 1.6), dim(ORANGE, 0.9), 0.7, 5)
    tip = P((x, y, top + 4.0 + w * 1.6)); dot(tip, 2.2 * S, mix(ORANGE, WHITE, 0.6))
    # windows in rows up its face
    z = cloud + 4.0
    while z < top - 2.0:
        for j in (-1, 0, 1):
            if R.random() < 0.45:
                q = P((x + j * w * 0.28, y - 0.2, z))
                r_ = max(0.6, v.px(0.7, (x, y, z)))
                gd.rectangle([q[0] - r_, q[1] - r_ * 0.5, q[0] + r_, q[1] + r_ * 0.5], fill=mix(ORANGE, WHITE, 0.3))
        z += 5.5

towers = [(-70, 200, 150, 16, PINK), (60, 170, 175, 18, RED), (130, 280, 210, 20, ORANGE), (-150, 320, 190, 20, RED),
          (-10, 380, 240, 24, PINK), (210, 430, 170, 18, PINK)]
if MODE == 'wide':
    towers += [(-230, 300, 110, 12, ORANGE), (-300, 420, 150, 15, PINK), (260, 380, 120, 13, RED), (330, 520, 170, 16, ORANGE)]
for t in sorted(towers, key=lambda s: -s[1]):
    tower(*t)

# ---- the sea of cloud, lit from beneath by Bay City (soft bands of glow, rough tops) ----
cloud = Image.new('RGB', v.art.size, (0, 0, 0))
cw, ch = cloud.size
cd = ImageDraw.Draw(cloud)
for k in range(3400):
    yy = 10 + 690 * R.random() ** 1.8
    p = P((R.uniform(-520, 520), yy, 24.0 + R.uniform(-3, 2)))
    if not (0 <= p[1] < ch):
        continue
    r_ = v.px(R.uniform(14, 34), (0, yy, 24.0))
    t = max(0.0, min(1.0, (p[1] - hz) / max(1.0, ch - hz)))
    col = mix((210, 70, 100), (120, 30, 55), 1.0 - t) if R.random() < 0.6 else mix((255, 120, 90), (150, 40, 60), 1.0 - t)
    cd.ellipse([p[0] - r_ * 1.8, p[1] - r_ * 0.45, p[0] + r_ * 1.8, p[1] + r_ * 0.45], fill=col)
# billows rising off the far cloud tops, round the towers' feet, hiding the edge of the sea
for k in range(260):
    yy = R.uniform(260, 760)
    zz = 24.0 + R.uniform(2, 22)
    p = P((R.uniform(-520, 520), yy, zz))
    if not (0 <= p[1] < ch):
        continue
    r_ = v.px(R.uniform(10, 26), (0, yy, zz))
    cd.ellipse([p[0] - r_ * 1.6, p[1] - r_ * 0.6, p[0] + r_ * 1.6, p[1] + r_ * 0.6], fill=mix((235, 110, 110), (160, 50, 70), R.random()))
cloud = cloud.filter(ImageFilter.GaussianBlur(5 * S))
ca = np.asarray(cloud, np.float32)
art = np.asarray(v.art, np.float32)
mask = np.clip(ca.max(axis=2, keepdims=True) / 70.0, 0, 1) ** 0.8
art = art * (1 - mask) + ca * 0.75
v.art = Image.fromarray(np.clip(art, 0, 255).astype(np.uint8))
glow = np.asarray(v.glow, np.float32) * (1 - mask * 0.8)
v.glow = Image.fromarray(np.clip(glow, 0, 255).astype(np.uint8))
v.ad = ImageDraw.Draw(v.art); v.gd = ImageDraw.Draw(v.glow)
ad, gd = v.ad, v.gd

# ---- an air-car's light trail threading between the towers ----
trail = [P((x, y, z)) for x, y, z in [(-320, 120, 70), (-200, 200, 100), (-90, 260, 150), (20, 300, 185), (120, 340, 160), (230, 390, 120), (400, 470, 150)]]
if MODE == 'wide':
    trail = trail[2:]   # clear of the title
v.tube(trail, ORANGE, 1.5, 10)
v.tube([(q[0], q[1] + 3 * S) for q in trail], dim(PINK, 0.8), 1.0, 7)
dot(trail[0], 3.5 * S, mix(ORANGE, WHITE, 0.6))

# ---- THE GRID: the walkway out over the cloud ----
for k in range(-6, 7):
    v.line3d((k * 2.0, -10.0, 34.0), (k * 2.0, 150, 34.0), dim(GRIDC, 0.6), 0.8, 3, steps=24, dimGlow=0.35)
yy = -10.0
while yy < 150:
    v.line3d((-12, yy, 34.0), (12, yy, 34.0), dim(GRIDC, 0.6), 0.8, 3, steps=24, dimGlow=0.35); yy += 2.0 * (1 + max(0.0, yy) / 25)

out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('AERIUM', 'JuliusSansOne-Regular.ttf', 150, 96, 'stripe', spacing=24)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_AE.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'AE')
