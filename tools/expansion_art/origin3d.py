# ORIGIN's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (back to where it began: the grid, a horizon, and one perfect saw wave of light running
# across it, its unison copies stacked softly behind it), now built in depth (neon3d.py): the saw wave a wall of light
# standing on the grid, its detuned copies one behind the other towards the horizon, a low sun behind them.
#
#   python3 -I tools/expansion_art/origin3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -30.0, 11.0), (0.0, 100.0, 2.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 760, 550, 700)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 420, 2130, 200, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
hz = P((0, 5000, 0))[1]
for y in range(HS):                                                    # the sky, red at the horizon, black above
    t = max(0.0, min(1.0, (hz - y) / (hz + 1)))
    ad.line([(0, y), (WS, y)], fill=mix((70, 10, 30), (4, 0, 4), t ** 0.42) if y < hz else (6, 1, 4))
rs = random.Random(5)
for _ in range(int(600 * WS / 2200)):
    x, y = rs.uniform(0, WS), rs.uniform(0, hz - 80 * S); ad.point((x, y), fill=dim((255, 220, 210), rs.uniform(0.3, 1)))
hd.ellipse([WS / 2 - 450 * S, hz - 150 * S, WS / 2 + 450 * S, hz + 150 * S], fill=(110, 30, 40))
sq = P((0, 3000, 120)); sr = v.px(420, (0, 3000, 0))                    # a low sun on the horizon, cut by bands
for y in range(int(sq[1] - sr), int(hz)):
    if y > sq[1] and (y - int(sq[1])) // max(1, int(sr / 9)) % 2 == 1: continue
    w_ = math.sqrt(max(0, sr * sr - (y - sq[1]) ** 2)); t = (y - (sq[1] - sr)) / (2 * sr)
    ad.line([(sq[0] - w_, y), (sq[0] + w_, y)], fill=mix(ORANGE, PINK, min(1, t)))
DC, DR = np.array((0, 900, -80.0)), 1500.0                              # a faint grid arching over the sky
for k in range(2, 12):
    lat = k / 24 * math.pi
    pts = [P(DC + DR * np.array((math.cos(lat) * math.cos(t_), math.cos(lat) * math.sin(t_), math.sin(lat)))) for t_ in np.linspace(math.pi * 0.05, math.pi * 0.95, 80)]
    pts = [q for q in pts if q[1] < hz]
    if len(pts) > 1: v.tube(pts, dim(PINK, 0.12), 0.7, 3, 0.25)
for k in range(-10, 11):
    th = math.pi / 2 + k * 0.1
    pts = [P(DC + DR * np.array((math.cos(l_) * math.cos(th), math.cos(l_) * math.sin(th), math.sin(l_)))) for l_ in np.linspace(0.08, math.pi / 2, 50)]
    pts = [q for q in pts if q[1] < hz and -400 * S < q[0] < WS + 400 * S]
    if len(pts) > 1: v.tube(pts, dim(PINK, 0.12), 0.7, 3, 0.25)
ad, gd = v.ad, v.gd
hd.ellipse([sq[0] - sr * 1.6, sq[1] - sr * 1.6, sq[0] + sr * 1.6, sq[1] + sr * 1.6], fill=(90, 26, 30))
ad.rectangle([0, hz, WS, HS], fill=(6, 1, 4))
rm = random.Random(12)
for side in (-1, 1):                                                   # distant wireframe mountains either side of the sun
    xs_ = np.linspace(170, 1500, 15); peaks = [(side * x, 2200, (rm.uniform(160, 380) if i % 2 else rm.uniform(30, 110)) * (1 - 0.3 * (x - 170) / 1330)) for i, x in enumerate(xs_)]
    ridge = [P(p) for p in peaks]; base_ = [P((side * x, 2200, 0)) for x in xs_]
    ad.polygon(ridge + base_[::-1], fill=(10, 2, 6)); gd.polygon(ridge + base_[::-1], fill=(0, 0, 0))
    v.tube(ridge, dim(mix(PINK, ORANGE, 0.5 + 0.3 * side), 0.75), 1.2, 5)
    for i in range(1, len(peaks) - 1, 2):                              # the wire ribs down each peak
        for f_ in (0.35, 0.7):
            a_ = peaks[i]; b_ = (a_[0] + side * 30 * f_, 2200 - 200 * f_, a_[2] * (1 - f_))
            v.line3d(a_, (a_[0] - side * 25, 2200, 0), dim(PINK, 0.3), 0.8, 2, steps=6, dimGlow=0.4)

for k in range(-80, 81):                                              # the grid floor
    v.line3d((k * 3, -20, 0), (k * 6, 3000, 0), dim(GRIDC, 0.55), 1, 3, steps=60, dimGlow=0.5)
z_ = -20.0
while z_ < 3000:
    v.line3d((-260, z_, 0), (260, z_, 0), dim(GRIDC, 0.55), 1, 3, steps=4, dimGlow=0.5); z_ += 3 * (1 + max(0, z_) / 60)

def saw(y0, amp, period, phase, base, col, w, gw):
    pts = []; x = -140 - period * phase
    while x < 140:
        pts += [(x, y0, base), (x + period, y0, base + 2 * amp), (x + period, y0, base)]; x += period
    return pts
for name_, yb, amp_, per_, lift in (('square', 700, 34, 110, 0.12), ('triangle', 900, 40, 140, 0.2), ('sine', 1100, 46, 170, 0.28)):   # the other basic waves, faint, far behind
    xs2 = np.linspace(-260, 260, 600); ph = xs2 * yb / 260 / per_
    if name_ == 'sine': zz = np.sin(2 * math.pi * ph)
    elif name_ == 'square': zz = np.where((ph % 1) < 0.5, 1.0, -1.0)
    else: zz = 4 * np.abs((ph % 1) - 0.5) - 1
    v.tube([P((x * yb / 260, yb, lift * yb + amp_ * (1 + z))) for x, z in zip(xs2, zz)], dim(hue(0.3 + 0.4 * (yb - 700) / 400), 0.2), 1, 4, 0.3)
for k in range(6, -1, -1):                                             # the unison copies behind, detuned, then the wave
    t = k / 6; y0 = 6 + 9 * k + 2.5 * k * k; per = 12 * (1 + 0.04 * (k - 3)); col = dim(hue(t), 0.3 + 0.7 * (1 - t) ** 2)
    pts = saw(y0, 5.6 if k == 0 else 4.2, per, 0.13 * k, 0.4, col, 1, 1)
    for j in range(1, 7):                                              # its trail: sweeping towards us
        v.tube([P((x, y + j * 0.9, z)) for x, y, z in pts], dim(col, 0.32 * (1 - j / 7)), 1, 3, 0.25)
    wall = Image.new('L', (WS, HS)); wd = ImageDraw.Draw(wall)         # a faint curtain of light under each tooth
    for i in range(0, len(pts) - 2, 3):
        a_, b_, c_ = pts[i], pts[i + 1], pts[i + 2]
        wd.polygon([P(a_), P(b_), P(c_)], fill=int(70 * (1 - t) + 20))
    wall = wall.filter(ImageFilter.GaussianBlur(2 * S))
    v.art = ImageChops.add(v.art, Image.merge('RGB', [wall.point(lambda c, m=m: int(c * m)) for m in (col[0] / 255, col[1] / 255, col[2] / 255)]))
    v.ad = ImageDraw.Draw(v.art)
    v.tube([P(p) for p in pts], col, 1 if k else 3, 4 if k else 12)
    for i in range(2, len(pts), 3):                                    # a ripple on the grid where each drop lands
        cx_, cy_, _ = pts[i]
        if abs(cx_) > 120: continue
        for rr in (0.9, 1.9, 3.0):
            v.tube([P((cx_ + rr * math.cos(a_), cy_ + rr * math.sin(a_), 0.02)) for a_ in np.linspace(0, 2 * math.pi, 40)], dim(col, 0.6 * (1.15 - rr / 3)), 1, 4, 0.5)
ad, gd = v.ad, v.gd
out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('ORIGIN', 'Outfit%5Bwght%5D.ttf', 150, 110, 'tube', spacing=40, variation=[300])
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_OG.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('title', ('ORIGIN', 'Outfit%5Bwght%5D.ttf', 150, 110, 'tube'), {'spacing': 40, 'variation': [300]}))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.2 + 0.8 * np.clip((xs_ - 1250) / 400, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'OG')
