# SEVERED's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (a vast empty office floor, carpet tiles running away, fluorescent panels overhead, and in
# the middle of it all one island of four desks, each with an old terminal glowing; the title in a terminal's type),
# now built in depth (neon3d.py): the ceiling's panels in rows to the far wall, the carpet's grid, the island solid:
# a cross of low partitions, four desks on legs, a chair at each, boxy terminals with screens of rows of numbers, a
# pool of light on the carpet under it. Our own design: no series' company, departments, people or symbols.
#
#   python3 -I tools/expansion_art/severed3d.py <fonts folder> <out folder> [tall|wide]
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
PINK, RED, ORANGE, GRIDC = g['PINK'], g['RED'], g['ORANGE'], g['GRIDC']

CAM, TARGET = (0.0, 0.0, 4.4), (0.0, 10.0, 0.4)           # looking down on the island from above head height
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 1000, 550, 690)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 620, 2330, 330, hue0=0.55)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
CEIL = 7.5; ISL = np.array((0.0, 8.0))                    # the ceiling's height; the island's centre on the floor
XW = 60.0 if MODE == 'tall' else 140.0

for y in range(HS): ad.line([(0, y), (WS, y)], fill=(8, 2, 5))

rl = random.Random(12)
# ---- the ceiling: fluorescent panels in rows running to the far wall ----
for row in range(40):
    y = 4.0 + row * 2.4
    if y > 100: break
    for col in range(-int(XW / 3), int(XW / 3) + 1):
        x = col * 3.0
        q = [P((x - 0.6, y - 0.3, CEIL)), P((x + 0.6, y - 0.3, CEIL)), P((x + 0.6, y + 0.3, CEIL)), P((x - 0.6, y + 0.3, CEIL))]
        if max(p[0] for p in q) < 0 or min(p[0] for p in q) > WS: continue
        dead = rl.random()
        if dead < 0.07: continue                                   # a few panels dead
        b = (0.25 + 0.6 * min(1.0, 14 / y) ** 0.6) * (0.3 if dead < 0.1 else 1.0)   # and a few failing
        c = mix(mix(PINK, WHITE, 0.55), v.neon(q[0][0]), 0.25)
        gd.polygon(q, fill=dim(c, b * 0.7)); ad.polygon(q, fill=dim(c, b))
wall = [P((-XW, 100, 0)), P((XW, 100, 0)), P((XW, 100, CEIL)), P((-XW, 100, CEIL))]
ad.polygon(wall, fill=(14, 4, 8))
door = [P((-1.6, 100, 0)), P((1.6, 100, 0)), P((1.6, 100, 3.2)), P((-1.6, 100, 3.2))]   # the way out: a lit doorway, its doors apart
hd.polygon([P((-6, 100, 0)), P((6, 100, 0)), P((6, 100, 6)), P((-6, 100, 6))], fill=(120, 40, 40))
gd.polygon(door, fill=(255, 150, 140)); ad.polygon(door, fill=(255, 225, 215))
ad.line([P((0, 100, 0)), P((0, 100, 3.2))], fill=(40, 10, 16), width=S)
for x_ in (-1.6, 1.6): v.line3d((x_, 100, 0), (x_, 100, 3.2), ORANGE, 1.4, 5)
v.line3d((-1.6, 100, 3.2), (1.6, 100, 3.2), ORANGE, 1.4, 5)
glow_ = [P((-1.6, 100, 0)), P((1.6, 100, 0)), P((3.5, 60, 0)), P((-3.5, 60, 0))]
gd.polygon(glow_, fill=(50, 16, 16))
v.line3d((-XW, 100, CEIL), (XW, 100, CEIL), dim(PINK, 0.3), 1, 3)
v.line3d((-XW, 100, 0), (XW, 100, 0), dim(PINK, 0.45), 1, 5)          # the far wall's foot, where the carpet ends

# ---- the carpet: tiles in a grid to the far wall ----
for i in range(-int(XW), int(XW) + 1, 2):
    v.line3d((i, 2.0, 0), (i, 100, 0), dim(GRIDC, 0.4), 1.0, 2, steps=40, dimGlow=0.4)
for y in np.arange(2.0, 100, 2.0):
    v.line3d((-XW, y, 0), (XW, y, 0), dim(GRIDC, 0.32 + 0.3 * min(1, 8 / y)), 1.0, 2, dimGlow=0.35)
path = [P((-1.0, 1.0, 0)), P((1.0, 1.0, 0)), P((1.0, ISL[1] - 2.6, 0)), P((-1.0, ISL[1] - 2.6, 0))]   # a path of lighter tiles to the island
ad.polygon(path, fill=(26, 8, 12))
for y in np.arange(2.0, ISL[1] - 2.5, 1.0):
    v.line3d((-1.0, y, 0.01), (1.0, y, 0.01), dim(GRIDC, 0.75), 1.0, 3, dimGlow=0.5)
for x_ in (-1.0, 0.0, 1.0):
    v.line3d((x_, 1.0, 0.01), (x_, ISL[1] - 2.6, 0.01), dim(GRIDC, 0.85), 1.2, 4, dimGlow=0.6)
pool = [P((ISL[0] + 4.2 * math.cos(a), ISL[1] + 3.2 * math.sin(a), 0)) for a in np.linspace(0, 2 * math.pi, 50)]
hd.polygon(pool, fill=(60, 20, 26)); gd.polygon(pool, fill=(22, 7, 9))

# ---- the island: a cross of partitions, four desks, a chair at each, a terminal on each desk ----
cx, cy = ISL
v.box(3, cx - 3.0, cx + 3.0, cy - 0.03, cy + 0.03, 0, 1.15)                # partitions
v.box(3, cx - 0.03, cx + 0.03, cy - 2.4, cy + 2.4, 0, 1.15)
screens = []
for sx in (-1, 1):
    for sy in (-1, 1):
        dx, dy = cx + sx * 1.5, cy + sy * 1.2                 # each desk's centre
        v.box(3, dx - 1.2, dx + 1.2, dy - 0.55, dy + 0.55, 0.72, 0.78)     # the top
        for lx in (-1.1, 1.1):
            for ly in (-0.45, 0.45):
                v.rod(3, (dx + lx, dy + ly, 0), (dx + lx, dy + ly, 0.72), 0.03)
        # the terminal faces the worker, who sits on the open side (away from the partition along x)
        face = sy                                               # its screen looks at the worker, on the open side
        tx, ty = dx + sx * 0.25, dy - sy * 0.15
        v.box(3, tx - 0.24, tx + 0.24, ty - 0.22, ty + 0.22, 0.78, 1.18)    # a boxy old monitor
        v.box(3, tx - 0.28, tx + 0.28, ty + 0.42 * face - 0.12, ty + 0.42 * face + 0.12, 0.78, 0.82)   # its keyboard
        sy_ = ty + face * 0.225
        screens.append([(tx - 0.18, sy_, 0.84), (tx + 0.18, sy_, 0.84), (tx + 0.18, sy_, 1.12), (tx - 0.18, sy_, 1.12), face])
        chx, chy = dx + sx * 0.1, dy + sy * 0.95                # a chair on the open side
        v.box(3, chx - 0.24, chx + 0.24, chy - 0.24, chy + 0.24, 0.42, 0.48)
        v.box(3, chx - 0.24, chx + 0.24, chy + sy * 0.22 - 0.03, chy + sy * 0.22 + 0.03, 0.48, 0.95)
        v.rod(3, (chx, chy, 0.05), (chx, chy, 0.42), 0.035)
wx, wy = cx - 1.5 - 0.1, cy + 1.2 + 0.85                    # a lone worker at the far-left desk, facing us over his screen
v.box(3, wx - 0.2, wx + 0.2, wy - 0.12, wy + 0.12, 0.5, 1.12)            # his torso
v.box(3, wx - 0.24, wx + 0.24, wy - 0.13, wy + 0.13, 1.0, 1.16)          # shoulders
v.sphere(3, (wx, wy - 0.02, 1.32), 0.12, n=6)                            # his head
for sx_ in (-1, 1):
    v.boxAlong(3, (wx + sx_ * 0.22, wy, 1.1), (wx + sx_ * 0.16, wy - 0.42, 0.86), 0.09, 0.09)   # arms to the keys
A = v.render_faces(); ad, gd = v.ad, v.gd
rs = random.Random(75)
for pts in screens:                                            # screens: lit, with rows of numbers (only those facing us show)
    face = pts[4]; q = [P(p) for p in pts[:4]]
    if face > 0: continue                                      # facing away: only its glow shows
    gd.polygon(q, fill=(255, 80, 55)); ad.polygon(q, fill=(200, 62, 44))
    for j in range(5):
        z = 1.08 - j * 0.05; x0 = pts[0][0] + 0.03
        a_, b_ = P((x0, pts[0][1] - 0.005, z)), P((x0 + rs.uniform(0.12, 0.3), pts[0][1] - 0.005, z))
        ad.line([a_, b_], fill=(255, 190, 150), width=max(1, int(1.2 * S)))
for pts in screens:                                            # every terminal throws its light up onto its desk
    p = np.mean(pts[:4], 0); q = P(p); rr = v.px(0.9, p)
    hd.ellipse([q[0] - rr * 1.3, q[1] - rr * 1.3, q[0] + rr * 1.3, q[1] + rr * 1.3], fill=(130, 50, 34))
    gd.ellipse([q[0] - rr * 0.3, q[1] - rr * 0.2, q[0] + rr * 0.3, q[1] + rr * 0.2], fill=(70, 26, 18))
fq = P((wx, wy - 0.13, 1.25)); fr_ = v.px(0.35, (wx, wy, 1.2))          # his screen's light on his face
hd.ellipse([fq[0] - fr_ * 2, fq[1] - fr_ * 2, fq[0] + fr_ * 2, fq[1] + fr_ * 2], fill=(110, 40, 30))
gd.ellipse([fq[0] - fr_ * 0.5, fq[1] - fr_ * 0.6, fq[0] + fr_ * 0.5, fq[1] + fr_ * 0.4], fill=(120, 40, 30))
out = v.render()
oa = np.asarray(out, np.float32)

# ---- a glossy floor: the island and the ceiling's lights mirrored in the carpet, faintly ----
cyS = int(v.CY + v.FOC * 0)                                   # (the horizon row)
hzr = int(v.hz * S)
rows = np.clip(2 * hzr - np.arange(HS), 0, HS - 1)
fade = np.clip((np.arange(HS) - hzr) / (HS - hzr), 0, 1)[:, None, None]
pass
scene = Image.fromarray(np.clip(oa, 0, 255).astype(np.uint8)).resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('SEVERED', 'IBMPlexMono-Regular.ttf', 140, 130, 'terminal', spacing=16)
# (the owner's ask) the title cut in half: sliced on a slight diagonal through its middle, the top half slid left, the
# bottom right, a thin gap between, a hot line along the cut where the blade went through
ys_, xs_ = np.nonzero(al > 0.2); ty0, ty1, tx0, tx1 = ys_.min(), ys_.max(), xs_.min(), xs_.max()
yy, xx = np.mgrid[0:al.shape[0], 0:al.shape[1]]
cutY = (ty0 + ty1) / 2 + 3 + (xx - (tx0 + tx1) / 2) * -0.035      # the cut's line, rising gently to the right
d = yy - cutY
top, bot, gap, DX = d < -2.5, d > 2.5, 3, 7
def cut(arr):
    m = (lambda q: q[..., None]) if arr.ndim == 3 else (lambda q: q)
    return np.roll(np.where(m(top), arr, 0), -DX, axis=1) + np.roll(np.where(m(bot), arr, 0), DX - 1, axis=1)
s, al = cut(s), cut(al)
line = np.exp(-(d / 1.2) ** 2) * np.clip(1 - np.abs(xx - (tx0 + tx1) / 2) / ((tx1 - tx0) * 0.62), 0, 1) ** 0.7
glowL = np.exp(-(d / 7.0) ** 2) * np.clip(1 - np.abs(xx - (tx0 + tx1) / 2) / ((tx1 - tx0) * 0.6), 0, 1)
hot = np.array((255, 70, 70), np.float32) * (glowL * 0.7)[..., None] + np.array((255, 215, 200), np.float32) * line[..., None]
s = 255 - (255 - s) * (255 - np.clip(hot, 0, 255)) / 255
al = np.maximum(al, np.clip(line + glowL * 0.6, 0, 1))
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_SV.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'SV')
