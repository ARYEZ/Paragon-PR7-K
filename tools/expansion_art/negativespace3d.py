# NEGATIVE SPACE's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND;
# NEGATIVE SPACE last, after the owner first kept its flat picture): the picture as approved (almost nothing: a
# piano's keys running away into the dark, one key lit, dust in a single beam of light), now built in depth
# (neon3d.py): every key solid, the white keys and the raised black ones, the key slip and the fallboard, one key
# pressed down and glowing, the beam falling on it through the dark.
# Our own design: no show, composer or library named.
#
#   python3 -I tools/expansion_art/negativespace3d.py <fonts folder> <out folder> [tall|wide]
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

# the keyboard runs along +y; a white key is 1 wide, 6.2 deep (x: 0 at its front), 1 tall
CAM, TARGET = (-8.0, -3.0, 8.5), (4.0, 16.0, 0.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 700, 520, 780)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 480, 1980, 330, hue0=0.55)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
for y in range(HS):                                          # an even dark
    t = y / HS; ad.line([(0, y), (WS, y)], fill=mix((10, 1, 4), (3, 0, 2), abs(t - 0.55) * 1.6))

NW, LIT = 52, 7                                              # white keys; the one pressed (from our end)
KD, BD = 6.2, 3.9                                            # depths of a white and a black key
BLACK = {0, 1, 3, 4, 5}                                      # a black key after these white keys in each octave (A A# B C C# ...)
start = 5                                                    # the near end begins on a C
for i in range(NW):
    y0, y1 = i + 0.05, i + 0.95
    if i == LIT:
        v.box(5, 0.0, KD, y0, y1, 0.0, 0.62, fill=(90, 14, 34))
    else:
        v.box(5, 0.0, KD, y0, y1, 0.0, 1.0)
    if (i + start) % 7 in (0, 1, 3, 4, 5) and i < NW - 1:
        yc = i + 1.0
        v.box(5, KD - BD, KD, yc - 0.3, yc + 0.3, 1.0, 1.85)
v.box(4, KD, KD + 1.4, -0.4, NW + 0.4, 0.0, 3.2)             # the fallboard's rail behind the keys
v.box(4, -0.5, 0.0, -0.4, NW + 0.4, -0.7, 0.55)               # the key slip in front
v.box(4, -0.5, KD + 1.4, -1.6, -0.4, -0.7, 2.4)               # the cheek block at our end
mask = v.render_faces(); ad, gd = v.ad, v.gd

# the pressed key's light, the beam falling on it, dust in it
yl = LIT + 0.5
top = P((KD * 0.5, yl, 0.63)); frontq = [P((0.0, LIT + 0.05, 0.62)), P((0.0, LIT + 0.95, 0.62)), P((KD, LIT + 0.95, 0.62)), P((KD, LIT + 0.05, 0.62))]
gd.polygon(frontq, fill=(230, 30, 44)); ad.polygon(frontq, fill=(190, 30, 44))
beamTop = P((KD * 0.5 + 14.0, yl + 10.0, 40.0))
beam = Image.new('RGB', (WS, HS)); bd = ImageDraw.Draw(beam)
bw = v.px(1.0, (KD * 0.5, yl, 0))
for k in range(12):
    t = k / 11; w_ = bw * (0.6 + 1.6 * t)
    bd.polygon([(beamTop[0] - w_ * 0.25, beamTop[1]), (beamTop[0] + w_ * 0.25, beamTop[1]), (top[0] + w_, top[1]), (top[0] - w_, top[1])],
               fill=dim((170, 34, 50), 0.2))
hd.ellipse([top[0] - bw * 4, top[1] - bw * 1.4, top[0] + bw * 4, top[1] + bw * 1.4], fill=(110, 20, 40))
rd = random.Random(51)
for _ in range(320 if MODE == 'tall' else 260):
    t = rd.random(); cxp = beamTop[0] + (top[0] - beamTop[0]) * t; cyp = beamTop[1] + (top[1] - beamTop[1]) * t
    w_ = bw * (0.25 + 1.4 * t) * rd.uniform(-1, 1)
    q_ = (cxp + w_, cyp + rd.uniform(-6, 6) * S); ds = rd.choice((1, 1, 2)) * S * 0.6
    ad.ellipse([q_[0] - ds, q_[1] - ds, q_[0] + ds, q_[1] + ds], fill=dim(mix(WHITE, PINK, 0.3), rd.uniform(0.3, 0.9)))
out = v.render(halo=90)
# the keys run away into the dark: fading along the keyboard, from its near end to its far one
nearP = np.array(P((KD * 0.5, 0.0, 0.5))); farP = np.array(P((KD * 0.5, NW, 0.5)))
yy_, xx_ = np.mgrid[0:HS, 0:WS]; ax_ = farP - nearP
tt = np.clip(((xx_ - nearP[0]) * ax_[0] + (yy_ - nearP[1]) * ax_[1]) / (ax_ @ ax_), 0, 1)
oa = np.asarray(out, np.float32) * (0.12 + 0.88 * (1 - tt) ** 1.1)[..., None]
keyL = Image.new('RGB', (WS, HS)); kd_ = ImageDraw.Draw(keyL); kd_.polygon(frontq, fill=(255, 40, 56))      # the pressed key, kept bright
oa = oa + np.asarray(keyL.filter(ImageFilter.GaussianBlur(10 * S)), np.float32) * 0.9 + np.asarray(keyL.filter(ImageFilter.GaussianBlur(40 * S)), np.float32) * 0.8
oa = oa + np.asarray(keyL, np.float32) * 0.35
out = Image.fromarray(np.clip(oa, 0, 255).astype(np.uint8))
out = ImageChops.add(out, beam.filter(ImageFilter.GaussianBlur(10 * S)))
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
TARGS = ('NEGATIVE SPACE', 'Raleway%5Bwght%5D.ttf', 84, 170, 'clean'); TKW = {'spacing': 18, 'variation': [200]}
s, al, sh = g['title'](*TARGS, **TKW)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_NS.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('title', TARGS, TKW))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.2 + 0.8 * np.clip((xs_ - 1250) / 400, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'NS')
