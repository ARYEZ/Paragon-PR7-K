# PRIME TIME's pictures in 3D (1.51.0, the owner's bank: a televised manhunt played as a game show; our own scene, no
# film's arena, hunters, host, logo or shot): a game-show arena at night seen from the runner's end. Tiered stands of a
# crowd either side, a lighting truss overhead throwing spotlights onto the lone runner mid-stride on the gridded floor,
# a camera crane leaning in, and at the far end, under a giant broadcast screen showing a reticle and a countdown, a
# hulking hunter stepping out of a lit gate, one red visor slit. Title in Faster One (SIL OFL: speed lines in the letters).
#
#   python3 -I tools/expansion_art/primetime3d.py <fonts folder> <out folder> [tall|wide]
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
PINK, RED, ORANGE = g['PINK'], g['RED'], g['ORANGE']

CAM, TARGET = (0.0, -6.0, 2.6), (0.0, 100.0, 2.6)          # a level camera: verticals stay upright
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 1050, 550, 830)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 560, 2130, 380, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
HZ = P((0, 5000, 0))[1]
for y in range(HS): ad.line([(0, y), (WS, y)], fill=mix((3, 0, 4), (34, 6, 22), min(1, max(0, y / HZ)) ** 1.5) if y < HZ else (5, 1, 4))

SY = 80.0                                                     # the far wall, under the screen
# ---- the screen at the far end ----
sq = P((0, SY, 30)); hd.ellipse([sq[0] - 420 * S, sq[1] - 220 * S, sq[0] + 420 * S, sq[1] + 260 * S], fill=(46, 8, 22))
v.box(1, -60, 60, SY, SY + 6, 0, 13, fill=(10, 2, 6))                 # the wall the gate is set in
v.box(1, -34, 34, SY - 1, SY + 1, 15, 44, fill=(8, 1, 5))             # the screen
v.render_faces(); ad, gd = v.ad, v.gd
scr = [P((-32, SY - 1.1, 17)), P((32, SY - 1.1, 17)), P((32, SY - 1.1, 42)), P((-32, SY - 1.1, 42))]
ad.polygon(scr, fill=(30, 4, 14)); v.tube(scr + [scr[0]], PINK, 1.8, 7)
for k in range(1, 26):                                        # the screen's scan lines
    z = 17 + k
    ad.line([P((-32, SY - 1.15, z)), P((32, SY - 1.15, z))], fill=(42, 6, 18), width=1)
rc3 = (0, SY - 1.2, 29.5); rq = P(rc3); rr = v.px(9.0, rc3)    # the reticle, on the runner
for k, c in ((1.0, RED), (0.62, ORANGE)):
    v.tube([(rq[0] + rr * k * math.cos(a), rq[1] + rr * k * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 64)], c, 1.6, 6)
for a in (0, 90, 180, 270):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    v.tube([(rq[0] + ca * rr * 0.75, rq[1] + sa * rr * 0.75), (rq[0] + ca * rr * 1.3, rq[1] + sa * rr * 1.3)], RED, 1.6, 6)
gd.ellipse([rq[0] - 5 * S, rq[1] - 5 * S, rq[0] + 5 * S, rq[1] + 5 * S], fill=(255, 40, 40))
for sd in (-1, 1):                                            # the countdown either side of the reticle
    cq = P((sd * 21.5, SY - 1.2, 29.5)); fs = int(v.px(7.0, (sd * 21.5, SY, 29.5)))
    font = ImageFont.truetype(FONTS + '/VT323-Regular.ttf', max(8, fs))
    txt = '00:59' if sd < 0 else 'LIVE'
    tb = font.getbbox(txt)
    gd.text((cq[0] - (tb[2] - tb[0]) / 2, cq[1] - (tb[3] + tb[1]) / 2), txt, font=font, fill=(255, 70, 40))
    ad.text((cq[0] - (tb[2] - tb[0]) / 2, cq[1] - (tb[3] + tb[1]) / 2), txt, font=font, fill=(255, 150, 110))

# ---- the gate and the hunter stepping out of it ----
gate = [P((-7, SY - 0.05, 0)), P((7, SY - 0.05, 0)), P((7, SY - 0.05, 11)), P((-7, SY - 0.05, 11))]
ad.polygon(gate, fill=(120, 24, 26)); gd.polygon(gate, fill=(200, 40, 30))
v.tube(gate + [gate[0]], ORANGE, 1.8, 7)
HY = SY - 5.0                                                 # the hunter, a step out in front of the gate
K = 1.35
def limb(a, b, w):
    v.boxAlong(5, (a[0] * K, a[1], a[2] * K), (b[0] * K, b[1], b[2] * K), w * K, w * K, fill=(6, 1, 3))
def part(x0, x1, y0, y1, z0, z1):
    v.box(5, x0 * K, x1 * K, y0, y1, z0 * K, z1 * K, fill=(6, 1, 3))
def plate(outline, y0, y1):                                   # an outline in x, z pushed back from y0 to y1
    o = [(x * K, z * K) for x, z in outline]; cx = np.mean([p[0] for p in o]); cz = np.mean([p[1] for p in o])
    v.face(5, [(x, y0, z) for x, z in o], (0, -1, 0), fill=(6, 1, 3)); v.face(5, [(x, y1, z) for x, z in o[::-1]], (0, 1, 0), fill=(6, 1, 3))
    for k in range(len(o)):
        (xa, za), (xb, zb) = o[k], o[(k + 1) % len(o)]
        n = np.array((zb - za, 0, -(xb - xa)), float)
        if n @ np.array(((xa + xb) / 2 - cx, 0, (za + zb) / 2 - cz)) < 0: n = -n
        v.face(5, [(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], n, fill=(6, 1, 3))
limb((-1.3, HY, 0), (-1.1, HY - 0.3, 4.3), 1.0); limb((1.3, HY, 0), (1.25, HY + 0.4, 4.3), 1.0)       # legs
plate([(-1.9, 4.2), (-2.6, 7.0), (-2.9, 8.6), (2.9, 8.6), (2.6, 7.0), (1.9, 4.2)], HY - 1.0, HY + 1.0)   # the breastplate
plate([(-4.0, 7.9), (-4.3, 8.9), (-3.0, 9.6), (-1.4, 9.0), (-1.6, 7.9)], HY - 1.2, HY + 1.2)            # pauldrons
plate([(4.0, 7.9), (4.3, 8.9), (3.0, 9.6), (1.4, 9.0), (1.6, 7.9)], HY - 1.2, HY + 1.2)
plate([(-0.8, 8.8), (-1.0, 10.2), (-0.7, 11.0), (0.0, 11.7), (0.7, 11.0), (1.0, 10.2), (0.8, 8.8)], HY - 0.9, HY + 0.9)   # the helmet, crested
limb((-3.4, HY, 8.5), (-4.4, HY - 1.0, 4.8), 0.9); limb((3.4, HY, 8.5), (4.8, HY - 1.4, 5.6), 0.9)  # arms
limb((4.8, HY - 1.4, 5.6), (5.4, HY - 2.4, 10.4), 0.45)                                             # a spiked club, raised
for sd in (-1, 1):                                             # spikes on the pauldrons
    for k in range(3):
        x = sd * (2.2 + 0.7 * k); limb((x, HY, 9.3), (x + sd * 0.5, HY, 10.4 - 0.2 * k), 0.22)
HUNTER = v.render_faces(); ad, gd = v.ad, v.gd
vy = HY - 0.95
vs = [P((-0.75 * K, vy, 10.35 * K)), P((0.75 * K, vy, 10.35 * K)), P((0.6 * K, vy, 10.05 * K)), P((-0.6 * K, vy, 10.05 * K))]
gd.polygon(vs, fill=(255, 30, 40)); ad.polygon(vs, fill=(255, 120, 110))
vq = P((0, vy, 10.2 * K)); hd.ellipse([vq[0] - 60 * S, vq[1] - 22 * S, vq[0] + 60 * S, vq[1] + 22 * S], fill=(180, 24, 30))
for k in range(5):                                            # the club's spikes
    z = 7.4 + k * 0.7
    a, b = P((5.15 * K, HY - 2.0, z * K)), P((5.9 * K, HY - 2.0, z * K + 0.2)); v.tube([a, b], dim(ORANGE, 0.8), 1.0, 3)

# ---- the stands either side, a crowd on each tier ----
CROWD = []
for sd in (-1, 1):
    for t in range(7):
        x0 = sd * (20 + t * 3.2); h = 1.6 + t * 1.9
        v.box(2, min(x0, x0 + sd * 3.2), max(x0, x0 + sd * 3.2), 4, SY - 4, 0, h, fill=(8, 1, 5))
        CROWD.append((sd, x0, h))
v.render_faces(); ad, gd = v.ad, v.gd
rw = random.Random(11)
for sd, x0, h in CROWD:
    v.line3d((x0, 4, h), (x0, SY - 4, h), dim(PINK, 0.4), 1.0, 3, steps=40)
    y = 5.0
    while y < SY - 5:
        q = P((x0 + sd * 1.4, y, h + 0.55)); r = v.px(0.32, (x0, y, h))
        c = dim(mix(ORANGE, PINK, rw.random()), rw.uniform(0.25, 0.7))
        if r > 0.6: ad.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=c)
        if rw.random() < 0.012: gd.ellipse([q[0] - r * 0.9, q[1] - r * 0.9, q[0] + r * 0.9, q[1] + r * 0.9], fill=(255, 200, 170))   # a phone's flash
        y += rw.uniform(0.7, 1.3)

# ---- the floor: a grid running to the gate ----
for x in np.arange(-18, 19, 3.0): v.line3d((x, -4, 0.01), (x, SY - 1, 0.01), dim(RED, 0.4), 1.0, 3, steps=50)
for y in np.arange(0, SY, 4.0): v.line3d((-19, y, 0.01), (19, y, 0.01), dim(RED, 0.32), 1.0, 3, steps=12)

# ---- the truss overhead and its spotlights on the runner ----
RX, RY = -5.0, 18.0                                            # the runner's place
for ty in (52.0,):
    v.rod(6, (-30, ty, 47), (30, ty, 47), 0.4, fill=(10, 2, 6)); v.rod(6, (-30, ty + 1.2, 47), (30, ty + 1.2, 47), 0.4, fill=(10, 2, 6))
v.render_faces(); ad, gd = v.ad, v.gd
for ty in (52.0,):
    v.line3d((-30, ty, 47.5), (30, ty, 47.5), dim(ORANGE, 0.5), 1.0, 3, steps=30)
    for k in range(15): x = -28 + 4 * k; v.line3d((x, ty, 47), (x + 2, ty + 1.2, 47), dim(PINK, 0.35), 1.0, 2, steps=2)
beams = Image.new('RGB', (WS, HS)); bd = ImageDraw.Draw(beams)
for lx, ly, lz in ((-12, 8.0, 30.0), (10, 8.0, 30.0), (-10, 52.0, 46.6), (14, 52.0, 46.6)):
    top = P((lx, ly, lz)); fl = [P((RX + 3.2 * math.cos(a), RY + 3.2 * math.sin(a), 0.02)) for a in np.linspace(0, 2 * math.pi, 40)]
    xs = [q[0] for q in fl]; i0, i1 = int(np.argmin(xs)), int(np.argmax(xs))
    bd.polygon([top, fl[i0], fl[i1]], fill=(92, 40, 32))
    gd.ellipse([top[0] - 6 * S, top[1] - 6 * S, top[0] + 6 * S, top[1] + 6 * S], fill=(255, 220, 190))
beams = ImageChops.add(beams.filter(ImageFilter.GaussianBlur(7 * S)), beams.filter(ImageFilter.GaussianBlur(26 * S)).point(lambda c: c // 3))
v.art = ImageChops.add(v.art, beams); v.ad = ImageDraw.Draw(v.art); ad = v.ad
pool = [P((RX + 3.4 * math.cos(a), RY + 3.4 * math.sin(a), 0.02)) for a in np.linspace(0, 2 * math.pi, 60)]
hd.polygon(pool, fill=(150, 60, 40)); ad.polygon(pool, fill=(60, 22, 18)); v.tube(pool + [pool[0]], dim(ORANGE, 0.8), 1.4, 6)

# ---- the camera crane leaning in ----
v.rod(7, (15, 16, 0), (15, 16, 5), 0.4, fill=(10, 2, 6)); v.rod(7, (15, 16, 5), (8, 22, 8.5), 0.3, fill=(10, 2, 6))
v.box(7, 6.6, 8.6, 21.0, 23.0, 7.6, 9.0, fill=(10, 2, 6))
v.render_faces(); ad, gd = v.ad, v.gd
lq = P((7.6, 21.0, 8.3)); gd.ellipse([lq[0] - 4 * S, lq[1] - 4 * S, lq[0] + 4 * S, lq[1] + 4 * S], fill=(255, 40, 40))   # its red tally light

# ---- the runner, sprinting away from the hunter: a silhouette cut from a free Pexels photo (4048182; the Pexels
# licence allows changing it and using it in a product), mirrored so it runs left ----
rm = Image.open(os.path.join(HERE, 'primetime_4048182.png')).convert('L')
foot = P((RX, RY, 0)); rh = v.px(3.0, (RX, RY, 0))                       # the lunge stands about 3 units tall here
rw_ = int(rh * rm.width / rm.height); rm = rm.resize((rw_, int(rh)), Image.LANCZOS)
fig = Image.new('L', (WS, HS)); fig.paste(rm, (int(foot[0] - rw_ * 0.45), int(foot[1] - rh)))
edge = ImageChops.subtract(fig.filter(ImageFilter.MaxFilter(5)), fig)
v.art.paste((4, 1, 3), mask=fig); v.glow.paste((0, 0, 0), mask=fig)
v.art.paste((255, 170, 120), mask=edge); v.glow.paste((255, 90, 50), mask=edge)
v.ad, v.gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); ad, gd = v.ad, v.gd

out = v.render()
# the hunter and the runner black against the light: the glow's blur, spilled over them, taken back off inside them
for m, k in ((HUNTER, 0.18), (fig, 0.3)):
    m2 = m.filter(ImageFilter.MinFilter(3))
    out = Image.composite(ImageChops.multiply(out, Image.new('RGB', out.size, (int(255 * k),) * 3)), out, m2)
visor = Image.new('RGB', out.size); vd = ImageDraw.Draw(visor)          # the visor lit again, on top
vd.polygon(vs, fill=(255, 40, 40))
out = ImageChops.add(out, visor.filter(ImageFilter.GaussianBlur(6 * S)))
out = ImageChops.add(out, visor.filter(ImageFilter.GaussianBlur(18 * S)))
ImageDraw.Draw(out).polygon(vs, fill=(255, 150, 130))
# the polished floor holds a faint reflection of the gate, the screen and the hunter
hz = int(HZ); topc = out.crop((0, max(0, 2 * hz - HS), WS, hz)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur((2 * S, 8 * S)))
refl = ImageChops.multiply(topc, Image.new('RGB', topc.size, (38, 38, 38)))
out.paste(ImageChops.add(out.crop((0, hz, WS, hz + refl.size[1])), refl), (0, hz))
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('PRIME TIME', 'FasterOne-Regular.ttf', 120, 96, 'tube', spacing=6)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_PT.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('title', ('PRIME TIME', 'FasterOne-Regular.ttf', 120, 96, 'tube'), {'spacing': 6}))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.15 + 0.85 * np.clip((xs_ - 1150) / 500, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'PT')
