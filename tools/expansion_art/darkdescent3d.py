# DARK DESCENT's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (a buried silo: floor after floor of a vast round shaft going down into the dark, the
# lights of each level fading, a spiral stair winding down through them), now built in depth (neon3d.py): seen from
# the rim, looking down the shaft past ledge after ledge round its wall, lit rooms in the wall at every level, the
# spiral stair round its central column vanishing into the dark. Our own silo: no series' set or shot copied. The lone
# figure is left out; a lamp on the stair stands for them.
#
#   python3 -I tools/expansion_art/darkdescent3d.py <fonts folder> <out folder> [tall|wide]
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




CAM, TARGET = (0.0, -16.0, 40.0), (0.0, 3.0, -70.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 920, 550, 840)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 420, 2130, 290, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
for y in range(HS): ad.line([(0, y), (WS, y)], fill=(4, 0, 3))
R, LV, DZ, NL = 20.0, 12.0, 12.0, 11                                  # shaft radius, level height, levels
def ang(k, n): return 2 * math.pi * k / n

# ---- the ground round the rim ----
for rr in (23.0, 27.0):                                              # concrete rings round the rim
    v.tube([P((rr * math.cos(a), rr * math.sin(a), 0)) for a in np.linspace(0, 2 * math.pi, 120)], dim(RED, 0.4), 1.0, 3)
for k in range(36):
    a = ang(k, 36); v.line3d((20.5 * math.cos(a), 20.5 * math.sin(a), 0), (27 * math.cos(a), 27 * math.sin(a), 0), dim(RED, 0.3), 0.9, 2, steps=4)

# ---- the shaft, level by level, deepest first so the nearer cover it ----
LAMP = None
for lv in range(NL - 1, -1, -1):
    z0 = -lv * LV; z1 = z0 - LV; fade = max(0.08, 1 - lv / (NL - 1.5))
    for k in range(40):                                                 # the wall, its inside facing us
        a0, a1 = ang(k, 40), ang(k + 1, 40); am = (a0 + a1) / 2
        v.face(2, [(R * math.cos(a1), R * math.sin(a1), z0), (R * math.cos(a0), R * math.sin(a0), z0), (R * math.cos(a0), R * math.sin(a0), z1), (R * math.cos(a1), R * math.sin(a1), z1)], (-math.cos(am), -math.sin(am), 0), fill=(10, 2, 6), seams=False)
    for k in range(40):                                                 # the ledge round it
        a0, a1 = ang(k, 40), ang(k + 1, 40)
        v.face(3, [(15 * math.cos(a0), 15 * math.sin(a0), z1 + 0.6), (R * math.cos(a0), R * math.sin(a0), z1 + 0.6), (R * math.cos(a1), R * math.sin(a1), z1 + 0.6), (15 * math.cos(a1), 15 * math.sin(a1), z1 + 0.6)], (0, 0, 1), fill=(14, 3, 8), seams=False)
    v.cyl(4, (0, 0, z1), (0, 0, z0 + (1.2 if lv == 0 else 0)), 3.0, n=16, caps=(lv == 0), fill=(12, 3, 7))   # the central column
    for k in range(18):                                                 # the stair's treads, winding down round it
        a = ang(k, 18) + lv * 2 * math.pi * 0.0; z = z0 - LV * k / 18
        p0 = (3.0 * math.cos(a), 3.0 * math.sin(a), z); p1 = (7.5 * math.cos(a), 7.5 * math.sin(a), z)
        v.boxAlong(5, p0, p1, 1.3, 0.3, fill=(16, 4, 9))
    v.render_faces(); ad, gd = v.ad, v.gd
    col = dim(hue(lv / (NL - 1)), 0.25 + 0.75 * fade)
    v.tube([P((15.2 * math.cos(a), 15.2 * math.sin(a), z1 + 1.6)) for a in np.linspace(0, 2 * math.pi, 90)], col, 1.2 + fade, 3 + 4 * fade)   # the ledge's rail
    v.tube([P((15 * math.cos(a), 15 * math.sin(a), z1 + 0.6)) for a in np.linspace(0, 2 * math.pi, 90)], dim(col, 0.6), 1.0, 2 + 2 * fade)
    rw = random.Random(100 + lv)
    for k in range(24):                                                 # lit rooms in the wall
        if rw.random() < 0.35: continue
        a = ang(k, 24) + 0.1; ca, sa = math.cos(a), math.sin(a); da = 0.06
        q = [P((R * 0.995 * math.cos(a - da), R * 0.995 * math.sin(a - da), z1 + 3)), P((R * 0.995 * math.cos(a + da), R * 0.995 * math.sin(a + da), z1 + 3)),
             P((R * 0.995 * math.cos(a + da), R * 0.995 * math.sin(a + da), z1 + 6.5)), P((R * 0.995 * math.cos(a - da), R * 0.995 * math.sin(a - da), z1 + 6.5))]
        if v.depth((R * ca, R * sa, z1 + 4)) < 1: continue
        if (ca * 0 + sa * 1) < -0.35: continue                          # the near side's rooms face away
        ad.polygon(q, fill=dim(ORANGE, 0.15 + 0.55 * fade)); gd.polygon(q, fill=dim(ORANGE, 0.3 * fade))
    hp = [P((7.4 * math.cos(a), 7.4 * math.sin(a), z0 - LV * a / (2 * math.pi) + 1.1)) for a in np.linspace(0, 2 * math.pi, 60)]
    v.tube(hp, dim(mix(PINK, WHITE, 0.25), 0.3 + 0.7 * fade), 1.0 + 0.6 * fade, 3 + 3 * fade)   # the stair's rail
    if lv == 1: LAMP = P((7.0 * math.cos(2.2), 7.0 * math.sin(2.2), z0 - LV * 2.2 / (2 * math.pi) + 1.6))
v.tube([P((R * math.cos(a), R * math.sin(a), 0.05)) for a in np.linspace(0, 2 * math.pi, 120)], dim(ORANGE, 0.9), 2.2, 9)   # the rim
lq = LAMP; hd.ellipse([lq[0] - 60 * S, lq[1] - 60 * S, lq[0] + 60 * S, lq[1] + 60 * S], fill=(200, 130, 70))
gd.ellipse([lq[0] - 6 * S, lq[1] - 6 * S, lq[0] + 6 * S, lq[1] + 6 * S], fill=(255, 220, 170)); ad.ellipse([lq[0] - 3 * S, lq[1] - 3 * S, lq[0] + 3 * S, lq[1] + 3 * S], fill=(255, 235, 200))
out = v.render()
bq = P((0, 0, -NL * LV))                                               # the dark swallowing the bottom
yy, xx = np.mgrid[0:HS, 0:WS]; d = np.hypot(xx - bq[0], yy - bq[1]) / (v.px(R, (0, 0, -NL * LV)) * 2.2)
dark = np.clip(0.25 + 0.75 * d, 0, 1)[..., None]
out = Image.fromarray((np.asarray(out, np.float32) * dark).astype(np.uint8))
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('DARK DESCENT', 'ShareTechMono-Regular.ttf', 112, 90, 'terminal', spacing=8)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_DK.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.2 + 0.8 * np.clip((xs_ - 1300) / 400, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'DK')
