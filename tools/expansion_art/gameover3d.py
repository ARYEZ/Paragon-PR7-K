# GAME OVER's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the pixel world as approved (an amp stack and a guitar standing on the ground, a treasure chest under an arc of
# coins, a life bar of hearts, stepped hills, blocky clouds, a castle far off), now built from voxels in depth
# (neon3d.py): a pixel game seen as a place. Nothing from any game or film.
#
#   python3 -I tools/expansion_art/gameover3d.py <fonts folder> <out folder> [tall|wide]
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


CAM, TARGET = (0.0, -34.0, 9.0), (0.0, 100.0, 15.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 640, 550, 720)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 420, 2130, 300, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
hz = v.hz * S
for y in range(HS):                                                    # the pixel sky, in bands like an old screen
    t = max(0.0, min(1.0, (hz - y) / max(1, hz)))
    t = round(t * 10) / 10
    ad.line([(0, y), (WS, y)], fill=mix((120, 20, 50), (20, 2, 14), t ** 1.1) if y < hz else (14, 3, 6))
def vox(group, x, y, z, w, d, h, **k): v.box(group, x, x + w, y, y + d, z, z + h, **k)
def sprite(group, rows, x0, y0, z0, s_, d_, fills=None):
    """A sprite standing up facing the camera, each run of cells in a row one block."""
    for j, row in enumerate(rows):
        i = 0
        while i < len(row):
            ch = row[i]
            if ch == '.': i += 1; continue
            k = i
            while k < len(row) and row[k] == ch: k += 1
            f = (fills or {}).get(ch)
            vox(group, x0 + i * s_, y0, z0 + (len(rows) - 1 - j) * s_, (k - i) * s_, d_, s_, **({'fill': f} if f else {}))
            i = k

# ---- the floor: tiles running to the horizon ----
for k in range(-60, 61):
    v.line3d((k * 4, -30, 0), (k * 4, 900, 0), dim(GRIDC, 0.45), 1, 3, steps=120, dimGlow=0.35)
for yy in range(-28, 900, 4):
    v.line3d((-260, yy, 0), (260, yy, 0), dim(GRIDC, 0.45), 1, 3, steps=6, dimGlow=0.35)

# ---- a path of lit tiles up to the chest ----
for n_, yy in enumerate(range(-24, 10, 4)):
    fd = 0.25 + 0.75 * (yy + 24) / 32
    for xx in ((-2,) if n_ % 2 == 0 else (-6, 2)):
        q = [P((xx + 0.3, yy + 0.3, 0)), P((xx + 3.7, yy + 0.3, 0)), P((xx + 3.7, yy + 3.7, 0)), P((xx + 0.3, yy + 3.7, 0))]
        col = (PINK, RED, ORANGE)[n_ % 3]
        ad.polygon(q, fill=dim(col, 0.3 * fd)); gd.polygon(q, fill=dim(col, 0.3 * fd)); ad.line(q + [q[0]], fill=dim(mix(col, WHITE, 0.3), 0.4 + 0.6 * fd), width=S)
# ---- blocky clouds high up ----
rc = random.Random(5)
for cx_, cy_, cz_ in ((-62, 240, 190), (48, 280, 230), (-8, 320, 270), (-150, 300, 240)) + (((240, 320, 250),) if MODE == 'wide' else ()):
    for dx in range(-6, 7):
        for dz in range(-2, 2):
            if abs(dx) + abs(dz) * 3 < 8: vox(0, cx_ + dx * 5, cy_, cz_ + dz * 5, 5, 5, 5, fill=(105, 34, 66))

# ---- the stepped hills, three rows ----
for i in range(3):
    yy = 100 - i * 22
    for x in range(-200 if MODE == 'tall' else -108, 201, 6):
        hills = [(c_, (34 - i * 7 + 8 * ((k_ * 7 + i) % 3)) * (1.0, 0.85, 0.5)[i], 30 + 6 * ((k_ + i) % 3)) for k_, c_ in enumerate(range(-220 + i * 37, 240, 74))]
        h = max([6.0] + [6 * round(H_ * (1 - abs(x + 3 - c_) / w_) / 6) for c_, H_, w_ in hills])
        rowc = (PINK, RED, ORANGE)[i]
        vox(0 if i == 0 else 1, x, yy, 0, 6, 8, h, fill=dim(rowc, 0.16 + 0.05 * i))
        v.faces[-4]['detail'] = (lambda col: (lambda view, fc, rd, rgd, nc: (
            rd.line([view.proj(fc['pts'][3]), view.proj(fc['pts'][2])], fill=mix(col, WHITE, 0.3) + (255,), width=2 * S),
            rgd.line([view.proj(fc['pts'][3]), view.proj(fc['pts'][2])], fill=dim(col, 0.8), width=6 * S))))(rowc)

# ---- the castle far off ----
CX, CY = 30, 170
vox(0, CX, CY, 0, 40, 14, 52)
for k in range(0, 40, 8): vox(0, CX + k, CY, 52, 4, 14, 6)
for tx in (CX - 9, CX + 40):
    vox(0, tx, CY - 2, 0, 9, 10, 70)
    for k in (0, 5): vox(0, tx + k, CY - 2, 70, 4, 10, 5)

# ---- the amp stack, the guitar, the chest, coins, hearts (nearer) ----
AX, AY = -28, 4
vox(2, AX, AY, 0, 14, 7, 9); vox(2, AX, AY, 9, 14, 7, 9); vox(2, AX - 0.3, AY - 0.3, 18, 14.6, 7.6, 4)
def cab(view, fc, rd, rgd, nc):                                        # speaker cones on each cab's front
    pts = fc['pts']
    if fc['n'][1] > -0.5: return
    x0, z0, y_ = pts[0][0], pts[0][2], pts[0][1] - 0.05
    for cx2 in (x0 + 3.6, x0 + 10.4):
        for rr, col in ((2.6, (60, 12, 26)), (1.7, (36, 6, 16)), (0.6, (255, 45, 110))):
            q = [view.proj((cx2 + rr * math.cos(t), y_, z0 + 4.5 + rr * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 24)]
            rd.polygon(q, fill=col + (255,))
            if rr < 1: rgd.polygon(q, fill=PINK)
        q = [view.proj((cx2 + 2.6 * math.cos(t), y_, z0 + 4.5 + 2.6 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 24)]
        rd.line(q, fill=dim(nc, 0.9) + (255,), width=S)
for f_ in v.faces[-18:]:
    if f_['n'][1] < -0.5 and f_['pts'][2][2] - f_['pts'][0][2] > 8: f_['detail'] = cab
def headlights(view, fc, rd, rgd, nc):                                 # the head's row of lights
    pts = fc['pts']
    for k in range(6):
        q = view.proj((pts[0][0] + 1.6 + k * 2.3, pts[0][1] - 0.05, pts[0][2] + 2))
        rr = view.px(0.35, pts[0])
        rd.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=(255, 120, 60, 255)); rgd.ellipse([q[0] - rr * 3, q[1] - rr * 3, q[0] + rr * 3, q[1] + rr * 3], fill=(150, 40, 14))
v.faces[-4]['detail'] = headlights
GX, GY = 15, 3
body = ["...XXXX...", "..XXXXXX..", "..XXXXXX..", "...XXXX...", "..XXXXXX..", ".XXXXXXXX.", "XXXXXXXXXX", "XXXXXXXXXX", ".XXXXXXXX.", "..XXXXXX.."]
GS = 1.25
sprite(2, body, GX, GY, 0, GS, 2.4, fills={'X': (150, 22, 60)})
vox(2, GX + 3.2 * GS, GY - 0.35, 4.6 * GS, 3.6 * GS, 0.35, 0.9 * GS, fill=(30, 6, 12))       # a pickup
vox(2, GX + 3.2 * GS, GY - 0.35, 2.2 * GS, 3.6 * GS, 0.35, 0.5 * GS, fill=(150, 50, 20))     # the bridge
vox(2, GX + 4 * GS, GY + 0.4, 10 * GS, 2 * GS, 1.4, 9 * GS, fill=(70, 22, 14))     # the neck
vox(2, GX + 4 * GS - 0.3, GY + 0.2, 19 * GS, 2 * GS + 0.6, 1.8, 3 * GS, fill=(180, 60, 24))   # the head
for k in range(3):                                                     # tuning pegs either side
    for sx_ in (GX + 4 * GS - 1.2, GX + 6 * GS + 0.3): vox(2, sx_, GY + 0.6, 19.4 * GS + k * 0.95 * GS, 0.9, 0.9, 0.6, fill=(200, 80, 40))
QX, QY, QZ = -5.5, 11, 0
vox(2, QX, QY, QZ, 11, 6, 4.5, fill=(110, 30, 18))
v.face(2, [(QX - 0.3, QY + 6.3, 4.5), (QX + 11.3, QY + 6.3, 4.5), (QX + 11.3, QY + 8.8, 10.0), (QX - 0.3, QY + 8.8, 10.0)], (0, -0.9, 0.4), fill=(170, 60, 22))   # the lid, open
chestFront = v.faces[-10]
coins = [(-9 + k * 2.25, 14, 8 + 12 * math.sin(k / 8 * math.pi)) for k in range(9)]
for c_ in coins: v.cyl(2, (c_[0], c_[1] - 0.25, c_[2]), (c_[0], c_[1] + 0.25, c_[2]), 1.0, n=12, fill=(170, 64, 30))
heart = [".XX.XX.", "XXXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."]
for hh in range(5):
    sprite(2, heart, -22 + hh * 9, 40, 44, 1.1, 1.1, fills={'X': (200, 26, 70) if hh < 3 else (40, 8, 18)})
QB = [(-13 + k * 7, 26, 30) for k in range(4)]
def qmark(view, fc, rd, rgd, nc):                                      # a pixel question mark on the block's front
    pts = fc['pts']; x0, z0, y_ = pts[0][0], pts[0][2], pts[0][1] - 0.05; c = 3.6 / 7
    for j, row in enumerate([".XXX.", "X...X", "....X", "...X.", "..X..", ".....", "..X.."]):
        for i, ch in enumerate(row):
            if ch == 'X':
                xa, za = x0 + (i + 1) * c, z0 + 3.6 - (j + 0.5) * c - c * 0.5
                q = [view.proj((xa, y_, za)), view.proj((xa + c, y_, za)), view.proj((xa + c, y_, za + c)), view.proj((xa, y_, za + c))]
                rd.polygon(q, fill=(255, 150, 90, 255)); rgd.polygon(q, fill=(170, 50, 16))
for qx, qy, qz in QB:
    vox(2, qx, qy, qz, 3.6, 3.6, 3.6, fill=(120, 34, 22))
    v.faces[-4]['detail'] = qmark
PX_, PY_ = -11.0, 24.0                                                 # a warp pipe out of the ground
v.cyl(2, (PX_, PY_, 0), (PX_, PY_, 6.5), 2.4, n=16, fill=(80, 14, 34))
v.cyl(2, (PX_, PY_, 6.5), (PX_, PY_, 8.5), 3.0, n=16, fill=(120, 22, 50))
rb = random.Random(9)                                                  # blocks breaking away at the edges
BITS = []
for k in range(16):
    side = (-1, 1)[k % 2]; x = side * rb.uniform(40, 58); y = rb.uniform(30, 48); z = rb.uniform(34, 56); sz = rb.uniform(2.0, 3.6)
    BITS.append((x, y, z, sz)); vox(1, x, y, z, sz, sz, sz, fill=dim((PINK, RED, ORANGE)[k % 3], 0.3))
v.render_faces(); ad, gd = v.ad, v.gd

# lights after the faces: the castle's window, the chest's lock, the guitar's strings, the coins' shine
for wx, wz in ((CX + 16, 34), (CX + 21, 34), (CX - 6, 52), (CX + 43, 52)):
    q0, q1 = P((wx, CY - 2.1, wz)), P((wx + 2.4, CY - 2.1, wz + 4))
    ad.rectangle([q0[0], q1[1], q1[0], q0[1]], fill=(255, 120, 60)); gd.rectangle([q0[0] - 4 * S, q1[1] - 4 * S, q1[0] + 4 * S, q0[1] + 4 * S], fill=(150, 40, 14))
q = [P((QX + 0.4, QY + 0.4, 4.5)), P((QX + 10.6, QY + 0.4, 4.5)), P((QX + 10.6, QY + 5.6, 4.5)), P((QX + 0.4, QY + 5.6, 4.5))]
ad.polygon(q, fill=(255, 150, 100)); gd.polygon(q, fill=(220, 70, 24))
qc = P((0, QY + 3, 6)); rr = v.px(9, (0, QY, 0)); hd.ellipse([qc[0] - rr, qc[1] - rr * 1.3, qc[0] + rr, qc[1] + rr * 0.6], fill=(170, 50, 20))
q0, q1 = P((-0.7, QY - 0.1, QZ + 2.2)), P((0.7, QY - 0.1, QZ + 4.2))
ad.rectangle([q0[0], q1[1], q1[0], q0[1]], fill=(255, 200, 170)); gd.rectangle([q0[0] - 6 * S, q1[1] - 6 * S, q1[0] + 6 * S, q0[1] + 6 * S], fill=(200, 60, 30))
for k in range(4):
    sx_ = GX + 4 * GS + 0.35 + k * 0.6
    v.line3d((sx_, GY - 0.4, 2.7 * GS), (sx_, GY + 0.35, 19 * GS), mix(ORANGE, WHITE, 0.5), 0.6, 2.5, steps=4, dimGlow=0.5)
q = P((PX_, PY_, 8.5)); rw = v.px(2.6, (PX_, PY_, 8.5)); rh = rw * 0.28
gd.ellipse([q[0] - rw, q[1] - rh, q[0] + rw, q[1] + rh], fill=PINK); ad.ellipse([q[0] - rw * 0.85, q[1] - rh * 0.8, q[0] + rw * 0.85, q[1] + rh * 0.8], fill=mix(PINK, WHITE, 0.35))
hd.ellipse([q[0] - rw * 3, q[1] - rw * 3, q[0] + rw * 3, q[1] + rw * 1.5], fill=(140, 20, 60))
cab_ = [(GX + 4 * GS + 1.0 + (AX + 14.5 - GX - 4 * GS - 1.0) * t, GY - 3 - 7 * math.sin(math.pi * t) + 1.5 * math.sin(t * 18), 0.25) for t in np.linspace(0, 1, 60)]
cab_ = [(GX + 4 * GS, GY + 0.5, 1.5), (GX + 4 * GS, GY - 1.5, 0.25)] + cab_ + [(AX + 14.3, AY + 2, 0.25), (AX + 14.3, AY + 3, 6)]
v.tube([P(p_) for p_ in cab_], dim(PINK, 0.9), 2.2, 7)
for x, y, z, sz in BITS:
    for k in range(5):
        q = P((x + sz / 2 - math.copysign(k * 1.2, x), y, z + sz / 2 - k * 0.8)); rr = max(1, v.px(0.25 * (1 - k / 6), (x, y, z)))
        gd.ellipse([q[0] - rr * 2, q[1] - rr * 2, q[0] + rr * 2, q[1] + rr * 2], fill=dim(ORANGE, 0.5 * (1 - k / 5)))
for c_ in coins:
    q = P((c_[0], c_[1] - 0.3, c_[2])); rr = v.px(1.0, c_)
    gd.ellipse([q[0] - rr * 1.6, q[1] - rr * 1.6, q[0] + rr * 1.6, q[1] + rr * 1.6], fill=(150, 50, 14))
    ad.line([(q[0] - rr * 0.3, q[1] - rr * 0.5), (q[0] - rr * 0.3, q[1] + rr * 0.5)], fill=(255, 170, 140), width=2 * S)
for hh in range(3):
    q = P((-22 + hh * 9 + 3.85, 40, 47)); rr = v.px(4.5, (0, 40, 44))
    hd.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=(140, 20, 50))
out = v.render(halo=60)
def readout(out, spots, S):
    fnt = ImageFont.truetype(os.path.join(FONTS, 'PressStart2P-Regular.ttf'), 15 * S)      # the game's readout
    od = ImageDraw.Draw(out); hg = Image.new('RGB', out.size); hgd = ImageDraw.Draw(hg)
    for x, y, txt, col in spots:
        hgd.text((x * S, y * S), txt, font=fnt, fill=col); od.text((x * S, y * S), txt, font=fnt, fill=mix(col, WHITE, 0.75))
    out = ImageChops.add(out, hg.filter(ImageFilter.GaussianBlur(5 * S)))
    out = ImageChops.add(out, hg.filter(ImageFilter.GaussianBlur(2 * S)))
    return out
if MODE == 'wide': out = readout(out, ((1720, 26, 'SCORE 004250', PINK), (2600, 26, '1UP', ORANGE)), S)
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
TARGS = ('GAME OVER', 'PressStart2P-Regular.ttf', 74, 120, 'terminal'); TKW = {'spacing': 6}
s, al, sh = g['title'](*TARGS, **TKW)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    fin = readout(Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)), ((90, 238, 'SCORE 004250', PINK), (930, 238, '1UP', ORANGE)), 1)
    fin.save(f'{OUT}/art_GO.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('title', TARGS, TKW))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.2 + 0.8 * np.clip((xs_ - 1250) / 400, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'GO')
