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
for k in range(16):                                                  # emergency lights on the floor round the rim
    a = ang(k, 16) + 0.1; q = P((25 * math.cos(a), 25 * math.sin(a), 0.1))
    gd.ellipse([q[0] - 4 * S, q[1] - 4 * S, q[0] + 4 * S, q[1] + 4 * S], fill=(220, 30, 30)); ad.ellipse([q[0] - 1.5 * S, q[1] - 1.5 * S, q[0] + 1.5 * S, q[1] + 1.5 * S], fill=(255, 120, 110))

# ---- the shaft, level by level, deepest first so the nearer cover it ----
LAMP = None; LAMPS = []; LAMPAT = {1: 2.2, 3: 4.1, 5: 0.9, 7: 5.3, 9: 3.0}
SCREEN = (math.pi / 2 - 0.42, math.pi / 2 + 0.42)
from PIL import ImageFont
NUMF = os.path.join(FONTS, 'ShareTechMono-Regular.ttf')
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
        a = ang(k, 24) + 0.1
        if lv == 0 and SCREEN[0] - 0.15 < a < SCREEN[1] + 0.15: continue
        ca, sa = math.cos(a), math.sin(a); da = 0.06
        q = [P((R * 0.995 * math.cos(a - da), R * 0.995 * math.sin(a - da), z1 + 3)), P((R * 0.995 * math.cos(a + da), R * 0.995 * math.sin(a + da), z1 + 3)),
             P((R * 0.995 * math.cos(a + da), R * 0.995 * math.sin(a + da), z1 + 6.5)), P((R * 0.995 * math.cos(a - da), R * 0.995 * math.sin(a - da), z1 + 6.5))]
        if v.depth((R * ca, R * sa, z1 + 4)) < 1: continue
        if (ca * 0 + sa * 1) < -0.35: continue                          # the near side's rooms face away
        ad.polygon(q, fill=dim(ORANGE, 0.15 + 0.55 * fade)); gd.polygon(q, fill=dim(ORANGE, 0.3 * fade))
    hp = [P((7.4 * math.cos(a), 7.4 * math.sin(a), z0 - LV * a / (2 * math.pi) + 1.1)) for a in np.linspace(0, 2 * math.pi, 60)]
    v.tube(hp, dim(mix(PINK, WHITE, 0.25), 0.3 + 0.7 * fade), 1.0 + 0.6 * fade, 3 + 3 * fade)   # the stair's rail
    for pa in (1.12, 1.22, 2.05):                                      # pipes and conduits down the wall, a lit box at each level
        v.tube([P((19.6 * math.cos(pa), 19.6 * math.sin(pa), z)) for z in (z0, z1)], dim(RED, 0.35 + 0.4 * fade), 1.0 + 0.8 * fade, 2 + 2 * fade)
    jq = P((19.5 * math.cos(1.17), 19.5 * math.sin(1.17), z1 + 8)); jw = v.px(0.7, (0, 0, z1 + 8)) * 0 + v.px(0.7, (19.5 * math.cos(1.17), 19.5 * math.sin(1.17), z1 + 8))
    ad.rectangle([jq[0] - jw, jq[1] - jw, jq[0] + jw, jq[1] + jw], fill=dim(ORANGE, 0.2 + 0.6 * fade)); gd.rectangle([jq[0] - jw * 2, jq[1] - jw * 2, jq[0] + jw * 2, jq[1] + jw * 2], fill=dim(ORANGE, 0.3 * fade))
    for k in range(30):                                                # warning stripes along the ledge's edge
        a = math.pi * 0.08 + math.pi * 0.84 * k / 29
        a0_ = P((15.05 * math.cos(a), 15.05 * math.sin(a), z1 + 0.62)); a1_ = P((15.05 * math.cos(a + 0.035), 15.05 * math.sin(a + 0.035), z1 + 0.62))
        ad.line([a0_, a1_], fill=dim(ORANGE, 0.2 + 0.6 * fade), width=max(1, int((1 + 1.5 * fade) * S)))
    if lv == 0:                                                        # the screen at the top level: the outside, grey dead hills
        def Wp(u, vv): a = SCREEN[0] + (SCREEN[1] - SCREEN[0]) * u; return P((19.7 * math.cos(a), 19.7 * math.sin(a), z1 + 2.5 + 7 * vv))
        for k in range(24):
            u0, u1 = k / 24, (k + 1) / 24
            for j in range(10):
                v0, v1 = j / 10, (j + 1) / 10; c_ = mix((150, 70, 58), (70, 34, 40), v0)
                quad = [Wp(u0, v0), Wp(u1, v0), Wp(u1, v1), Wp(u0, v1)]; ad.polygon(quad, fill=c_); gd.polygon(quad, fill=(0, 0, 0))
        rs = random.Random(31)
        sq = Wp(0.68, 0.72); sr = v.px(1.1, (0, 19.7, z1 + 7.5))          # a dim sun through the dust
        ad.ellipse([sq[0] - sr, sq[1] - sr, sq[0] + sr, sq[1] + sr], fill=(235, 150, 120))
        def ridge(base, amp, f1, f2, ph, col, edge):
            pts = [Wp(u, base + amp * (0.5 + 0.3 * math.sin(u * f1 + ph) + 0.2 * math.sin(u * f2 + 2 * ph))) for u in np.linspace(0, 1, 60)]
            ad.polygon(pts + [Wp(1, 0), Wp(0, 0)], fill=col); ad.line(pts, fill=edge, width=max(1, S))
        ridge(0.42, 0.18, 5.0, 13.0, 0.7, (62, 30, 36), (150, 84, 78))   # far mountains
        for k in range(9):                                               # a dead city on the horizon, broken towers
            u0 = 0.06 + k * 0.1 + rs.uniform(-0.02, 0.02); w0 = rs.uniform(0.015, 0.035); h0 = rs.uniform(0.08, 0.24)
            top = [Wp(u0, 0.45 + h0), Wp(u0 + w0 * 0.5, 0.45 + h0 - rs.uniform(0, 0.08)), Wp(u0 + w0, 0.45 + h0 * rs.uniform(0.6, 1))]
            ad.polygon([Wp(u0, 0.4)] + top + [Wp(u0 + w0, 0.4)], fill=(30, 18, 22))
        ridge(0.26, 0.16, 7.0, 3.0, 2.1, (50, 28, 32), (120, 70, 64))     # nearer dunes
        ridge(0.06, 0.14, 4.0, 11.0, 4.0, (20, 12, 15), (90, 50, 48))     # the near ground
        for u0 in (0.18, 0.84):                                          # dead trees on the near ground
            b0 = Wp(u0, 0.12); t0 = Wp(u0, 0.38)
            ad.line([b0, t0], fill=(8, 4, 6), width=max(2, 2 * S))
            ad.line([Wp(u0, 0.28), Wp(u0 + 0.025, 0.36)], fill=(8, 4, 6), width=max(1, S)); ad.line([Wp(u0, 0.32), Wp(u0 - 0.02, 0.4)], fill=(8, 4, 6), width=max(1, S))
        for _ in range(40):                                              # wind-blown dust
            u0 = rs.uniform(0, 0.95); v0 = rs.uniform(0.1, 0.8); q0 = Wp(u0, v0); q1 = Wp(u0 + rs.uniform(0.02, 0.06), v0 + 0.01)
            ad.line([q0, q1], fill=(190, 120, 100), width=1)
        fr = [Wp(0, 0), Wp(0.5, 0), Wp(1, 0), Wp(1, 1), Wp(0.5, 1), Wp(0, 1), Wp(0, 0)]
        v.tube(fr, dim(PINK, 0.8), 1.6, 6)
    if lv in LAMPAT:
        la = LAMPAT[lv]; LAMPS.append(P((7.0 * math.cos(la), 7.0 * math.sin(la), z0 - LV * la / (2 * math.pi) + 1.6)))
    if lv == 1: LAMP = P((7.0 * math.cos(2.2), 7.0 * math.sin(2.2), z0 - LV * 2.2 / (2 * math.pi) + 1.6))
v.tube([P((R * math.cos(a), R * math.sin(a), 0.05)) for a in np.linspace(0, 2 * math.pi, 120)], dim(ORANGE, 0.9), 2.2, 9)   # the rim
for i, lq in enumerate(LAMPS[::-1]):                                  # lamps carried on the stair, fainter the deeper
    k_ = 1 / (1 + i * 0.6); hr_ = 60 * S * k_
    hd.ellipse([lq[0] - hr_, lq[1] - hr_, lq[0] + hr_, lq[1] + hr_], fill=tuple(int(c * k_) for c in (200, 130, 70)))
    gd.ellipse([lq[0] - 6 * S * k_, lq[1] - 6 * S * k_, lq[0] + 6 * S * k_, lq[1] + 6 * S * k_], fill=(255, 220, 170)); ad.ellipse([lq[0] - 3 * S * k_, lq[1] - 3 * S * k_, lq[0] + 3 * S * k_, lq[1] + 3 * S * k_], fill=(255, 235, 200))
BZ = -NL * LV                                                         # the machine depths: a great gear and its glow at the bottom
bq0 = P((0, 0, BZ)); hd.ellipse([bq0[0] - 120 * S, bq0[1] - 90 * S, bq0[0] + 120 * S, bq0[1] + 90 * S], fill=(200, 34, 26))
gear = []
for k in range(97):
    a = 2 * math.pi * k / 96; rr = 11 if (k // 4) % 2 == 0 else 12.2; gear.append(P((rr * math.cos(a), rr * math.sin(a), BZ + 0.1)))
v.tube(gear, dim(mix(RED, ORANGE, 0.25), 0.75), 1.2, 6)
v.tube([P((6 * math.cos(a), 6 * math.sin(a), BZ + 0.1)) for a in np.linspace(0, 2 * math.pi, 50)], dim(RED, 0.55), 1.0, 4)
for k in range(6): a = k * math.pi / 3 + 0.2; v.line3d((6 * math.cos(a), 6 * math.sin(a), BZ + 0.1), (11 * math.cos(a), 11 * math.sin(a), BZ + 0.1), dim(RED, 0.55), 1.0, 3, steps=4)
out = v.render()
st = Image.new('L', (WS, HS)); sd_ = ImageDraw.Draw(st); rst = random.Random(14)   # steam rising from the depths, thinning as it climbs
for _ in range(60):
    z = rst.uniform(BZ, -10); t = (z - BZ) / (-10 - BZ); a = rst.uniform(0, 2 * math.pi); rr = rst.uniform(8, 15)
    c3 = (rr * math.cos(a), rr * math.sin(a), z); q = P(c3); w_ = v.px(rst.uniform(3, 6), c3)
    sd_.ellipse([q[0] - w_, q[1] - w_ * 0.5, q[0] + w_, q[1] + w_ * 0.5], fill=int(70 * (1 - t) + 10))
st = st.filter(ImageFilter.GaussianBlur(8 * S))
out = ImageChops.add(out, Image.merge('RGB', [st.point(lambda c, m=m: int(c * m)) for m in (0.9, 0.42, 0.42)]))
bq = P((0, 0, -NL * LV))                                               # the dark swallowing the bottom
yy, xx = np.mgrid[0:HS, 0:WS]; d = np.hypot(xx - bq[0], yy - bq[1]) / (v.px(R, (0, 0, -NL * LV)) * 2.2)
dark = np.clip(0.4 + 0.6 * d, 0, 1)[..., None]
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
