# The expansions' artwork for the preset list (1.25.0, the owner's design and approval, a batch at a time).
# Each bank: a scene in the Tron look (the family's pink -> red -> orange, glowing tubes, THE GRID's floor) and its
# title in a font that suits it. Writes resources/expansion-art/art_<code>.jpg: the scene and title over the list's
# own background (0xff0e0e10), faded at the edges, which RigBrowser draws behind the rows of that bank. With a
# folder of 2x PRESETS-page screenshots (bank<n>.png, from PARAGON_SNAPSHOT_BANK=n) it also writes mock-ups.
#
#   python3 tools/expansion_art/fetch_fonts.sh <fonts folder>      (the open-licence fonts, from google/fonts)
#   python3 -I tools/expansion_art/art.py <fonts folder> <out folder> [screenshots folder] [bank names...]
#
# The fonts are only used here: the plugin ships the finished pictures, not the fonts.
import math, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

FONTS = sys.argv[1]
OUT = sys.argv[2]
import os as _os
SHOTS = sys.argv[3] if len(sys.argv) > 3 and _os.path.isdir(sys.argv[3]) else None
only = [a for a in sys.argv[3:] if not _os.path.isdir(a)] or None
HERE = __import__('os').path.dirname(__import__('os').path.abspath(__file__))
LIST_BG = (14, 14, 16)
W, H = 1100, 1260
X0, Y0 = 680, 216
PINK, RED, ORANGE, GRIDC = (255, 45, 110), (255, 42, 46), (255, 106, 36), (192, 16, 44)
WHITE = (255, 236, 228)

def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def hue(t):
    t = max(0.0, min(1.0, t))
    return mix(PINK, RED, t * 2) if t < 0.5 else mix(RED, ORANGE, (t - 0.5) * 2)

def dim(c, k): return mix((0, 0, 0), c, k)

class Scene:
    def __init__(self):
        self.art = Image.new('RGB', (W, H)); self.d = ImageDraw.Draw(self.art)
        self.glow = Image.new('RGB', (W, H)); self.g = ImageDraw.Draw(self.glow)
        self.top = Image.new('RGB', (W, H)); self.t = ImageDraw.Draw(self.top)   # added last (rain, sparks)
        self.halo = Image.new('RGB', (W, H)); self.h = ImageDraw.Draw(self.halo)   # wide soft light only
    def tube(self, pts, col, width=2, glowWidth=6, closed=False):
        if closed: pts = list(pts) + [pts[0]]
        self.g.line(pts, fill=col, width=glowWidth, joint='curve')
        self.d.line(pts, fill=mix(col, WHITE, 0.3), width=width, joint='curve')
    def sky(self, hz, low=(70, 6, 22), high=(6, 0, 4), power=3.0):
        for y in range(hz):
            self.d.line([(0, y), (W, y)], fill=mix(high, low, (y / hz) ** power))
    def floor(self, hz, rows=24, spread=130, col=GRIDC, line=True):
        for y in range(hz, H):
            self.d.line([(0, y), (W, y)], fill=mix((22, 0, 8), (4, 0, 2), (y - hz) / (H - hz)))
        vx = W // 2
        for i in range(1, rows + 1):
            t = (i / rows) ** 2.1; y = hz + int(t * (H - hz))
            self.d.line([(0, y), (W, y)], fill=dim(col, 0.35 + 0.65 * t), width=1 + int(2 * t))
        for k in range(-18, 19):
            self.d.line([(vx + k * 6, hz), (vx + k * spread, H)], fill=col, width=2)
        if line: self.g.line([(0, hz), (W, hz)], fill=PINK, width=8)
    def stars(self, n, ymax, seed=1):
        r = random.Random(seed)
        for _ in range(n):
            x, y, b = r.randint(0, W), r.randint(0, ymax), r.random()
            c = mix((0, 0, 0), mix(WHITE, hue(x / W), 0.5), 0.25 + 0.75 * b * b)
            self.d.point((x, y), fill=c)
            if b > 0.93: self.g.ellipse([x - 3, y - 3, x + 3, y + 3], fill=c)
    def render(self):
        glow = ImageChops.add(self.glow.filter(ImageFilter.GaussianBlur(14)), self.glow.filter(ImageFilter.GaussianBlur(4)))
        out = ImageChops.add(ImageChops.add(self.art, glow), self.glow)
        out = ImageChops.add(out, self.halo.filter(ImageFilter.GaussianBlur(40)))
        return ImageChops.add(out, self.top)

def gradient(x0, x1, colours=None):
    a = np.zeros((H, W, 3), np.float32)
    xs = np.clip((np.arange(W) - x0) / max(1, x1 - x0), 0, 1)
    cols = np.array([hue(t) for t in xs], np.float32)
    a[:] = cols[None, :, :]
    return a

def title(text, fontFile, size, y, style='tube', spacing=0, variation=None, shadeExtra=0, broken=None):
    font = ImageFont.truetype(FONTS + '/' + fontFile, size)
    if variation is not None:
        try: font.set_variation_by_axes(variation)
        except Exception: pass
    # letters laid out one by one so tracking can widen them
    widths = [font.getbbox(ch)[2] - font.getbbox(ch)[0] if ch != ' ' else size * 0.32 for ch in text]
    adv = [font.getlength(ch) for ch in text]
    total = sum(adv) + spacing * (len(text) - 1)
    x = (W - total) / 2
    mask = Image.new('L', (W, H)); md = ImageDraw.Draw(mask)
    bx = font.getbbox(text)
    for i, ch in enumerate(text):
        level = 255 if broken is None or i != broken else 110
        md.text((x, y), ch, font=font, fill=level)
        x += adv[i] + spacing
    m = np.asarray(mask, np.float32) / 255.0
    left = (W - total) / 2; right = left + total
    grad = gradient(left, right)
    ys, xs = np.nonzero(m > 0.05)
    top, bottom = (ys.min(), ys.max()) if len(ys) else (y, y + size)
    if style == 'tube':        # neon tube: coloured glass, white-hot core, wide glow
        core = np.asarray(mask.filter(ImageFilter.MinFilter(5)), np.float32) / 255.0
        body = grad * m[..., None]
        coreC = np.array(WHITE, np.float32)[None, None, :] * core[..., None]
        glowSrc = Image.fromarray(np.clip(body, 0, 255).astype(np.uint8))
    elif style == 'metal':     # forged: a hot gradient top to bottom, a bright rim
        vert = np.clip((np.arange(H)[:, None] - top) / max(1, bottom - top), 0, 1)
        hot = np.stack([255 + 0 * vert, 70 + 150 * (1 - vert), 20 + 60 * (1 - vert) ** 3], -1).astype(np.float32)
        body = hot * m[..., None]
        edge = np.asarray(mask.filter(ImageFilter.FIND_EDGES), np.float32) / 255.0
        coreC = np.array((255, 240, 200), np.float32)[None, None, :] * np.clip(edge, 0, 1)[..., None] * 0.6
        glowSrc = Image.fromarray(np.clip(grad * m[..., None], 0, 255).astype(np.uint8))
    elif style == 'stripe':    # 80s chrome stripes: the font's own lines, lit
        body = grad * m[..., None]
        vert = (np.arange(H)[:, None] - top) / max(1, bottom - top)
        shine = np.clip(1.25 - np.abs(vert - 0.45) * 1.5, 0, 1)
        coreC = np.array(WHITE, np.float32)[None, None, :] * (m * shine * 0.55)[..., None]
        glowSrc = Image.fromarray(np.clip(body, 0, 255).astype(np.uint8))
    elif style == 'terminal':  # a phosphor screen: scanlines through the letters, a bright edge
        lines = ((np.arange(H) % 4) < 3).astype(np.float32)[:, None]
        body = grad * m[..., None] * (0.55 + 0.45 * lines)[..., None]
        coreC = np.array(WHITE, np.float32)[None, None, :] * (m * lines * 0.35)[..., None]
        glowSrc = Image.fromarray(np.clip(grad * m[..., None], 0, 255).astype(np.uint8))
    else:                      # 'carved' / 'clean': solid letters, lit edge, softer glow
        vert = np.clip((np.arange(H)[:, None] - top) / max(1, bottom - top), 0, 1)
        body = grad * m[..., None] * (0.55 + 0.45 * (1 - vert))[..., None]
        edge = np.asarray(mask.filter(ImageFilter.FIND_EDGES), np.float32) / 255.0
        coreC = np.array(WHITE, np.float32)[None, None, :] * np.clip(edge * 0.8, 0, 1)[..., None]
        glowSrc = Image.fromarray(np.clip(body, 0, 255).astype(np.uint8))
    g1 = np.asarray(glowSrc.filter(ImageFilter.GaussianBlur(26)), np.float32)
    g2 = np.asarray(glowSrc.filter(ImageFilter.GaussianBlur(9)), np.float32)
    sign = np.clip(g1 * (0.9 if style == 'tube' else 0.6) + g2 * (1.0 if style == 'tube' else 0.6) + body, 0, 255)
    sign = 255 - (255 - sign) * (255 - coreC) / 255
    alpha = np.clip(np.maximum(m, np.asarray(mask.filter(ImageFilter.GaussianBlur(30)), np.float32) / 255 * 3), 0, 1)
    shade = np.zeros((H, W), np.float32); shade[max(0, top - 50):bottom + 60, :] = 0.6 + shadeExtra
    shade = np.asarray(Image.fromarray((shade * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(40)), np.float32) / 255
    return sign, alpha, shade

def forgedTitle(text, fontFile, size, y, variation=None, spacing=0):
    sys.path.insert(0, HERE)
    from forged import forged
    layer, al, glow = forged(text, FONTS + '/' + fontFile, size, W, H, y, variation, spacing)
    L = np.asarray(layer, np.float32); A = np.asarray(al, np.float32) / 255; G = np.asarray(glow, np.float32)
    sign = L * A[..., None] + G * (1 - A[..., None])
    alpha = np.clip(np.maximum(A, G.max(axis=2) / 255 * 1.6), 0, 1)
    ys = np.nonzero(A.max(axis=1) > 0.05)[0]
    shade = np.zeros((H, W), np.float32); shade[max(0, ys.min() - 50):ys.max() + 60, :] = 0.85
    shade = np.asarray(Image.fromarray((shade * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(40)), np.float32) / 255
    return sign, alpha, shade

def blend(region, scene, sign, alpha, shade, strength):
    xs = np.arange(W); ys = np.arange(H)
    fx = np.clip(np.minimum(xs / 160, (W - 1 - xs) / 160), 0, 1)
    fy = np.clip(np.minimum(ys / 90, (H - 1 - ys) / 90), 0, 1)
    fade = fy[:, None] * fx[None, :]
    sc = np.asarray(scene, np.float32)
    lit = 255 - (255 - region) * (255 - sc) / 255
    k = (fade * strength)[..., None]
    region = region * (1 - k) + lit * k
    region = region * (1 - (shade * fx[None, :])[..., None])
    litT = 255 - (255 - region) * (255 - sign) / 255
    a = (alpha * fx[None, :])[..., None]
    return region * (1 - a) + litT * a

def compose(bank, scene, sign, alpha, shade, name, code, strength=0.62):
    flat = np.zeros((H, W, 3), np.float32) + np.array(LIST_BG, np.float32)
    art = blend(flat, scene, sign, alpha, shade, strength)
    Image.fromarray(np.clip(art, 0, 255).astype(np.uint8)).save(f'{OUT}/art_{code}.jpg', quality=86, optimize=True, progressive=True)
    if SHOTS:
        base = np.asarray(Image.open(f'{SHOTS}/bank{bank}.png').convert('RGB'), np.float32)
        base[Y0:Y0 + H, X0:X0 + W] = blend(base[Y0:Y0 + H, X0:X0 + W].copy(), scene, sign, alpha, shade, strength)
        Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).crop((380, 200, 2360, 1500)).save(f'{SHOTS}/mock-{name}.png')

def rain(sc, n=900, seed=3, hz=None):
    r = random.Random(seed)
    for _ in range(n):
        x, y, L, b = r.randint(-100, W), r.randint(-60, H), r.randint(18, 60), r.random()
        c = dim(hue(x / W), 0.15 + 0.55 * b * b)
        sc.t.line([(x, y), (x + L * 0.22, y + L)], fill=c, width=1 if b < 0.85 else 2)

# ---------------------------------------------------------------------------------------------------------------
def neonrain():
    # A rain-soaked neon city at night (the scene the owner approved first, kept as drawn).
    random.seed(7)
    GRID=GRIDC
    art=Image.new('RGB',(W,H),(0,0,0)); d=ImageDraw.Draw(art)
    glow=Image.new('RGB',(W,H),(0,0,0)); g=ImageDraw.Draw(glow)
    hz=int(H*0.64)
    # sky haze: a low red glow along the horizon
    for y in range(hz):
        t=(y/hz)**3
        c=mix((6,0,4),(70,6,22),t)
        d.line([(0,y),(W,y)],fill=c)
    # towers: back rank dim, front rank brighter, each with a neon edge and window dots
    def tower(x,w,h,bright,col):
        top=hz-h
        d.rectangle([x,top,x+w,hz],fill=(4,0,3))
        for y in range(top+10,hz-6,14):
            for xx in range(x+6,x+w-4,10):
                if random.random()<0.22*bright:
                    c=mix((0,0,0),ORANGE,0.35+0.5*random.random()*bright)
                    d.rectangle([xx,y,xx+3,y+5],fill=c)
        e=mix((0,0,0),col,bright)
        g.line([(x,hz),(x,top),(x+w,top),(x+w,hz)],fill=e,width=5)
        d.line([(x,hz),(x,top),(x+w,top),(x+w,hz)],fill=mix(e,(255,255,255),0.25),width=2)
        if random.random()<0.6:   # an aerial light
            g.ellipse([x+w//2-6,top-30,x+w//2+6,top-18],fill=RED)
            d.line([(x+w//2,top),(x+w//2,top-24)],fill=e,width=2)
    x=-20
    while x<W:
        w=random.randint(50,110); h=random.randint(220,520)
        tower(x,w,h,0.35,hue(x/W)); x+=w+random.randint(4,20)
    x=-40
    while x<W:
        w=random.randint(70,150); h=random.randint(120,380)
        if random.random()<0.25: h=random.randint(520,700)
        tower(x,w,h,0.85,hue(x/W)); x+=w+random.randint(30,90)
    # vertical neon signs: glyph-like bars, no words
    for sx in (190,610,900):
        sy=hz-random.randint(320,460); col=hue(sx/W)
        g.rectangle([sx,sy,sx+22,sy+150],outline=col,width=6)
        for k in range(5):
            yy=sy+14+k*27
            d.rectangle([sx+6,yy,sx+16,yy+12],fill=mix(col,(255,255,255),0.3))
            g.rectangle([sx+4,yy-2,sx+18,yy+14],fill=col)
    # flying traffic: light streaks with trails
    for _ in range(9):
        fx=random.randint(0,W); fy=random.randint(120,hz-260); L=random.randint(40,120); col=random.choice([ORANGE,PINK,RED])
        for k in range(L):
            c=mix((0,0,0),col,(k/L)**2)
            d.point((fx+k,fy),fill=c); g.point((fx+k,fy),fill=c)
        g.ellipse([fx+L-5,fy-4,fx+L+5,fy+4],fill=(255,220,200))
    # the wet grid floor in perspective, the towers' lights smeared in it
    for y in range(hz,H):
        t=(y-hz)/(H-hz)
        d.line([(0,y),(W,y)],fill=mix((20,0,8),(4,0,2),t))
    refl=art.crop((0,hz-420,W,hz)).transpose(Image.FLIP_TOP_BOTTOM).resize((W,H-hz))
    refl=refl.filter(ImageFilter.GaussianBlur((2,10)))
    art.paste(ImageChops.add(art.crop((0,hz,W,H)),ImageChops.multiply(refl,Image.new('RGB',refl.size,(110,110,110)))),(0,hz))
    vx=W//2
    for i in range(1,26):        # rows getting closer
        t=(i/25)**2.1; y=hz+int(t*(H-hz))
        c=mix((0,0,0),GRID,0.35+0.65*t)
        d.line([(0,y),(W,y)],fill=c,width=1+int(2*t))
    for k in range(-18,19):     # lines to the vanishing point
        xb=vx+k*130
        d.line([(vx+k*6,hz),(xb,H)],fill=GRID,width=2)
    g.line([(0,hz),(W,hz)],fill=PINK,width=8)
    # rain: thin slanted streaks over everything, a few brighter
    rain=Image.new('RGB',(W,H),(0,0,0)); r=ImageDraw.Draw(rain)
    for _ in range(900):
        x=random.randint(-100,W); y=random.randint(-60,H); L=random.randint(18,60); b=random.random()
        c=mix((0,0,0),hue(min(1,max(0,x/W))),0.15+0.55*b*b)
        r.line([(x,y),(x+L*0.22,y+L)],fill=c,width=1 if b<0.85 else 2)
    # splashes on the floor
    for _ in range(60):
        x=random.randint(0,W); y=random.randint(hz+20,H-10); w=random.randint(6,18)
        r.ellipse([x-w,y-w//4,x+w,y+w//4],outline=mix((0,0,0),PINK,0.5))
    glowb=ImageChops.add(glow.filter(ImageFilter.GaussianBlur(14)),glow.filter(ImageFilter.GaussianBlur(4)))
    scene=ImageChops.add(ImageChops.add(art,glowb),rain)
    scene=ImageChops.add(scene,glow)
    s, a, sh = title('NEON RAIN', 'TiltNeon%5BXROT,YROT%5D.ttf', 165, 150, 'tube', broken=8)
    compose(5, scene, s, a, sh, 'neonrain', 'NR')

def starcourt():
    sc = Scene(); r = random.Random(5); hz = 820
    sc.sky(hz, low=(80, 8, 40), high=(4, 0, 8), power=2.0)
    sc.stars(500, hz - 60, seed=9)
    # the striped retro sun on the horizon
    cx, cy, R = W // 2, hz - 20, 300
    sun = Image.new('L', (W, H)); sd = ImageDraw.Draw(sun); sd.ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
    for i in range(8):     # the stripes thicken toward the bottom
        y = cy - 40 + i * 32; sd.rectangle([0, y, W, y + 4 + i * 3], fill=0)
    sd.rectangle([0, hz, W, H], fill=0)
    sm = np.asarray(sun, np.float32)[..., None] / 255
    vert = np.clip((np.arange(H)[:, None] - (cy - R)) / R, 0, 1)
    sunc = np.stack([255 + 0 * vert, 150 - 105 * vert, 50 + 60 * vert], -1)
    sunImg = Image.fromarray(np.clip(sunc * sm, 0, 255).astype(np.uint8))
    sc.art = ImageChops.add(sc.art, sunImg); sc.d = ImageDraw.Draw(sc.art)
    sc.halo = ImageChops.add(sc.halo, Image.fromarray(np.clip(sunc * sm * 0.35, 0, 255).astype(np.uint8))); sc.h = ImageDraw.Draw(sc.halo)
    # a mall's neon star sign and a palm on each side
    def star(cx, cy, R, col):
        pts = [(cx + R * (1 if i % 2 == 0 else 0.42) * math.cos(-math.pi / 2 + i * math.pi / 5),
                cy + R * (1 if i % 2 == 0 else 0.42) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
        sc.tube(pts, col, 3, 10, closed=True)
    star(180, 520, 70, PINK); star(930, 470, 55, ORANGE)
    def palm(x, col):
        trunk = [(x + 6 * math.sin(t / 3), hz - t * 26) for t in range(13)]
        sc.d.line(trunk, fill=(6, 0, 4), width=14); sc.tube(trunk, dim(col, 0.6), 2, 5)
        top = trunk[-1]
        for k in range(7):
            ang = -math.pi + k * math.pi / 6
            pts = [top] + [(top[0] + math.cos(ang) * s * 30, top[1] + math.sin(ang) * s * 18 + s * s * 4) for s in range(1, 6)]
            sc.tube(pts, col, 2, 6)
    palm(90, PINK); palm(1010, ORANGE)
    sc.floor(hz, rows=16, spread=140)
    s, a, sh = title('STARCOURT', 'Monoton-Regular.ttf', 130, 160, 'stripe')
    compose(7, sc.render(), s, a, sh, 'starcourt', 'SC')

def sandsea():
    sc = Scene(); r = random.Random(2); hz = 690
    sc.sky(hz + 200, low=(100, 30, 10), high=(10, 2, 4), power=1.8)
    # the low sun, the colossus standing on the horizon in front of it
    sc.h.ellipse([W // 2 - 190, hz - 300, W // 2 + 190, hz + 80], fill=(120, 30, 14))
    sc.d.ellipse([W // 2 - 140, hz - 250, W // 2 + 140, hz + 30], fill=(235, 70, 40))
    c0 = W // 2
    fig = [(c0 - 110, hz + 30), (c0 - 95, hz - 150), (c0 - 150, hz - 190), (c0 - 140, hz - 260), (c0 - 60, hz - 280),
           (c0 - 38, hz - 300), (c0 - 40, hz - 350), (c0, hz - 380), (c0 + 40, hz - 350), (c0 + 38, hz - 300),
           (c0 + 60, hz - 280), (c0 + 140, hz - 260), (c0 + 150, hz - 190), (c0 + 95, hz - 150), (c0 + 110, hz + 30)]
    sc.d.polygon(fig, fill=(12, 2, 2)); sc.tube(fig, RED, 2, 6, closed=True)
    for bx, bh in ((140, 170), (930, 120)):
        col = [(bx - 22, hz + 40), (bx - 22, hz - bh), (bx - 5, hz - bh - 18), (bx + 8, hz - bh + 6), (bx + 22, hz - bh - 8), (bx + 22, hz + 40)]
        sc.d.polygon(col, fill=(10, 1, 1)); sc.tube(col, dim(hue(bx / W), 0.7), 2, 5, closed=True)
    # dunes: ridges in layers, each a lit crest
    for layer in range(7):
        base = hz + 10 + layer * 85; amp = 30 + layer * 14; ph = r.uniform(0, 6)
        pts = [(x, base - amp * math.sin(x / (160 + layer * 40) + ph) - amp * 0.4 * math.sin(x / 63 + ph * 2)) for x in range(0, W + 10, 10)]
        sc.d.polygon(pts + [(W, H), (0, H)], fill=mix((30, 6, 4), (6, 1, 1), layer / 6))
        sc.tube(pts, hue(0.3 + layer * 0.1), 2, 7)
    # drifting sand
    for _ in range(500):
        x, y = r.randint(0, W), r.randint(hz - 200, H); L = r.randint(10, 40)
        sc.t.line([(x, y), (x + L, y - L * 0.08)], fill=dim(ORANGE, r.uniform(0.1, 0.45)))
    s, a, sh = title('SANDSEA', 'Cinzel%5Bwght%5D.ttf', 170, 150, 'carved', spacing=28, variation=[900])
    compose(8, sc.render(), s, a, sh, 'sandsea', 'SS')

def lightcycle():
    sc = Scene(); hz = 520
    sc.sky(hz, low=(60, 4, 22), high=(4, 0, 4))
    sc.floor(hz, rows=30, spread=110)
    def proj(gx, gz):   # floor coordinates (x across, z away) to the screen
        z = max(gz, 0.15); return (W / 2 + gx * 520 / z, hz + 300 / z)
    def trail(path, col):
        pts = [proj(x, z) for x, z in path]
        sc.g.line(pts, fill=col, width=20); sc.d.line(pts, fill=mix(col, WHITE, 0.45), width=5)
        # the wall each trail leaves: its height falls with distance
        for (x0, z0), (x1, z1) in zip(path, path[1:]):
            for k in range(16):
                t = k / 16; x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
                p = proj(x, z); h = 90 / max(z, 0.15)
                sc.g.line([p, (p[0], p[1] - h)], fill=dim(col, 0.35), width=3)
        hx, hy = pts[-1]; sc.g.ellipse([hx - 16, hy - 16, hx + 16, hy + 16], fill=WHITE)
    trail([(-1.4, 9), (-1.4, 4), (-0.3, 4), (-0.3, 1.6), (0.25, 1.6), (0.25, 0.9)], PINK)
    trail([(1.8, 10), (1.8, 6), (0.9, 6), (0.9, 2.4), (1.2, 2.4), (1.2, 1.2)], ORANGE)
    sc.stars(140, hz - 40, seed=4)
    s, a, sh = title('LIGHTCYCLE', 'Orbitron%5Bwght%5D.ttf', 128, 150, 'tube', spacing=8, variation=[900])
    compose(9, sc.render(), s, a, sh, 'lightcycle', 'LC')

def lastlight():
    sc = Scene(); r = random.Random(8)
    sc.stars(900, H, seed=12)
    cx, cy = W // 2, 640
    # the accretion ring, flattened, and its light bent up over the top
    for k in range(40):
        t = k / 39; col = hue(t)
        sc.g.ellipse([cx - 420 + k * 2, cy - 70 + k, cx + 420 - k * 2, cy + 70 - k], outline=dim(col, 0.5), width=3)
    sc.d.ellipse([cx - 400, cy - 40, cx + 400, cy + 40], outline=mix(ORANGE, WHITE, 0.4), width=3)
    for k in range(14):
        sc.h.arc([cx - 210 - k * 3, cy - 220 - k * 3, cx + 210 + k * 3, cy + 220 + k * 3], 180, 360, fill=dim(hue(k / 13), 0.8), width=3)
        if k % 4 == 0: sc.d.arc([cx - 210 - k * 3, cy - 220 - k * 3, cx + 210 + k * 3, cy + 220 + k * 3], 180, 360, fill=dim(hue(k / 13), 0.9), width=1)
    sc.d.ellipse([cx - 175, cy - 175, cx + 175, cy + 175], fill=(0, 0, 0))     # the dark at the centre
    sc.d.arc([cx - 178, cy - 178, cx + 178, cy + 178], 0, 360, fill=mix(PINK, WHITE, 0.3), width=2)
    sc.d.line([(cx - 400, cy), (cx + 400, cy)], fill=(0, 0, 0), width=2)
    sc.d.chord([cx - 410, cy - 2, cx + 410, cy + 42], 0, 180, fill=(0, 0, 0))
    sc.d.arc([cx - 400, cy - 40, cx + 400, cy + 40], 0, 180, fill=mix(ORANGE, WHITE, 0.5), width=4)
    sc.g.arc([cx - 400, cy - 40, cx + 400, cy + 40], 0, 180, fill=ORANGE, width=14)
    # a planet's edge below, a lone figure on it, lit by the ring
    sc.d.ellipse([-900, 1080, W + 900, 2600], fill=(6, 1, 2)); sc.tube([(x, 1080 + (x - W / 2) ** 2 / 9000) for x in range(0, W, 20)], RED, 2, 8)
    fx = 760; fy = 1080 + (fx - W / 2) ** 2 / 9000
    sc.d.line([(fx, fy), (fx, fy - 26)], fill=WHITE, width=3); sc.d.ellipse([fx - 4, fy - 34, fx + 4, fy - 26], fill=WHITE)
    s, a, sh = title('LAST LIGHT', 'CormorantGaramond%5Bwght%5D.ttf', 118, 160, 'clean', spacing=14, variation=[300])
    compose(10, sc.render(), s, a, sh, 'lastlight', 'LL')

def dreamstate():
    sc = Scene(); r = random.Random(14); hz = 640
    # two cities: one on the floor, one hanging from the ceiling, folding toward each other
    def city(floorY, up, seed):
        rr = random.Random(seed); x = -20
        while x < W:
            w = rr.randint(50, 120); h = rr.randint(80, 300) * (1 - abs(x + w / 2 - W / 2) / W * 0.6)
            y1 = floorY - h if up else floorY + h
            sc.d.rectangle([x, min(floorY, y1), x + w, max(floorY, y1)], fill=(6, 0, 4))
            sc.tube([(x, floorY), (x, y1), (x + w, y1), (x + w, floorY)], dim(hue(x / W), 0.75), 2, 5)
            for yy in range(int(min(floorY, y1)) + 8, int(max(floorY, y1)) - 4, 16):
                for xx in range(x + 6, x + w - 4, 12):
                    if rr.random() < 0.18: sc.d.rectangle([xx, yy, xx + 3, yy + 5], fill=dim(ORANGE, 0.6))
            x += w + rr.randint(6, 30)
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=mix((40, 2, 16), (4, 0, 4), abs(y - hz) / hz))
    sc.floor(hz + 160, rows=14, spread=120)
    ceil = Image.new('RGB', (W, H)); sc_c = ImageDraw.Draw(ceil)
    city(hz + 160, True, 3)
    # the ceiling: the floor and its city mirrored, a little darker
    top = sc.art.crop((0, hz + 160 - 320, W, H)).transpose(Image.FLIP_TOP_BOTTOM)
    top = ImageChops.multiply(top, Image.new('RGB', top.size, (170, 170, 170)))
    sc.art.paste(top.crop((0, top.size[1] - (hz - 140), W, top.size[1])), (0, 0))
    topg = sc.glow.crop((0, hz + 160 - 320, W, H)).transpose(Image.FLIP_TOP_BOTTOM)
    sc.glow.paste(topg.crop((0, topg.size[1] - (hz - 140), W, topg.size[1])), (0, 0))
    # an endless staircase floating between them
    cx, cy = W // 2, hz + 30
    def iso(x, y, z): return (cx + (x - y) * 60, cy - 60 + (x + y) * 30 - z * 60)
    steps = [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (3, 2), (3, 3), (2, 3), (1, 3), (0, 3), (0, 2), (0, 1)]
    order = sorted(range(len(steps)), key=lambda i: steps[i][0] + steps[i][1])     # far steps first
    for i in order:
        x, y = steps[i]; z = i * 0.32
        face = [iso(x, y, z), iso(x + 1, y, z), iso(x + 1, y + 1, z), iso(x, y + 1, z)]
        sc.d.polygon(face, fill=(16, 2, 8))
        for a_, b_ in ((iso(x, y + 1, z), iso(x, y + 1, z - 0.32 * 3)), (iso(x + 1, y + 1, z), iso(x + 1, y + 1, z - 0.32 * 3))):
            sc.tube([a_, b_], dim(PINK, 0.6), 1, 4)
        sc.tube(face, mix(WHITE, hue(i / 11), 0.5), 2, 7, closed=True)
    s, a, sh = title('DREAMSTATE', 'JuliusSansOne-Regular.ttf', 112, 120, 'clean', spacing=22, shadeExtra=0.3)
    compose(12, sc.render(), s, a, sh, 'dreamstate', 'DR')


def hellforge():
    # A hell gate: a horned stone arch over a burning rune circle, a lava sea pouring from it, spiked fortress towers
    # and jagged mountains under a crimson sky, ash and embers in the air.
    sc = Scene(); r = random.Random(31); hz = 800
    sc.sky(hz, low=(120, 10, 6), high=(10, 0, 2), power=1.6)
    for k in range(6):   # storm bands lit from below
        y = r.randint(120, hz - 250); sc.h.rectangle([0, y, W, y + r.randint(10, 30)], fill=dim(RED, 0.5))
    # jagged mountains, rims lit
    pts = [(0, hz)]; x = 0
    while x < W:
        x += r.randint(30, 70); pts.append((x, hz - r.randint(60, 260)))
    pts.append((W, hz)); sc.d.polygon(pts, fill=(14, 1, 2)); sc.tube(pts[1:-1], dim(RED, 0.7), 2, 6)
    # fortress towers either side: tall, spiked, a lit slit in each
    for tx, th in ((80, 420), (170, 300), (900, 360), (1000, 470)):
        w = 56; top = hz - th
        tw = [(tx - w // 2, hz), (tx - w // 2, top + 40), (tx - w // 2 - 14, top + 20), (tx, top - 50), (tx + w // 2 + 14, top + 20), (tx + w // 2, top + 40), (tx + w // 2, hz)]
        sc.d.polygon(tw, fill=(8, 0, 1)); sc.tube(tw, dim(hue(tx / W), 0.8), 2, 6)
        for k in range(3):
            yy = top + 80 + k * 70; sc.d.rectangle([tx - 4, yy, tx + 4, yy + 26], fill=ORANGE); sc.g.rectangle([tx - 6, yy - 2, tx + 6, yy + 28], fill=ORANGE)
    # the lava sea and rivers running to us
    for y in range(hz, H):
        t = (y - hz) / (H - hz); sc.d.line([(0, y), (W, y)], fill=mix((40, 4, 2), (12, 1, 1), t))
    cx = W // 2
    for k in range(-4, 5):
        pts = [(cx + k * 10, hz + 10)]; x = cx + k * 10; y = hz + 10
        while y < H:
            y += r.randint(24, 46); x += k * (6 + (y - hz) / 18) + r.randint(-14, 14); pts.append((x, y))
        sc.g.line(pts, fill=dim(RED, 0.8), width=10 + abs(k)); sc.d.line(pts, fill=(255, 120, 50), width=3)
    for i in range(1, 16):   # the grid, faint, under the lava
        t = (i / 15) ** 2.1; y = hz + int(t * (H - hz)); sc.d.line([(0, y), (W, y)], fill=dim(GRIDC, 0.3 + 0.5 * t))
    # the gate: a pointed arch of stone with horns, and the portal burning in it
    gw, gh, gy = 230, 470, hz + 30
    def arch(w, h):
        hs = h * 0.45; R = 1.7 * w; ccx = cx + (R - w); ccy = gy - hs
        tApex = math.acos(-(R - w) / R)
        left = [(cx - w, gy)]
        for k in range(25):
            t = math.pi - (math.pi - tApex) * k / 24
            left.append((ccx + R * math.cos(t), ccy - R * math.sin(t)))
        right = [(2 * cx - x, y) for x, y in reversed(left)]
        return left + right[1:]
    outer = arch(gw + 60, gh + 70); inner = arch(gw, gh)
    sc.d.polygon(outer, fill=(18, 2, 2))
    # portal fire: a swirl of radial flames inside the arch
    portal = Image.new('L', (W, H)); ImageDraw.Draw(portal).polygon(inner, fill=255)
    fire = Image.new('RGB', (W, H)); fd = ImageDraw.Draw(fire)
    pcx, pcy = cx, gy - gh * 0.5
    for _ in range(420):
        a = r.uniform(0, 2 * math.pi); r0 = r.uniform(0, 60); r1 = r0 + r.uniform(60, 330); tw_ = r.uniform(0.3, 0.9)
        p0 = (pcx + math.cos(a) * r0, pcy + math.sin(a) * r0 * 1.2); p1 = (pcx + math.cos(a + tw_) * r1, pcy + math.sin(a + tw_) * r1 * 1.2)
        fd.line([p0, p1], fill=mix(RED, ORANGE, r.random()), width=r.randint(2, 5))
    fd.ellipse([pcx - 50, pcy - 60, pcx + 50, pcy + 60], fill=(255, 150, 90))
    fire = fire.filter(ImageFilter.GaussianBlur(3))
    sc.art.paste(fire, (0, 0), portal); sc.h.polygon(inner, fill=(150, 20, 10))
    sc.glow.paste((0, 0, 0), (0, 0), portal)   # nothing behind shows through the gate
    # the rune circle in the fire: rings and angular marks of our own
    for rad in (175, 150):
        sc.d.ellipse([pcx - rad, pcy - rad * 1.15, pcx + rad, pcy + rad * 1.15], outline=(255, 130, 80), width=3)
    for k in range(18):
        a = k / 18 * 2 * math.pi; x, y = pcx + math.cos(a) * 162, pcy + math.sin(a) * 162 * 1.15
        g1 = [(x - 7, y - 9), (x + 7, y - 9), (x - 7, y + 9)] if k % 3 == 0 else [(x, y - 10), (x, y + 10), (x + 8, y)] if k % 3 == 1 else [(x - 8, y), (x + 8, y), (x, y - 10), (x, y + 10)]
        sc.d.line(g1, fill=(255, 170, 120), width=3)
    sc.tube(outer, RED, 3, 9, closed=True); sc.tube(inner, ORANGE, 2, 8, closed=True)
    # the horns curling up from the arch's shoulders
    for side in (-1, 1):
        base = (cx + side * (gw + 40), gy - gh * 0.62)
        horn = [(base[0] + side * (60 * math.sin(t * 2.4)), base[1] - 230 * t + 80 * t * t) for t in [i / 14 for i in range(15)]]
        sc.d.line(horn, fill=(18, 2, 2), width=30); sc.tube(horn, RED, 3, 10)
    # ash falling, embers rising
    for _ in range(300):
        x, y = r.randint(0, W), r.randint(0, H); sc.t.point((x, y), fill=dim((200, 160, 150), r.uniform(0.1, 0.5)))
    for _ in range(220):
        x, y = r.randint(0, W), r.randint(200, H); L = r.randint(4, 14)
        sc.t.line([(x, y), (x + r.randint(-3, 3), y - L)], fill=dim(ORANGE, r.uniform(0.4, 1)), width=2)
    s, a, sh = forgedTitle('HELLFORGE', 'BlackHanSans-Regular.ttf', 150, 110)
    compose(6, sc.render(), s, a, sh, 'hellforge', 'HF')

def hardwired():
    # Falling code: columns of digits and symbols in the family's colours, a corridor of it closing toward a door of
    # white light at the far end of the grid, a lone figure walking to it. A terminal's title with a cursor.
    sc = Scene(); r = random.Random(41); hz = 760
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=mix((14, 0, 4), (2, 0, 1), abs(y - hz) / hz))
    glyphs = '0123456789ABCDEF<>=+*#:;|/\\'
    for depth, size, gap, bright in ((2, 16, 20, 0.35), (1, 22, 30, 0.6), (0, 30, 44, 1.0)):
        font = ImageFont.truetype(FONTS + '/ShareTechMono-Regular.ttf', size)
        for col in range(-1, W // gap + 1):
            x = col * gap + r.randint(-4, 4)
            if abs(x - W / 2) < 120 * (depth + 1) * 0.6 and depth == 0: continue   # leave the corridor open
            length = r.randint(6, 26); head = r.randint(-200, H)
            for k in range(length):
                y = head - k * size
                if y < -size or y > hz + 40: continue
                t = k / length
                if k == 0: c = mix(WHITE, PINK, 0.15)
                else: c = dim(hue(x / W), bright * (1 - t) ** 1.3)
                (sc.t if k == 0 else sc.d).text((x, y), r.choice(glyphs), font=font, fill=dim(c, bright if k else 1))
                if k == 0: sc.g.ellipse([x + size * 0.1, y + size * 0.35, x + size * 0.5, y + size * 0.85], fill=dim(PINK, bright * 0.7))
    sc.floor(hz, rows=22, spread=120)
    # code running down the floor's lines toward us, faint
    for k in range(-9, 10):
        for j in range(8):
            t = (j + r.random()) / 8; y = hz + (t ** 2.1) * (H - hz); x = W / 2 + k * 6 + (k * 120 - k * 6) * (t ** 2.1)
            sc.t.rectangle([x - 2, y - 3, x + 2, y + 3], fill=dim(hue(0.5 + k / 20), 0.5 * t))
    # the door of light at the corridor's end, and someone walking to it
    dx, dy = W // 2, hz - 4
    sc.h.rectangle([dx - 60, dy - 210, dx + 60, dy + 10], fill=(255, 200, 180))
    sc.d.rectangle([dx - 34, dy - 150, dx + 34, dy], fill=(255, 240, 232)); sc.g.rectangle([dx - 40, dy - 156, dx + 40, dy + 4], fill=WHITE)
    fx, fy = dx, hz + 230     # someone in a long coat walking to the door, back to us, rim-lit by it
    coat = [(fx - 30, fy - 150), (fx + 30, fy - 150), (fx + 36, fy - 120), (fx + 52, fy - 26), (fx + 6, fy - 22), (fx, fy - 40),
            (fx - 6, fy - 22), (fx - 52, fy - 26), (fx - 36, fy - 120)]
    sc.d.polygon(coat, fill=(0, 0, 0))
    sc.d.rectangle([fx - 20, fy - 26, fx - 8, fy + 6], fill=(0, 0, 0)); sc.d.rectangle([fx + 8, fy - 26, fx + 20, fy + 6], fill=(0, 0, 0))
    sc.d.ellipse([fx - 15, fy - 186, fx + 15, fy - 150], fill=(0, 0, 0))
    rim = mix(WHITE, PINK, 0.4)
    sc.d.arc([fx - 15, fy - 186, fx + 15, fy - 150], 200, 340, fill=rim, width=2)
    sc.d.line([(fx - 36, fy - 120), (fx - 30, fy - 150), (fx + 30, fy - 150), (fx + 36, fy - 120)], fill=rim, width=2)
    sc.g.line([(fx - 36, fy - 120), (fx - 30, fy - 150), (fx + 30, fy - 150), (fx + 36, fy - 120)], fill=dim(PINK, 0.6), width=5)
    s, a, sh = title('HARDWIRED_', 'VT323-Regular.ttf', 190, 120, 'terminal', spacing=2, shadeExtra=0.3)
    compose(11, sc.render(), s, a, sh, 'hardwired', 'HW')


# ---- batch 2 ----------------------------------------------------------------------------------------------------
def negativespace():
    # Almost nothing: a piano's keys running away into the dark, one key lit, dust in a single beam of light.
    sc = Scene(); r = random.Random(51); hz = 700
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=mix((10, 1, 4), (2, 0, 1), abs(y - hz) / H))
    sc.h.polygon([(W * 0.50, 0), (W * 0.62, 0), (W * 0.62, H * 0.82), (W * 0.36, H * 0.82)], fill=(70, 14, 22))   # the beam
    def proj(gx, gz):
        z = max(gz, 0.3); return (W * 0.5 + gx * 520 / z, hz + 300 / z)
    keys = []
    for i in range(40):                 # white keys: each across the view, one after another away from us
        z0 = 1.0 + i * 0.32; z1 = z0 + 0.29
        keys.append((z0, z1, i))
    for z0, z1, i in reversed(keys):    # far ones first
        quad = [proj(-0.9, z0), proj(0.9, z0), proj(0.9, z1), proj(-0.9, z1)]
        lit = i == 6
        sc.d.polygon(quad, fill=(70, 12, 24) if lit else (14, 3, 7))
        sc.tube([quad[0], quad[1]], dim(hue(0.15 + i / 60), 0.95 if lit else 0.4), 1, 4)
        if lit: sc.g.polygon(quad, fill=(160, 24, 60))
        if i % 7 not in (2, 6):         # a black key between: shorter, raised on the right
            bz0, bz1 = z1 - 0.1, z1 + 0.13
            bk = [proj(0.15, bz0), proj(0.9, bz0), proj(0.9, bz1), proj(0.15, bz1)]
            up = 26 / max(bz0, 0.3)
            bk = [(x, y - up) for x, y in bk]
            sc.d.polygon(bk, fill=(4, 0, 2)); sc.tube(bk, dim(hue(0.3 + i / 60), 0.35), 1, 3, closed=True)
    for _ in range(260):             # dust in the beam
        y = r.uniform(0, H); x = W * 0.45 + (W * 0.2) * (1 - y / H) + r.uniform(-90, 90)
        sc.t.point((x, y), fill=dim(WHITE, r.uniform(0.2, 0.8)))
    s, a, sh = title('NEGATIVE SPACE', 'Raleway%5Bwght%5D.ttf', 84, 170, 'clean', spacing=18, variation=[200])
    compose(13, sc.render(), s, a, sh, 'negativespace', 'NS')

def nightdrive():
    # A highway at night: the road's dashes racing to a skyline, streetlights passing, a car's tail lights ahead,
    # a low moon; the title a hot-pink neon script.
    sc = Scene(); r = random.Random(52); hz = 640
    sc.sky(hz, low=(110, 14, 50), high=(6, 0, 6), power=2.2)
    sc.h.ellipse([780, 180, 920, 320], fill=(120, 40, 60)); sc.d.ellipse([805, 205, 895, 295], fill=(255, 170, 160))
    x = -20
    while x < W:   # the far city
        w = r.randint(30, 70); h = r.randint(40, 170)
        sc.d.rectangle([x, hz - h, x + w, hz], fill=(10, 0, 6)); sc.tube([(x, hz), (x, hz - h), (x + w, hz - h), (x + w, hz)], dim(hue(x / W), 0.5), 1, 4)
        x += w + r.randint(2, 12)
    for y in range(hz, H): sc.d.line([(0, y), (W, y)], fill=mix((24, 2, 10), (4, 0, 2), (y - hz) / (H - hz)))
    vx = W // 2
    sc.tube([(vx - 8, hz), (-200, H)], RED, 2, 8); sc.tube([(vx + 8, hz), (W + 200, H)], RED, 2, 8)   # the road's edges
    for k in range(14):              # the dashes, longer as they come
        t0 = (k / 14) ** 2.2; t1 = ((k + 0.5) / 14) ** 2.2
        y0, y1 = hz + t0 * (H - hz), hz + t1 * (H - hz)
        sc.d.polygon([(vx - 2 - 18 * t0, y0), (vx + 2 + 18 * t0, y0), (vx + 2 + 18 * t1, y1), (vx - 2 - 18 * t1, y1)], fill=(255, 200, 170))
    for k in range(1, 8):            # streetlights, both sides
        t = (k / 8) ** 2; y = hz + t * (H - hz)
        for side in (-1, 1):
            x = vx + side * (30 + t * 760); top = y - 40 - t * 520
            sc.d.line([(x, y), (x, top)], fill=dim(ORANGE, 0.5), width=max(1, int(4 * t)))
            sc.d.line([(x, top), (x - side * 40 * t, top)], fill=dim(ORANGE, 0.5), width=max(1, int(4 * t)))
            sc.h.ellipse([x - side * 40 * t - 40 * t - 6, top - 10, x - side * 40 * t + 40 * t + 6, top + 50 * t + 10], fill=(160, 70, 30))
            sc.g.ellipse([x - side * 40 * t - 10 * t - 3, top - 3, x - side * 40 * t + 10 * t + 3, top + 6 * t + 3], fill=ORANGE)
    cy = hz + 140                     # the car ahead: its body dark, tail lights bright
    sc.d.rounded_rectangle([vx - 90, cy - 40, vx + 90, cy + 20], 14, fill=(6, 0, 3)); sc.d.polygon([(vx - 60, cy - 40), (vx - 40, cy - 75), (vx + 40, cy - 75), (vx + 60, cy - 40)], fill=(6, 0, 3))
    sc.tube([(vx - 60, cy - 40), (vx - 40, cy - 75), (vx + 40, cy - 75), (vx + 60, cy - 40)], dim(PINK, 0.6), 1, 4)
    for side in (-1, 1):
        sc.g.rectangle([vx + side * 82 - 18, cy - 20, vx + side * 82 + 18, cy - 8], fill=RED); sc.d.rectangle([vx + side * 82 - 14, cy - 18, vx + side * 82 + 14, cy - 10], fill=(255, 120, 110))
        sc.h.ellipse([vx + side * 82 - 60, cy - 50, vx + side * 82 + 60, cy + 20], fill=(150, 10, 20))
    s, a, sh = title('Nightdrive', 'Yellowtail-Regular.ttf', 200, 90, 'tube')
    compose(14, sc.render(), s, a, sh, 'nightdrive', 'ND')

def unspoken():
    # Inside the vessel's dark chamber, looking at the vast glass wall: beyond it, bright swirling mist and a dark
    # shape half seen in it; a lone figure stands small at the foot of the glass, a hand raised to it.
    sc = Scene(); r = random.Random(53)
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=mix((10, 2, 4), (2, 0, 1), y / H))
    gx0, gy0, gx1, gy1 = 150, 300, 950, 1020          # the glass
    mist = Image.new('RGB', (W, H)); md = ImageDraw.Draw(mist)
    for y in range(gy0, gy1):
        t = (y - gy0) / (gy1 - gy0); md.line([(gx0, y), (gx1, y)], fill=mix((96, 34, 44), (34, 8, 16), t))
    for _ in range(70):                               # swirls of mist
        cx_, cy_ = r.randint(gx0, gx1), r.randint(gy0, gy1); rr = r.randint(40, 160)
        md.ellipse([cx_ - rr, cy_ - rr * 0.5, cx_ + rr, cy_ + rr * 0.5], fill=mix((120, 40, 50), (190, 90, 80), r.random()))
    mist = mist.filter(ImageFilter.GaussianBlur(34))
    shape = Image.new('L', (W, H)); sd = ImageDraw.Draw(shape)   # something vast, half seen in the mist
    sd.ellipse([430, 430, 680, 760], fill=200); sd.polygon([(470, 700), (440, 1000), (500, 1000), (540, 740)], fill=170)
    sd.polygon([(640, 700), (690, 1000), (630, 1000), (590, 740)], fill=170)
    shape = shape.filter(ImageFilter.GaussianBlur(26))
    mist = Image.composite(Image.new('RGB', (W, H), (8, 2, 4)), mist, shape)
    gmask = Image.new('L', (W, H)); ImageDraw.Draw(gmask).rectangle([gx0, gy0, gx1, gy1], fill=255)
    sc.art.paste(mist, (0, 0), gmask)
    sc.h.rectangle([gx0 - 20, gy0 - 20, gx1 + 20, gy1 + 20], fill=(90, 34, 40))      # the glass's light spilling out
    sc.tube([(gx0, gy0), (gx1, gy0), (gx1, gy1), (gx0, gy1)], mix(PINK, WHITE, 0.35), 2, 8, closed=True)
    for k in range(1, 4):                              # the frame's bars: tall panes, a ledge across
        x = gx0 + k * (gx1 - gx0) / 4; sc.d.rectangle([x - 7, gy0, x + 7, gy1], fill=(4, 0, 2))
        sc.tube([(x, gy0), (x, gy1)], dim(hue(k / 4), 0.55), 1, 5)
    sc.d.rectangle([gx0, gy1 - 60, gx1, gy1 - 48], fill=(4, 0, 2)); sc.tube([(gx0, gy1 - 54), (gx1, gy1 - 54)], dim(ORANGE, 0.5), 1, 5)
    for y in range(gy1, H):                            # the chamber's floor, the glass reflected in it
        t = (y - gy1) / (H - gy1); sc.d.line([(0, y), (W, y)], fill=mix((40, 12, 16), (4, 0, 2), t ** 0.5))
    fx, fy = 470, gy1 + 30                             # the figure, a hand raised to the glass
    sc.d.polygon([(fx - 14, fy), (fx - 18, fy - 70), (fx - 12, fy - 104), (fx + 12, fy - 104), (fx + 18, fy - 70), (fx + 14, fy)], fill=(0, 0, 0))
    sc.d.ellipse([fx - 11, fy - 128, fx + 11, fy - 104], fill=(0, 0, 0))
    sc.d.line([(fx + 12, fy - 98), (fx + 30, fy - 140), (fx + 34, fy - 170)], fill=(0, 0, 0), width=8)
    sc.d.arc([fx - 11, fy - 128, fx + 11, fy - 104], 180, 360, fill=mix(PINK, WHITE, 0.4), width=2)
    sc.g.ellipse([fx + 24, fy - 186, fx + 46, fy - 162], fill=(255, 190, 180))            # where the hand meets the glass
    s, a, sh = title('UNSPOKEN', 'JosefinSans%5Bwght%5D.ttf', 120, 110, 'clean', spacing=40, variation=[200], shadeExtra=0.2)
    compose(15, sc.render(), s, a, sh, 'unspoken', 'UN')


def cybershrine():
    # Inspired by a poster's layout the owner sent (our own drawing, no character): a great machine ring over the city
    # with cables hanging from it, a calm android face of light within it, eyes closed, towers with glyph signs below,
    # and a lone figure on a rooftop looking up at it.
    sc = Scene(); r = random.Random(64); hz = 880
    sc.sky(hz, low=(130, 22, 56), high=(4, 0, 4), power=2.4)
    cx, cy = W // 2, 525
    for k in range(12):                                # cables drooping from the ring's lower half down behind the city
        a0 = math.pi * (0.08 + 0.84 * k / 11); sx, sy = cx + 262 * math.cos(a0), cy + 262 * math.sin(a0)
        ex = cx + (sx - cx) * r.uniform(1.6, 2.4); ey = hz - r.randint(150, 230); sag = r.uniform(50, 120)
        pts = [(sx + (ex - sx) * t, sy + (ey - sy) * t + sag * math.sin(math.pi * t)) for t in [i / 30 for i in range(31)]]
        sc.d.line(pts, fill=(10, 1, 6), width=16); sc.tube(pts, dim(hue(k / 11), 0.28), 1, 4)
    ring = lambda rad: [(cx + rad * math.cos(i / 80 * 2 * math.pi), cy + rad * math.sin(i / 80 * 2 * math.pi)) for i in range(81)]
    for rad, col, w in ((262, ORANGE, 9), (238, RED, 8), (200, PINK, 7)):
        sc.tube(ring(rad), dim(col, 0.8), 2, w)
    for i in range(16):                                # the ring's machinery: segments and clamps between its bands
        a_ = i / 16 * 2 * math.pi
        p0 = (cx + 202 * math.cos(a_), cy + 202 * math.sin(a_)); p1 = (cx + 260 * math.cos(a_), cy + 260 * math.sin(a_))
        sc.tube([p0, p1], dim(RED, 0.6), 1, 5)
        if i % 4 == 1:
            m = (cx + 250 * math.cos(a_ + 0.1), cy + 250 * math.sin(a_ + 0.1))
            sc.g.rectangle([m[0] - 12, m[1] - 12, m[0] + 12, m[1] + 12], outline=ORANGE, width=3)
    sc.h.ellipse([cx - 200, cy - 200, cx + 200, cy + 200], fill=(70, 16, 40))      # light inside the ring
    # the face: a calm android face of light, eyes closed; its features in fine lines, panel seams, ports and traces
    face = [(cx + 112 * math.sin(t) * (1 - 0.42 * max(0, -math.cos(t)) ** 1.6), cy - 20 - 160 * math.cos(t)) for t in [i / 60 * 2 * math.pi for i in range(61)]]
    for side in (-1, 1):                               # the neck and its cables, behind the face
        sc.tube([(cx + side * 38, cy + 118), (cx + side * 44, cy + 200)], dim(PINK, 0.55), 1, 5)
        for j in range(3):
            sx0 = cx + side * (20 + j * 9)
            sc.tube([(sx0, cy + 130), (sx0 + side * (30 + 26 * j), cy + 200), (sx0 + side * (90 + 40 * j), cy + 222)], dim(hue(0.3 + side * 0.2 + j * 0.1), 0.4), 1, 4)
    sc.d.polygon(face, fill=(12, 2, 8)); sc.tube(face, mix(PINK, WHITE, 0.35), 2, 10, closed=True)
    L = lambda pts, col, w=1, gw=4: sc.tube(pts, col, w, gw)
    curve = lambda x0, y0, x1, y1, bend, n=12: [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - bend * math.sin(math.pi * t)) for t in [i / n for i in range(n + 1)]]
    soft, fine, warm = mix(PINK, WHITE, 0.45), dim(PINK, 0.7), dim(ORANGE, 0.65)
    # the crown: a band across the brow, segmented, a jewel of light at its centre
    L(curve(cx - 100, cy - 118, cx + 100, cy - 118, 26, 20), warm, 1, 5)
    L(curve(cx - 104, cy - 102, cx + 104, cy - 102, 28, 20), dim(RED, 0.55), 1, 4)
    for i in range(1, 10):
        t = i / 10; x = cx - 100 + 200 * t
        L([(x, cy - 118 - 26 * math.sin(math.pi * t)), (x, cy - 102 - 28 * math.sin(math.pi * t))], dim(ORANGE, 0.45), 1, 3)
    sc.tube([(cx, cy - 158), (cx + 9, cy - 146), (cx, cy - 134), (cx - 9, cy - 146)], ORANGE, 1, 6, closed=True)
    sc.g.ellipse([cx - 3, cy - 149, cx + 3, cy - 143], fill=WHITE)
    for side in (-1, 1):
        # traces up the forehead from the crown, ending in nodes
        for j, (dx, h) in enumerate(((22, 30), (48, 22), (72, 14))):
            x = cx + side * dx; y = cy - 150 + j * 8
            L([(x, y), (x, y - h), (x + side * 10, y - h - 10)], dim(ORANGE, 0.4), 1, 3)
            sc.g.ellipse([x + side * 10 - 3, y - h - 13, x + side * 10 + 3, y - h - 7], fill=dim(ORANGE, 0.8))
        ex_ = cx + side * 48
        # brow, arched
        L(curve(ex_ - side * 34, cy - 74, ex_ + side * 36, cy - 84, 12), fine, 1, 5)
        L(curve(ex_ - side * 30, cy - 70, ex_ + side * 32, cy - 79, 9), dim(PINK, 0.35), 1, 3)
        # the closed eye: a lid crease above, the lid's edge, lashes falling from it
        L(curve(ex_ - 30, cy - 50, ex_ + 30, cy - 50, 12), dim(PINK, 0.5), 1, 3)
        lid = [(ex_ - 32 + 64 * t, cy - 38 + 11 * math.sin(math.pi * t) - (2 * side * (t - 0.5))) for t in [i / 14 for i in range(15)]]
        L(lid, soft, 2, 6)
        sc.h.ellipse([ex_ - 46, cy - 52, ex_ + 46, cy - 18], fill=(150, 70, 80))            # the eyes glowing bright
        sc.g.ellipse([ex_ - 30, cy - 40, ex_ + 30, cy - 26], fill=(255, 120, 130))
        sc.tube(lid, (255, 235, 230), 3, 14)
        for k in range(5):
            t = 0.25 + k * 0.13; x, y = ex_ - 32 + 64 * t, cy - 38 + 11 * math.sin(math.pi * t)
            L([(x, y), (x + side * (3 + 3 * t), y + 9)], fine, 1, 3)
        # the cheekbone, a soft contour under the eye; a panel seam from the temple to the jaw
        L(curve(cx + side * 30, cy + 2, cx + side * 92, cy - 26, -8), dim(PINK, 0.4), 1, 3)
        L([(cx + side * 108, cy - 66), (cx + side * 86, cy + 12), (cx + side * 58, cy + 80), (cx + side * 26, cy + 112)], dim(RED, 0.5), 1, 4)
        for k in range(3):                             # rivets along the seam
            t = 0.25 + k * 0.25; x = cx + side * (108 - 70 * t); y = cy - 66 + 160 * t
            sc.g.ellipse([x - 2, y - 2, x + 2, y + 2], fill=dim(ORANGE, 0.8))
        # a port at the temple: rings and a lit core
        px = cx + side * 110; py = cy - 38
        for rr, col in ((18, dim(ORANGE, 0.8)), (11, dim(PINK, 0.7))):
            sc.tube([(px + rr * math.cos(i / 16 * 2 * math.pi), py + rr * math.sin(i / 16 * 2 * math.pi)) for i in range(17)], col, 1, 4)
        sc.g.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(255, 200, 160))
        # the nose's bridge and its wing
        L([(cx + side * 10, cy - 46), (cx + side * 12, cy + 10), (cx + side * 20, cy + 34)], dim(PINK, 0.5), 1, 3)
        L(curve(cx + side * 6, cy + 42, cx + side * 22, cy + 34, 5, 6), fine, 1, 3)
    L(curve(cx - 10, cy + 44, cx + 10, cy + 44, -6, 8), fine, 1, 4)                          # the nose's tip
    # the lips: the upper with its bow, the line between, the lower's fuller curve, a seam under the chin
    upper = [(cx - 30, cy + 76), (cx - 14, cy + 68), (cx - 5, cy + 70), (cx, cy + 67), (cx + 5, cy + 70), (cx + 14, cy + 68), (cx + 30, cy + 76)]
    L(upper, soft, 1, 5)
    L(curve(cx - 30, cy + 76, cx + 30, cy + 76, -3, 10), mix(PINK, WHITE, 0.3), 2, 6)
    L(curve(cx - 24, cy + 80, cx + 24, cy + 80, -12, 10), fine, 1, 4)
    L(curve(cx - 20, cy + 116, cx + 20, cy + 116, -5, 8), dim(RED, 0.5), 1, 3)
    for y in range(int(cy - 180), int(cy + 140), 8):  # scan lines over it
        sc.t.line([(cx - 115, y), (cx + 115, y)], fill=(34, 6, 18), width=1)
    # the city: two rows of towers with glyph signs, the nearer darker and taller
    for row, (base, hmin, hmax, shade) in enumerate(((hz, 90, 230, 0.7), (hz + 180, 130, 280, 1.0))):
        x = -20
        while x < W:
            w = r.randint(50, 110); h = r.randint(hmin, hmax)
            if row == 1 and abs(x + w / 2 - cx) < 90: h = 110             # the rooftop the figure stands on
            sc.d.rectangle([x, base - h, x + w, H], fill=(10 + 8 * (1 - row), 1, 7))
            sc.g.rectangle([x, base - h, x + w, H], fill=(0, 0, 0))     # hides the ring's light behind it
            sc.h.rectangle([x, base - h, x + w, H], fill=(0, 0, 0))
            sc.tube([(x, H), (x, base - h), (x + w, base - h), (x + w, H)], dim(hue(x / W), shade * 0.55), 1, 4)
            for wy in range(base - h + 16, min(H, base + 200), 26):
                for wx in range(x + 8, x + w - 8, 16):
                    if r.random() < 0.22: sc.d.rectangle([wx, wy, wx + 6, wy + 9], fill=dim(hue(wx / W), 0.5 * shade + 0.15))
            if r.random() < 0.35:
                col = hue(r.random()); sx = x + w - 22; sy = base - h + 30
                sc.g.rectangle([sx, sy, sx + 14, sy + 90], outline=col, width=3)
                for j in range(4):
                    yy = sy + 10 + j * 20; sc.d.line([(sx + 3, yy), (sx + 11, yy), (sx + 7, yy + 4), (sx + 7, yy + 10)], fill=mix(col, WHITE, 0.3), width=2)
            x += w + r.randint(0, 12)
    ry = hz + 180 - 110                                 # the lone figure on the rooftop, looking up, rim-lit
    fx = cx; k_ = 1.15
    P = lambda pts: [(fx + x * k_, ry + y * k_) for x, y in pts]
    sc.h.ellipse([fx - 90, ry - 30, fx + 90, ry + 20], fill=(90, 24, 40))
    sc.d.polygon(P([(-12, 0), (-16, -60), (-10, -92), (10, -92), (16, -60), (12, 0)]), fill=(0, 0, 0))
    sc.d.ellipse([fx - 10 * k_, ry - 114 * k_, fx + 10 * k_, ry - 92 * k_], fill=(0, 0, 0))
    sc.tube(P([(-12, 0), (-16, -60), (-10, -92)]), PINK, 1, 5)
    sc.tube(P([(12, 0), (16, -60), (10, -92)]), ORANGE, 1, 5)
    sc.tube([(fx + 10 * k_ * math.cos(t / 8), ry + (-103 + 11 * math.sin(t / 8)) * k_) for t in range(51)], PINK, 1, 5)
    rain(sc, 500, seed=12)
    s, a, sh = title('CYBERSHRINE', 'ZenDots-Regular.ttf', 104, 130, 'tube', spacing=4)
    compose(16, sc.render(), s, a, sh, 'cybershrine', 'CS')

def stowaway():
    # Inside a ship's dark corridor of ribs running away from us, steam, and a motion scanner's sweep with
    # something on it, getting closer.
    sc = Scene(); r = random.Random(55); vx, vy = W // 2, 600
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=(4, 0, 2))
    for k in range(14):                # the ribs, far to near
        t = (k / 13) ** 1.8; w = 60 + t * 620; h = 80 + t * 720
        rib = [(vx - w * 0.6, vy + h * 0.5), (vx - w * 0.5, vy - h * 0.35), (vx - w * 0.25, vy - h * 0.5), (vx + w * 0.25, vy - h * 0.5),
               (vx + w * 0.5, vy - h * 0.35), (vx + w * 0.6, vy + h * 0.5)]
        sc.tube(rib, dim(hue(0.1 + t * 0.6), 0.15 + 0.6 * t), max(1, int(3 * t)), int(4 + 8 * t))
    sc.h.ellipse([vx - 60, vy - 60, vx + 60, vy + 60], fill=(110, 30, 30))
    for _ in range(30):                # steam
        x, y = r.randint(0, W), r.randint(vy, H); sc.h.ellipse([x - 60, y - 20, x + 60, y + 20], fill=(30, 10, 12))
    cx, cy, R = W // 2, 1020, 150      # the scanner
    sc.d.pieslice([cx - R, cy - R, cx + R, cy + R], 180, 360, fill=(10, 1, 3))
    for rr in (50, 100, 150): sc.tube([(cx + rr * math.cos(a / 30 * math.pi), cy - rr * math.sin(a / 30 * math.pi)) for a in range(31)], dim(RED, 0.7), 1, 4)
    for k in range(30):
        a = math.pi * (0.62 - k * 0.012); sc.g.line([(cx, cy), (cx + R * math.cos(a), cy - R * math.sin(a))], fill=dim(PINK, 0.5 * (1 - k / 30)), width=3)
    sc.g.ellipse([cx + 30, cy - 100, cx + 46, cy - 84], fill=WHITE); sc.d.ellipse([cx + 33, cy - 97, cx + 43, cy - 87], fill=WHITE)
    s, a, sh = title('S T O W A W A Y', 'Michroma-Regular.ttf', 74, 150, 'clean', spacing=10)
    compose(17, sc.render(), s, a, sh, 'stowaway', 'SW')

def chromefury():
    # A war truck tearing across the desert under a lightning-lit sandstorm, flames from its stacks, dust behind.
    sc = Scene(); r = random.Random(56); hz = 720
    sc.sky(hz, low=(140, 50, 20), high=(30, 6, 4), power=1.2)
    for _ in range(6):                 # the storm's lightning
        x = r.randint(100, W - 100); y = 160; pts = [(x, y)]
        while y < hz - 60:
            y += r.randint(30, 70); x += r.randint(-50, 50); pts.append((x, y))
        sc.g.line(pts, fill=PINK, width=7); sc.d.line(pts, fill=(255, 190, 200), width=2)
    for y in range(hz, H): sc.d.line([(0, y), (W, y)], fill=mix((60, 18, 8), (12, 3, 2), (y - hz) / (H - hz)))
    for k in range(-18, 19): sc.d.line([(W // 2 + k * 6, hz), (W // 2 + k * 140, H)], fill=dim(ORANGE, 0.25), width=2)
    tx, ty = 560, 1000                 # the war rig, side-on, charging right: long-nosed cab, a tanker, big wheels
    def wheel(wx, R):
        sc.d.ellipse([wx - R, ty - R, wx + R, ty + R], fill=(6, 1, 1))
        sc.tube([(wx + R * math.cos(a / 10), ty + R * math.sin(a / 10)) for a in range(64)], RED, 2, 7)
        sc.tube([(wx + R * 0.45 * math.cos(a / 6), ty + R * 0.45 * math.sin(a / 6)) for a in range(39)], dim(ORANGE, 0.8), 2, 5)
        for k in range(6):
            a = k * math.pi / 3; sc.d.line([(wx, ty), (wx + R * 0.45 * math.cos(a), ty + R * 0.45 * math.sin(a))], fill=dim(ORANGE, 0.6), width=2)
    # the tanker: a long cylinder on a frame, end caps, a walkway and spikes on top
    sc.d.rounded_rectangle([tx - 520, ty - 210, tx - 10, ty - 70], 70, fill=(14, 2, 2))
    sc.g.rounded_rectangle([tx - 520, ty - 210, tx - 10, ty - 70], 70, outline=RED, width=8)
    sc.d.rounded_rectangle([tx - 520, ty - 210, tx - 10, ty - 70], 70, outline=(255, 120, 80), width=3)
    for k in range(5): sc.d.line([(tx - 430 + k * 95, ty - 208), (tx - 430 + k * 95, ty - 72)], fill=dim(RED, 0.5), width=2)   # bands
    sc.tube([(tx - 500, ty - 240), (tx - 30, ty - 240)], dim(ORANGE, 0.7), 2, 5)
    for k in range(10):
        x = tx - 480 + k * 48; sc.tube([(x, ty - 240), (x + 4, ty - 270)], dim(RED, 0.9), 2, 5)
    sc.tube([(tx - 540, ty - 50), (tx + 60, ty - 50)], dim(ORANGE, 0.7), 3, 7)                                                  # the frame
    # the cab: sleeper, windscreen, a long bonnet, a grille, a ram with spikes on the front
    cab = [(tx + 20, ty - 40), (tx + 20, ty - 250), (tx + 150, ty - 250), (tx + 185, ty - 165), (tx + 330, ty - 150),
           (tx + 345, ty - 120), (tx + 345, ty - 40)]
    sc.d.polygon(cab, fill=(12, 2, 2)); sc.tube(cab, ORANGE, 3, 10, closed=True)
    sc.tube([(tx + 105, ty - 240), (tx + 145, ty - 240), (tx + 172, ty - 172), (tx + 105, ty - 172)], dim(PINK, 0.9), 2, 6, closed=True)   # window
    for k in range(5): sc.d.line([(tx + 330 + k * 3, ty - 140), (tx + 330 + k * 3, ty - 50)], fill=dim(ORANGE, 0.7), width=1)       # grille
    ram = [(tx + 345, ty - 110), (tx + 400, ty - 100), (tx + 400, ty - 30), (tx + 345, ty - 30)]
    sc.d.polygon(ram, fill=(10, 1, 1)); sc.tube(ram, RED, 2, 7, closed=True)
    for k in range(4):
        y = ty - 96 + k * 20; sc.tube([(tx + 400, y), (tx + 440, y + 6), (tx + 400, y + 12)], dim(RED, 0.9), 2, 5)
    sc.g.ellipse([tx + 318, ty - 132, tx + 338, ty - 112], fill=(255, 200, 150))                                             # a headlamp
    for sx in (tx + 30, tx + 52):      # twin stacks behind the cab, throwing fire
        sc.tube([(sx, ty - 250), (sx, ty - 330)], ORANGE, 3, 8)
        for _ in range(110):
            a = -math.pi / 2 - 0.65 + r.uniform(-0.35, 0.3); L = r.uniform(40, 260)
            sc.g.line([(sx, ty - 332), (sx + math.cos(a) * L, ty - 332 + math.sin(a) * L)], fill=mix(RED, ORANGE, r.random()), width=5)
        sc.g.ellipse([sx - 14, ty - 346, sx + 14, ty - 318], fill=(255, 170, 110))
    for wx in (tx - 440, tx - 340, tx - 120, tx + 90, tx + 270): wheel(wx, 52 if wx > tx else 48)
    for _ in range(40):                # dust thrown up behind
        x, y = r.randint(int(tx - 900), int(tx - 300)), r.randint(ty - 160, ty + 40)
        sc.h.ellipse([x - 70, y - 30, x + 70, y + 30], fill=(70, 26, 12))
    for _ in range(600):               # dust and sand
        x, y = r.randint(0, W), r.randint(300, H); L = r.randint(8, 40)
        sc.t.line([(x, y), (x - L, y + L * 0.1)], fill=dim(ORANGE, r.uniform(0.1, 0.4)))
    s, a, sh = title('CHROMEFURY', 'RubikDirt-Regular.ttf', 140, 120, 'metal')
    compose(18, sc.render(), s, a, sh, 'chromefury', 'CF')


def ascension():
    # Ancient alien spires on a cliff, a beam of light rising from the tallest into the sky, rays fanning like a
    # cathedral's windows, a lone figure looking up.
    sc = Scene(); r = random.Random(57); hz = 860
    sc.sky(hz, low=(80, 16, 30), high=(6, 0, 6), power=1.8)
    sc.stars(300, 600, seed=21)
    cx = W // 2
    # a vast ring arching up out of the horizon and over: its band seen edge-on in perspective, the inner face lit
    rx, ry, rcy = 900, 760, hz + 420
    for k in range(22):
        t = k / 21
        sc.d.arc([cx - rx - k * 2 - 160, rcy - ry - k * 3, cx + rx + k * 2 - 160, rcy + ry + k * 3], 196, 312, fill=mix((40, 10, 20), dim(hue(0.2 + 0.6 * t), 0.55), 1 - abs(t - 0.5) * 2), width=3)
    sc.g.arc([cx - rx - 160, rcy - ry, cx + rx - 160, rcy + ry], 196, 312, fill=dim(PINK, 0.8), width=6)
    sc.g.arc([cx - rx - 42 - 160, rcy - ry - 63, cx + rx + 42 - 160, rcy + ry + 63], 196, 312, fill=dim(ORANGE, 0.7), width=6)
    for k in range(13):                # the rays
        a = -math.pi / 2 + (k - 6) * 0.13
        sc.h.polygon([(cx, 520), (cx + math.cos(a - 0.03) * 1200, 520 + math.sin(a - 0.03) * 1200), (cx + math.cos(a + 0.03) * 1200, 520 + math.sin(a + 0.03) * 1200)], fill=dim(hue(k / 12), 0.35))
    sc.g.rectangle([cx - 14, 0, cx + 14, 560], fill=(255, 150, 140)); sc.d.rectangle([cx - 4, 0, cx + 4, 560], fill=WHITE)
    for sx, sh_, w in ((cx, 400, 70), (cx - 220, 250, 50), (cx + 230, 280, 54), (cx - 380, 160, 40), (cx + 390, 180, 40)):
        spire = [(sx - w, hz), (sx - w * 0.6, hz - sh_ * 0.6), (sx, hz - sh_ - 40), (sx + w * 0.6, hz - sh_ * 0.6), (sx + w, hz)]
        sc.d.polygon(spire, fill=(10, 1, 4)); sc.tube(spire, dim(hue(sx / W), 0.8), 2, 7, closed=True)
        sc.tube([(sx, hz - sh_ * 0.2), (sx, hz - sh_ * 0.9)], dim(PINK, 0.6), 1, 4)
    cliff = [(0, hz), (W, hz), (W, H), (0, H)]; sc.d.polygon(cliff, fill=(8, 1, 3))
    sc.tube([(x, hz + 6 * math.sin(x / 40)) for x in range(0, W, 10)], dim(RED, 0.8), 2, 6)
    fx, fy = cx + 120, hz + 70          # the lone figure
    sc.d.line([(fx, fy), (fx, fy - 40)], fill=WHITE, width=4); sc.d.ellipse([fx - 6, fy - 54, fx + 6, fy - 42], fill=WHITE)
    s, a, sh = title('ASCENSION', 'MarcellusSC-Regular.ttf', 136, 130, 'carved', spacing=14)
    compose(19, sc.render(), s, a, sh, 'ascension', 'AS')

def refraction():
    # A shimmering dome over a forest of crystal trees, light split into bands where it passes through, petals of
    # strange flowers; the title split into three offset colours, as light through a prism.
    sc = Scene(); r = random.Random(58); hz = 840
    sc.sky(hz, low=(60, 12, 30), high=(6, 0, 6), power=1.6)
    cx, cy, R = W // 2, hz + 60, 520    # the dome's oily shimmer: bands of the family's colours
    for k in range(18):
        sc.h.arc([cx - R - k * 6, cy - R - k * 6, cx + R + k * 6, cy + R + k * 6], 180, 360, fill=dim(hue((k % 6) / 5), 0.5), width=6)
    sc.d.arc([cx - R, cy - R, cx + R, cy + R], 180, 360, fill=mix(PINK, WHITE, 0.4), width=2)
    for k in range(9):                 # crystal trees: faceted trunks branching into shards
        x = 140 + k * 105 + r.randint(-20, 20); y = hz + 10; h = r.randint(160, 340)
        sc.tube([(x, y), (x, y - h)], dim(hue(k / 8), 0.9), 2, 6)
        for j in range(5):
            by = y - h * (0.4 + j * 0.13); L = r.randint(30, 90); side = 1 if j % 2 else -1
            sc.tube([(x, by), (x + side * L, by - L * 0.7)], dim(hue(k / 8 + 0.1), 0.8), 1, 5)
            sc.g.polygon([(x + side * L, by - L * 0.7 - 10), (x + side * L + 7, by - L * 0.7), (x + side * L, by - L * 0.7 + 10), (x + side * L - 7, by - L * 0.7)], fill=mix(WHITE, hue(k / 8), 0.4))
    for k in range(3):                 # a beam split three ways
        sc.g.line([(0, 300), (cx, 520)], fill=dim(WHITE, 0.6), width=4)
        sc.g.line([(cx, 520), (W, 640 + k * 50)], fill=[PINK, RED, ORANGE][k], width=5)
    for y in range(hz, H): sc.d.line([(0, y), (W, y)], fill=mix((18, 2, 8), (4, 0, 2), (y - hz) / (H - hz)))
    for _ in range(80):
        x, y = r.randint(0, W), r.randint(hz, H); c = hue(r.random())
        sc.t.ellipse([x - 3, y - 2, x + 3, y + 2], fill=c)
    # the title three times, offset, each its own colour, added: white where they overlap
    font = ImageFont.truetype(FONTS + '/Syncopate-Bold.ttf', 104)
    sign = np.zeros((H, W, 3), np.float32); alpha = np.zeros((H, W), np.float32)
    tw = font.getlength('REFRACTION'); x0 = (W - tw) / 2
    for dx, col in ((-8, PINK), (0, RED), (8, ORANGE)):
        m = Image.new('L', (W, H)); ImageDraw.Draw(m).text((x0 + dx, 140), 'REFRACTION', font=font, fill=255)
        M = np.asarray(m, np.float32) / 255; g = np.asarray(m.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
        sign += (M[..., None] + g[..., None] * 0.6) * np.array(col, np.float32); alpha = np.maximum(alpha, np.maximum(M, g * 1.5))
    sign = np.clip(sign, 0, 255); alpha = np.clip(alpha, 0, 1)
    shade = np.zeros((H, W), np.float32); shade[90:330, :] = 0.6
    shade = np.asarray(Image.fromarray((shade * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(40)), np.float32) / 255
    compose(20, sc.render(), sign, alpha, shade, 'refraction', 'RF')


# --------------------------------------------------------------------------------------------------------------- batch 3
def circle(cx, cy, rad, n=64, sy=1.0): return [(cx + rad * math.cos(i / n * 2 * math.pi), cy + sy * rad * math.sin(i / n * 2 * math.pi)) for i in range(n + 1)]

def bolt(r, x0, y0, x1, y1, steps=9, jag=40):
    pts = [(x0, y0)]
    for i in range(1, steps):
        t = i / steps; pts.append((x0 + (x1 - x0) * t + r.uniform(-jag, jag), y0 + (y1 - y0) * t + r.uniform(-jag * 0.5, jag * 0.5)))
    return pts + [(x1, y1)]

def psistorm():
    # A city at night from the end of a highway, a psychic storm over it: a great orb of power, rings rippling from
    # it, lightning forking down to the towers, a lone figure on the road with a hand raised to it.
    sc = Scene(); r = random.Random(71); hz = 780
    sc.sky(hz, low=(80, 8, 36), high=(4, 0, 4), power=2.0)
    cx, cy = W // 2, 470
    for k in range(9):                                 # storm clouds as long arcs swirling round the orb
        rad = 260 + k * 46
        sc.tube(circle(cx, cy, rad, 90, 0.36)[5 + k * 3: 40 + k * 2], dim(hue(k / 8), 0.22 + 0.03 * k), 1, 5)
        sc.tube(circle(cx, cy, rad, 90, 0.36)[50 + k: 82 - k], dim(hue(1 - k / 8), 0.22 + 0.03 * k), 1, 5)
    sc.h.ellipse([cx - 220, cy - 220, cx + 220, cy + 220], fill=(120, 30, 50))
    for rad, col in ((160, ORANGE), (125, RED), (95, PINK)):
        sc.tube(circle(cx, cy, rad), dim(col, 0.85), 2, 10)
    sc.g.ellipse([cx - 62, cy - 62, cx + 62, cy + 62], fill=(255, 150, 140)); sc.d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], fill=(255, 235, 225))
    for k in range(7):                                 # lightning down to the towers
        a = math.pi * (0.15 + 0.7 * k / 6); x0, y0 = cx + 160 * math.cos(a), cy + 160 * math.sin(a)
        x1 = cx + (k - 3) * 150 + r.randint(-30, 30); y1 = hz - r.randint(120, 300)
        pts = bolt(r, x0, y0, x1, y1, 8, 34)
        sc.g.line(pts, fill=PINK, width=7); sc.d.line(pts, fill=(255, 210, 220), width=2)
    x = -10                                            # the skyline
    while x < W:
        w = r.randint(40, 90); h = r.randint(90, 330)
        sc.d.rectangle([x, hz - h, x + w, hz], fill=(8, 0, 6)); sc.tube([(x, hz), (x, hz - h), (x + w, hz - h), (x + w, hz)], dim(hue(x / W), 0.55), 1, 4)
        for wy in range(hz - h + 12, hz - 6, 22):
            for wx in range(x + 7, x + w - 7, 14):
                if r.random() < 0.2: sc.d.rectangle([wx, wy, wx + 5, wy + 8], fill=dim(hue(wx / W), 0.5))
        x += w + r.randint(2, 14)
    sc.floor(hz, rows=20, spread=150)
    for side in (-1, 1): sc.tube([(cx + side * 30, hz), (cx + side * 560, H)], ORANGE, 2, 8)     # the road
    for k in range(9):
        t = (k / 8) ** 2; y = hz + 20 + t * (H - hz - 40); hw = 3 + 14 * t
        sc.d.rectangle([cx - hw / 3, y, cx + hw / 3, y + 6 + 30 * t], fill=dim(ORANGE, 0.8))
    fx, fy = cx + 70, 1120                             # the figure, a hand raised to the storm
    sc.d.polygon([(fx - 18, fy), (fx - 22, fy - 90), (fx - 14, fy - 130), (fx + 14, fy - 130), (fx + 22, fy - 90), (fx + 18, fy)], fill=(0, 0, 0))
    sc.d.ellipse([fx - 14, fy - 160, fx + 14, fy - 130], fill=(0, 0, 0))
    sc.d.line([(fx + 14, fy - 124), (fx + 46, fy - 170), (fx + 56, fy - 210)], fill=(0, 0, 0), width=11)
    sc.tube([(fx - 18, fy), (fx - 22, fy - 90), (fx - 14, fy - 130)], PINK, 1, 5)
    sc.tube([(fx + 18, fy), (fx + 22, fy - 90), (fx + 14, fy - 124), (fx + 46, fy - 170), (fx + 56, fy - 210)], ORANGE, 1, 5)
    sc.g.ellipse([fx + 46, fy - 226, fx + 68, fy - 204], fill=(255, 200, 190))
    s, a, sh = title('PSI STORM', 'Audiowide-Regular.ttf', 132, 110, 'tube', spacing=10)
    compose(21, sc.render(), s, a, sh, 'psistorm', 'PS')

def bloodwave():
    # Florida, 1989, after midnight: a two-storey motel under a neon sign, palms, a long car parked out front,
    # the moon low; VHS tracking lines rolling through it. The title a hot brush script.
    sc = Scene(); r = random.Random(72); hz = 900
    sc.sky(hz, low=(110, 14, 50), high=(6, 0, 6), power=1.7)
    sc.g.ellipse([250, 330, 350, 430], fill=(255, 150, 150)); sc.d.ellipse([260, 340, 340, 420], fill=(255, 220, 215))
    mx0, mx1, my0 = 150, 950, 560                      # the motel: two floors of doors, a walkway, stairs
    sc.d.rectangle([mx0, my0, mx1, hz], fill=(12, 1, 8))
    sc.tube([(mx0, hz), (mx0, my0), (mx1, my0), (mx1, hz)], PINK, 2, 8)
    sc.tube([(mx0, my0 + 170), (mx1, my0 + 170)], dim(ORANGE, 0.8), 2, 7)
    for k in range(18): sc.tube([(mx0 + 20 + k * 44, my0 + 140), (mx0 + 20 + k * 44, my0 + 170)], dim(ORANGE, 0.5), 1, 3)   # railing
    sc.tube([(mx0 + 10, my0 + 140), (mx1 - 10, my0 + 140)], dim(ORANGE, 0.6), 1, 4)
    for row, y0 in enumerate((my0 + 50, my0 + 220)):
        for k in range(7):
            x = mx0 + 60 + k * 112
            sc.tube([(x, y0 + 110), (x, y0), (x + 44, y0), (x + 44, y0 + 110)], dim(hue(k / 6), 0.7), 1, 5)
            if r.random() < 0.45: sc.d.rectangle([x + 54, y0 + 20, x + 92, y0 + 52], fill=dim(ORANGE, 0.4 + 0.3 * r.random()))
            sc.d.text((x + 15, y0 + 10), str(row + 1) + str(k + 1), fill=dim(WHITE, 0.6))
    sx, sy = 700, 300                                  # the sign on its pole, an arrow pointing down
    sc.tube([(sx, my0), (sx, sy + 150)], dim(RED, 0.8), 3, 8)
    sc.tube([(sx - 150, sy), (sx + 150, sy), (sx + 150, sy + 150), (sx - 150, sy + 150)], ORANGE, 2, 9, closed=True)
    sc.tube([(sx - 120, sy + 190), (sx + 60, sy + 190), (sx + 60, sy + 170), (sx + 110, sy + 210), (sx + 60, sy + 250), (sx + 60, sy + 230), (sx - 120, sy + 230)], PINK, 2, 8, closed=True)
    sc.d.text((sx - 120, sy + 30), 'MOTEL', fill=WHITE, font=ImageFont.truetype(FONTS + '/Monoton-Regular.ttf', 64))
    sc.g.text((sx - 120, sy + 30), 'MOTEL', fill=PINK, font=ImageFont.truetype(FONTS + '/Monoton-Regular.ttf', 64))
    sc.d.text((sx - 110, sy + 110), 'VACANCY', fill=dim(ORANGE, 0.9), font=ImageFont.truetype(FONTS + '/Michroma-Regular.ttf', 26))
    def palm(px, base, h, lean):
        trunk = [(px + lean * (t ** 1.6), base - h * t) for t in [i / 16 for i in range(17)]]
        sc.d.line(trunk, fill=(0, 0, 0), width=14); sc.tube(trunk, dim(RED, 0.6), 1, 5)
        tx, ty = trunk[-1]
        for k in range(8):
            a = math.pi * (1.05 + k / 7 * 0.9) + r.uniform(-0.1, 0.1); L = r.randint(110, 170)
            frond = [(tx + L * t * math.cos(a), ty + L * t * math.sin(a) + 70 * t * t) for t in [i / 10 for i in range(11)]]
            sc.tube(frond, dim(hue(k / 7), 0.8), 2, 6)
    palm(90, hz, 640, 60); palm(1010, hz, 560, -50); palm(1060, hz, 420, -20)
    for y in range(hz, H): sc.d.line([(0, y), (W, y)], fill=mix((40, 4, 20), (4, 0, 2), (y - hz) / (H - hz)))   # the lot
    for k in range(6): sc.tube([(150 + k * 160, hz + 30), (110 + k * 175, H)], dim(ORANGE, 0.35), 1, 4)
    car = [(260, 1080), (270, 1020), (380, 1000), (450, 960), (640, 960), (720, 1000), (860, 1010), (870, 1080)]   # the car
    sc.d.polygon(car, fill=(10, 1, 6)); sc.tube(car + [car[0]], mix(PINK, WHITE, 0.3), 2, 9)
    sc.tube([(460, 970), (630, 970), (690, 1002), (420, 1002)], dim(PINK, 0.7), 1, 5, closed=True)
    for wx in (360, 760):
        sc.d.ellipse([wx - 44, 1036, wx + 44, 1124], fill=(4, 0, 2)); sc.tube(circle(wx, 1080, 40), RED, 2, 7)
    sc.g.rectangle([848, 1024, 870, 1040], fill=(255, 60, 60))
    for k in range(5):                                 # VHS tracking: thin bands where the picture slips
        y = r.randint(200, H - 80); h = r.randint(3, 10)
        band = sc.art.crop((0, y, W, y + h)); sc.art.paste(band, (r.randint(8, 30), y))
        sc.t.line([(0, y), (W, y)], fill=(70, 30, 50), width=1)
    s, a, sh = title('Bloodwave', 'KaushanScript-Regular.ttf', 170, 90, 'tube')
    s = np.maximum(s, np.roll(s, 9, axis=1) * np.array([0.9, 0.2, 0.4]))     # a red ghost to the right, as an old tape's
    compose(22, sc.render(), s, a, sh, 'bloodwave', 'BW')

def dustfall():
    # Inspired by a picture the owner sent (our own woman, not the film's character): a giant hologram of a woman
    # leaning over the city in the haze, her hand reaching down towards a lone figure in a long coat on a walkway,
    # her light flickering in bands.
    sc = Scene(); r = random.Random(73); hz = 980
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=mix((10, 2, 6), (90, 26, 34), (y / H) ** 1.6))
    for k in range(9):                                 # towers faint in the haze
        x = 20 + k * 125 + r.randint(-20, 20); w = r.randint(60, 110); h = r.randint(300, 640)
        sc.tube([(x, hz), (x, hz - h), (x + w, hz - h), (x + w, hz)], dim(ORANGE, 0.12), 1, 3)
    cx, cy, sc_, rot = 380, 590, 1.25, -0.22           # the face: local coordinates turned and scaled into the scene
    def T(p):
        x, y = p; x *= sc_ * 0.9; y *= sc_
        return (cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot))
    def L(pts, col, w=1, gw=4): sc.tube([T(q) for q in pts], col, w, gw)
    curve = lambda x0, y0, x1, y1, bend, n=12: [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - bend * math.sin(math.pi * t)) for t in [i / n for i in range(n + 1)]]
    soft, fine = mix(PINK, WHITE, 0.45), dim(PINK, 0.7)
    sc.h.ellipse([cx - 330, cy - 330, cx + 330, cy + 380], fill=(70, 18, 34))     # her light in the haze
    # the hair behind: long strands falling from the crown past the shoulders
    for k in range(46):
        t = k / 45; side = -1 if t < 0.5 else 1; u = abs(t - 0.5) * 2
        x0 = side * 20 * u; y0 = -185 + 10 * u
        x1 = side * (120 + 40 * u + r.uniform(-8, 8)); y1 = -40 + 60 * u
        x2 = side * (130 + 60 * u + r.uniform(-14, 14)); y2 = 330 + r.uniform(-40, 60)
        pts = [((1 - q) ** 2 * x0 + 2 * (1 - q) * q * x1 * 1.15 + q * q * x2, (1 - q) ** 2 * y0 + 2 * (1 - q) * q * y1 + q * q * y2) for q in [i / 18 for i in range(19)]]
        L(pts, dim(hue(0.15 + 0.6 * u), 0.35 + 0.25 * r.random()), 1, 4)
    # the neck and shoulders, the line of the collarbone, her arm reaching down and out to the right
    L([(-40, 128), (-46, 210), (-150, 250), (-260, 300)], dim(PINK, 0.7), 1, 6)
    L([(40, 128), (50, 205), (170, 240)], dim(PINK, 0.7), 1, 6)
    L(curve(-120, 262, 10, 262, 10), dim(ORANGE, 0.5), 1, 4)
    # her arm: from the shoulder down to the forearm and an open hand reaching towards the figure
    sh = T((175, 240)); el = (sh[0] + 120, sh[1] + 30); wr = (el[0] + 125, el[1] - 15)
    def side(p0, p1, w0, w1, n=10):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]; d = math.hypot(dx, dy); nx, ny = -dy / d, dx / d
        return ([(p0[0] + dx * t + nx * (w0 + (w1 - w0) * t), p0[1] + dy * t + ny * (w0 + (w1 - w0) * t)) for t in [i / n for i in range(n + 1)]],
                [(p0[0] + dx * t - nx * (w0 + (w1 - w0) * t), p0[1] + dy * t - ny * (w0 + (w1 - w0) * t)) for t in [i / n for i in range(n + 1)]])
    a1, b1 = side(sh, el, 40, 28); a2, b2 = side(el, wr, 28, 18)
    top, low = a1 + a2[1:], b1 + b2[1:]
    sc.d.polygon(top + list(reversed(low)), fill=(32, 7, 18))
    sc.tube(low, soft, 1, 7); sc.tube(top, dim(PINK, 0.75), 1, 6)
    sc.tube([(el[0] - 10, el[1] - 20), (el[0] + 8, el[1] + 6)], dim(PINK, 0.4), 1, 3)          # the elbow's crease
    hx, hy = wr
    palm = [(hx, hy - 20), (hx + 50, hy - 22), (hx + 70, hy - 4), (hx + 62, hy + 24), (hx + 10, hy + 22)]
    sc.d.polygon(palm, fill=(32, 7, 18)); sc.tube(palm, soft, 1, 6, closed=True)
    for k, (dx, dy, L_) in enumerate(((66, -16, 62), (70, -2, 70), (68, 12, 64), (60, 22, 48))):
        a_ = 0.28 + k * 0.12
        sc.tube([(hx + dx, hy + dy), (hx + dx + L_ * 0.55 * math.cos(a_), hy + dy + L_ * 0.55 * math.sin(a_)),
                 (hx + dx + L_ * math.cos(a_ + 0.12), hy + dy + L_ * math.sin(a_ + 0.12))], soft, 1, 6)
    sc.tube([(hx + 12, hy + 20), (hx + 32, hy + 52), (hx + 56, hy + 64)], dim(PINK, 0.8), 1, 5)           # thumb
    tip = (hx + 70 + 70 * math.cos(0.52), hy - 2 + 70 * math.sin(0.52))
    sc.g.ellipse([tip[0] - 9, tip[1] - 9, tip[0] + 9, tip[1] + 9], fill=(255, 210, 200))
    # the face itself: outline, brows, downcast eyes, the nose, lips, the jaw and the hair's edge across the brow
    face = [(112 * math.sin(t) * (1 - 0.42 * max(0, -math.cos(t)) ** 1.6), -20 - 160 * math.cos(t)) for t in [i / 60 * 2 * math.pi for i in range(61)]]
    sc.d.polygon([T(q) for q in face], fill=(26, 6, 16)); L(face, mix(PINK, WHITE, 0.3), 2, 9)
    for side in (-1, 1):
        ex = side * 46
        L(curve(ex - side * 34, -76, ex + side * 34, -84, 12), fine, 1, 5)                       # brow
        L(curve(ex - 30, -52, ex + 30, -52, 11), dim(PINK, 0.45), 1, 3)                          # crease
        lid = [(ex - 30 + 60 * t, -40 + 10 * math.sin(math.pi * t)) for t in [i / 14 for i in range(15)]]
        L(lid, soft, 2, 6)
        L(curve(ex - 24, -33, ex + 24, -33, -6), dim(PINK, 0.5), 1, 3)                           # the eye looking down
        sc.g.ellipse([T((ex, -32))[0] - 5, T((ex, -32))[1] - 4, T((ex, -32))[0] + 5, T((ex, -32))[1] + 4], fill=(255, 220, 210))
        for k in range(6):
            t = 0.2 + k * 0.12; x, y = ex - 30 + 60 * t, -40 + 10 * math.sin(math.pi * t)
            L([(x, y), (x + side * (2 + 3 * t), y + 9)], fine, 1, 3)
        L(curve(side * 28, 4, side * 92, -24, -8), dim(PINK, 0.4), 1, 3)                         # cheekbone
        L([(side * 10, -44), (side * 12, 10), (side * 20, 34)], dim(PINK, 0.45), 1, 3)
        L(curve(side * 6, 42, side * 22, 34, 5, 6), fine, 1, 3)
        L([(side * 104, -60), (side * 84, 40), (side * 50, 100), (side * 18, 124)], dim(RED, 0.45), 1, 4)   # jaw
    L(curve(-10, 44, 10, 44, -6, 8), fine, 1, 4)
    L([(-30, 76), (-14, 68), (-5, 70), (0, 67), (5, 70), (14, 68), (30, 76)], soft, 1, 5)
    L(curve(-30, 76, 30, 76, -3, 10), mix(PINK, WHITE, 0.3), 2, 6)
    L(curve(-24, 80, 24, 80, -12, 10), fine, 1, 4)
    L([(-110, -60), (-90, -150), (-30, -182), (40, -176), (100, -130), (112, -70)], dim(PINK, 0.6), 1, 5)   # the hairline
    for k in range(9):                                 # hair swept across from a side parting, over her temple
        t = k / 8
        L([(-40 + 10 * t, -184), (30 + 40 * t, -168 + 20 * t), (90 + 20 * t, -120 + 40 * t), (118 + 14 * t, -40 + 70 * t)], dim(hue(0.2 + 0.5 * t), 0.55), 1, 4)
    for y in range(int(cy - 300), int(cy + 420), 7):   # scan lines over the hologram
        sc.t.line([(cx - 330, y), (cx + 520, y)], fill=(30, 6, 18), width=1)
    for _ in range(5):                                 # flickering bands where the image slips
        y = r.randint(cy - 240, cy + 380); h = r.randint(4, 12); dx = r.randint(10, 30)
        for layer in (sc.art, sc.glow):
            band = layer.crop((0, y, W, y + h)); layer.paste(band, (dx, y))
        sc.t.line([(cx - 330, y), (cx + 400, y)], fill=(90, 30, 50), width=2)
    # the walkway: a railing in perspective, the lone figure on it looking up at her
    wy = 1110
    sc.d.polygon([(520, wy + 30), (W, wy - 30), (W, H), (480, H)], fill=(8, 2, 4))
    sc.tube([(520, wy - 50), (W, wy - 140)], dim(ORANGE, 0.6), 1, 5)
    sc.tube([(520, wy + 30), (W, wy - 30)], dim(ORANGE, 0.5), 1, 5)
    for k in range(12):
        x = 530 + k * 48; t = (x - 520) / (W - 520)
        if abs(x - 880) < 30: continue
        sc.tube([(x, wy + 30 - 60 * t), (x, wy - 50 - 90 * t)], dim(RED, 0.55), 1, 3)
    fx, fy = 880, 1075
    coat = [(fx - 9, fy - 120), (fx + 11, fy - 120), (fx + 24, fy - 24), (fx + 28, fy), (fx + 8, fy - 5), (fx + 2, fy - 32), (fx - 4, fy - 5), (fx - 24, fy), (fx - 20, fy - 24)]
    sc.h.ellipse([fx - 80, fy - 160, fx + 80, fy + 20], fill=(80, 24, 30))
    sc.d.polygon(coat, fill=(0, 0, 0)); sc.d.ellipse([fx - 10, fy - 142, fx + 10, fy - 120], fill=(0, 0, 0))
    sc.tube(coat[:4], (255, 190, 120), 1, 5); sc.tube(circle(fx, fy - 131, 10, 30)[12:28], (255, 190, 120), 1, 4)
    for _ in range(500):                               # dust in the air
        x, y = r.randint(0, W), r.randint(0, H); sc.t.point((x, y), fill=dim(mix(ORANGE, PINK, r.random()), r.uniform(0.15, 0.5)))
    s, a, sh_ = title('DUSTFALL', 'Jura%5Bwght%5D.ttf', 120, 110, 'clean', spacing=34, variation=[300])
    compose(23, sc.render(), s, a, sh_, 'dustfall', 'DF')

def superposition():
    # A corridor of doors running away to a point of light, one door ajar; a figure stands in it three times over,
    # each copy a little apart, as the same man in other versions of his life. The title doubled.
    sc = Scene(); r = random.Random(74)
    vx, vy = W // 2, 640
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=(6, 1, 4))
    near = (90, 260, W - 90, H - 60)                   # the corridor's mouth
    for k in range(14):                                # frames receding: the corridor's ribs
        t = 0.88 ** k; x0 = vx + (near[0] - vx) * t; x1 = vx + (near[2] - vx) * t; y0 = vy + (near[1] - vy) * t; y1 = vy + (near[3] - vy) * t
        sc.tube([(x0, y1), (x0, y0), (x1, y0), (x1, y1)], dim(hue(k / 13), 0.25 + 0.5 * t), 1, 5)
        if k < 12:
            for side, xx in ((-1, x0), (1, x1)):          # a door in each wall between ribs
                t2 = 0.88 ** (k + 0.5); xx2 = vx + ((near[0] if side < 0 else near[2]) - vx) * t2
                dy0 = vy + (near[1] - vy) * t * 0.55 + (near[3] - vy) * 0 ; top = vy + (y0 - vy) * 0.45; bot = y1
                d0 = xx + (xx2 - xx) * 0.2; d1 = xx + (xx2 - xx) * 0.8
                tt0 = top; tt1 = vy + (top - vy) * (t2 / t)
                b1 = vy + (bot - vy) * (t2 / t)
                door = [(d0, bot - (bot - b1) * 0.2), (d0, tt0 - (tt0 - tt1) * 0.2), (d1, tt0 - (tt0 - tt1) * 0.8), (d1, bot - (bot - b1) * 0.8)]
                sc.tube(door, dim(hue(k / 13), 0.18 + 0.4 * t), 1, 4, closed=True)
                sc.g.ellipse([d1 - 6 * t - 3, (door[2][1] + door[3][1]) / 2 - 3, d1 - 6 * t + 3, (door[2][1] + door[3][1]) / 2 + 3], fill=dim(ORANGE, 0.6 * t + 0.2))
    for i in range(-10, 11):                           # the floor's lines to the point
        sc.d.line([(vx, vy), (vx + i * 70, H)], fill=dim(GRIDC, 0.35), width=1)
    sc.h.ellipse([vx - 60, vy - 80, vx + 60, vy + 80], fill=(255, 150, 120)); sc.g.rectangle([vx - 10, vy - 26, vx + 10, vy + 20], fill=(255, 225, 210))
    # one near door ajar on the right, light spilling across the floor
    dx0, dx1, dt, db = 870, 980, 470, 1110
    sc.h.polygon([(dx0, db), (dx0 - 340, H), (dx0 - 80, H)], fill=(110, 40, 30))
    sc.d.polygon([(dx0, dt), (dx1, dt - 40), (dx1, db + 40), (dx0, db)], fill=(80, 30, 26))
    sc.tube([(dx0, dt), (dx1, dt - 40), (dx1, db + 40), (dx0, db)], ORANGE, 2, 9, closed=True)
    for k, (off, col, lev) in enumerate(((-70, PINK, 0.45), (0, mix(PINK, WHITE, 0.4), 1.0), (70, ORANGE, 0.45))):   # the figure, three times
        fx, fy = 470 + off, 1100
        body = [(fx - 22, fy), (fx - 28, fy - 120), (fx - 18, fy - 170), (fx + 18, fy - 170), (fx + 28, fy - 120), (fx + 22, fy)]
        if k == 1: sc.d.polygon(body, fill=(0, 0, 0)); sc.d.ellipse([fx - 18, fy - 210, fx + 18, fy - 170], fill=(0, 0, 0))
        sc.tube(body, dim(col, lev), 1, 5); sc.tube(circle(fx, fy - 190, 19, 32), dim(col, lev), 1, 5)
    s, a, sh = title('SUPERPOSITION', 'Exo2%5Bwght%5D.ttf', 96, 120, 'clean', spacing=10, variation=[250])
    s = np.maximum(s, np.roll(np.roll(s, 14, axis=1), 10, axis=0) * 0.45)    # its other self, a little apart
    a = np.maximum(a, np.roll(np.roll(a, 14, axis=1), 10, axis=0) * 0.45)
    compose(24, sc.render(), s, a, sh, 'superposition', 'SP')

def severed():
    # A vast empty office floor: carpet tiles running away, fluorescent panels overhead, and in the middle of it all
    # one island of four desks, each with an old terminal glowing. The title in a terminal's type.
    sc = Scene(); r = random.Random(75); vx, vy = W // 2, 520
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=(8, 2, 5))
    for k in range(1, 16):                             # ceiling panels in rows
        t = (k / 15) ** 2.2; y = vy - 30 - t * 480
        for j in range(-4, 5):
            xc = vx + j * (60 + 260 * t); w = 30 + 110 * t; h = 3 + 22 * t
            sc.g.rectangle([xc - w / 2, y - h / 2, xc + w / 2, y + h / 2], fill=dim(mix(PINK, WHITE, 0.5), 0.25 + 0.5 * t))
    for k in range(1, 22):                             # carpet tiles: rows and columns to the far wall
        t = (k / 21) ** 2.1; y = vy + 10 + t * (H - vy)
        sc.d.line([(0, y), (W, y)], fill=dim(GRIDC, 0.2 + 0.4 * t), width=1)
    for i in range(-14, 15): sc.d.line([(vx + i * 4, vy + 10), (vx + i * 90, H)], fill=dim(GRIDC, 0.4), width=1)
    sc.tube([(0, vy + 10), (W, vy + 10)], dim(PINK, 0.4), 1, 5)
    cx, cy = vx, 900                                   # the desk island: a cross of partitions, four desks
    sc.h.ellipse([cx - 360, cy - 120, cx + 360, cy + 120], fill=(70, 22, 30))
    def desk(px, py, flip):
        top = [(px - 120, py), (px + 120, py), (px + 150, py + 60), (px - 150, py + 60)]
        sc.d.polygon(top, fill=(16, 3, 9)); sc.tube(top, dim(hue(0.3 + 0.4 * flip), 0.8), 1, 6, closed=True)
        for lx in (px - 140, px + 140): sc.tube([(lx, py + 60), (lx, py + 140)], dim(RED, 0.5), 1, 4)
        mx = px + (40 if flip else -40); my = py - 10    # a terminal: a box with a glowing screen
        sc.d.rectangle([mx - 44, my - 80, mx + 44, my], fill=(10, 2, 6)); sc.tube([(mx - 44, my), (mx - 44, my - 80), (mx + 44, my - 80), (mx + 44, my)], dim(ORANGE, 0.8), 1, 5)
        sc.g.rectangle([mx - 32, my - 70, mx + 32, my - 22], fill=(255, 140, 90))
        for j in range(4): sc.d.line([(mx - 26, my - 62 + j * 10), (mx - 26 + r.randint(16, 50), my - 62 + j * 10)], fill=(255, 230, 200), width=2)
    sc.tube([(cx - 260, cy - 40), (cx + 260, cy - 40)], dim(PINK, 0.6), 2, 7)          # partitions
    sc.tube([(cx, cy - 140), (cx, cy + 110)], dim(PINK, 0.6), 2, 7)
    for (px, py, fl) in ((cx - 140, cy - 110, 1), (cx + 140, cy - 110, 0), (cx - 160, cy + 10, 1), (cx + 160, cy + 10, 0)): desk(px, py, fl)
    s, a, sh = title('SEVERED', 'IBMPlexMono-Regular.ttf', 140, 130, 'terminal', spacing=16)
    compose(25, sc.render(), s, a, sh, 'severed', 'SV')

def slingblade():
    # Deep in a mine: a great curved blade standing in the forge's light, hammered steel glowing at its edge;
    # a headframe's wheel and pistons behind, sparks flying. The title in heavy industrial letters.
    sc = Scene(); r = random.Random(76); hz = 1000
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=mix((6, 1, 2), (60, 12, 6), (y / H) ** 2))
    wx, wy = W // 2, 520                               # the headframe's wheel, spoked, and its frame
    sc.tube(circle(wx, wy, 300, 90), dim(RED, 0.5), 2, 8); sc.tube(circle(wx, wy, 270, 90), dim(RED, 0.35), 1, 5)
    for k in range(12):
        a = k / 12 * 2 * math.pi; sc.tube([(wx + 40 * math.cos(a), wy + 40 * math.sin(a)), (wx + 270 * math.cos(a), wy + 270 * math.sin(a))], dim(RED, 0.35), 1, 4)
    for side in (-1, 1):
        sc.tube([(wx + side * 120, wy), (wx + side * 420, hz)], dim(ORANGE, 0.45), 2, 7)
        sc.tube([(wx + side * 200, wy + 300), (wx + side * 300, wy + 300)], dim(ORANGE, 0.35), 1, 5)
        px = wx + side * 420                           # pistons either side
        sc.d.rectangle([px - 40, 560, px + 40, 900], fill=(10, 2, 2)); sc.tube([(px - 40, 900), (px - 40, 560), (px + 40, 560), (px + 40, 900)], dim(ORANGE, 0.55), 1, 5)
        sc.tube([(px, 560), (px, 470)], dim(ORANGE, 0.7), 3, 7)
    for y in range(hz, H): sc.d.line([(0, y), (W, y)], fill=mix((50, 10, 4), (6, 1, 1), (y - hz) / (H - hz)))
    sc.tube([(0, hz), (W, hz)], dim(ORANGE, 0.6), 2, 8)
    sc.h.ellipse([wx - 260, hz - 120, wx + 260, hz + 120], fill=(170, 60, 20))          # the forge's light at its foot
    # the blade: a long curved sword point-down in the ground, its edge white-hot, the spine dark
    spine = [(wx - 120 + 150 * math.sin(t * 1.25), 300 + 690 * t) for t in [i / 30 for i in range(31)]]
    edge = [(x + 105 * (1 - (i / 30) ** 2.4) + 6, y - 20 * (i / 30)) for i, (x, y) in enumerate(spine)]
    blade = spine + list(reversed(edge))
    sc.d.polygon(blade, fill=(34, 8, 5)); sc.tube(spine, dim(RED, 0.85), 2, 8)
    sc.tube(edge, (255, 210, 160), 3, 16)
    sc.tube([((sx + ex) / 2 - 18, (sy + ey) / 2) for (sx, sy), (ex, ey) in zip(spine[2:26], edge[2:26])], dim(ORANGE, 0.5), 1, 4)   # the fuller
    hx, hy = spine[0]                                  # the hilt and guard
    sc.tube([(hx - 60, hy), (hx + 120, hy)], ORANGE, 4, 10); sc.d.rectangle([hx + 12, hy - 140, hx + 40, hy], fill=(10, 2, 2))
    sc.tube([(hx + 12, hy), (hx + 12, hy - 140), (hx + 40, hy - 140), (hx + 40, hy)], dim(ORANGE, 0.8), 2, 6)
    for k in range(5): sc.tube([(hx + 12, hy - 20 - k * 24), (hx + 40, hy - 34 - k * 24)], dim(RED, 0.6), 1, 4)
    for _ in range(160):                               # sparks off the edge
        x0, y0 = edge[-1]; a = r.uniform(-0.1, math.pi + 0.1); L = r.uniform(20, 160)
        sc.g.line([(x0, y0), (x0 + L * math.cos(a), y0 - abs(L * math.sin(a)))], fill=mix(ORANGE, (255, 230, 160), r.random()), width=2)
    s, a, sh = title('SLINGBLADE', 'Anton-Regular.ttf', 150, 90, 'metal', spacing=8)
    compose(26, sc.render(), s, a, sh, 'slingblade', 'SB')

def paradox():
    # A dark forest of tall pines, a cave mouth in the rock at its heart with a ring of light inside where time
    # turns back on itself; a power station's cooling tower breathing steam above the trees. All of it doubled in a
    # still lake, as the past is in the present.
    sc = Scene(); r = random.Random(77); hz = 820
    sc.sky(hz, low=(50, 6, 24), high=(3, 0, 3), power=2.0)
    tx = 165                                           # the cooling tower in the clearing left of the rock, its steam
    th = 430; left, right = [], []
    for i in range(21):                                # a cooling tower's curved waist
        t = i / 20; y = hz - th * t; w = 62 + 58 * ((t - 0.72) / 0.72) ** 2
        left.append((tx - w, y)); right.append((tx + w, y))
    sc.d.polygon(left + list(reversed(right)), fill=(12, 2, 6))
    sc.tube(left, dim(ORANGE, 0.6), 1, 6); sc.tube(right, dim(ORANGE, 0.6), 1, 6); sc.tube([left[-1], right[-1]], dim(ORANGE, 0.7), 1, 6)
    for i in (4, 8, 12, 16): sc.tube([left[i], right[i]], dim(RED, 0.35), 1, 3)
    sc.h.ellipse([tx - 70, hz - th - 30, tx + 70, hz - th + 30], fill=(90, 30, 30))
    for k in range(7): sc.tube(circle(tx + 20 + k * 22, hz - th - 50 - k * 44, 50 + k * 16, 30, 0.5)[2:24], dim(PINK, 0.4 - 0.04 * k), 1, 6)
    rock = [(250, hz), (300, hz - 230), (420, hz - 330), (560, hz - 360), (700, hz - 300), (800, hz - 180), (850, hz)]
    sc.d.polygon(rock, fill=(12, 2, 6)); sc.tube(rock, dim(RED, 0.6), 1, 6)
    cave = [(470, hz), (480, hz - 140), (550, hz - 210), (620, hz - 140), (630, hz)]
    sc.d.polygon(cave, fill=(0, 0, 0)); sc.tube(cave, dim(ORANGE, 0.7), 2, 7)
    sc.h.ellipse([470, hz - 220, 630, hz - 20], fill=(150, 50, 40))
    for k, rad in enumerate((70, 52, 34)): sc.tube(circle(550, hz - 100, rad, 48), hue(k / 2), 2, 9)
    sc.g.ellipse([540, hz - 110, 560, hz - 90], fill=WHITE)
    for k in range(26):                                # pines: trunks and stacked boughs, nearer ones taller
        x = r.randint(-20, W + 20)
        if 230 < x < 870 and r.random() < 0.8: continue
        if 40 < x < 300: continue                      # the clearing round the tower
        h = r.randint(420, 760); w = 40 + h * 0.12
        sc.d.polygon([(x, hz - h), (x - w, hz), (x + w, hz)], fill=(4, 0, 2))
        for j in range(6):
            yy = hz - h + j * h / 6; ww = w * (j + 1) / 6
            sc.tube([(x - ww, yy + h / 6), (x, yy), (x + ww, yy + h / 6)], dim(hue(x / W), 0.3 + 0.05 * j), 1, 4)
    for y in range(hz, H): sc.d.line([(0, y), (W, y)], fill=(4, 0, 3))
    refl = Image.composite(sc.art, Image.new('RGB', (W, H)), Image.new('L', (W, H), 255)).crop((0, hz - (H - hz), W, hz)).transpose(Image.FLIP_TOP_BOTTOM)
    rg = sc.glow.crop((0, hz - (H - hz), W, hz)).transpose(Image.FLIP_TOP_BOTTOM)
    sc.art.paste(ImageChops.multiply(refl, Image.new('RGB', refl.size, (110, 110, 110))), (0, hz))
    sc.glow.paste(ImageChops.multiply(rg, Image.new('RGB', rg.size, (90, 90, 90))), (0, hz))
    for k in range(12): sc.t.line([(r.randint(0, W - 300), hz + 20 + k * 30), (r.randint(300, W), hz + 20 + k * 30)], fill=(30, 6, 16), width=1)   # ripples
    sc.tube([(0, hz), (W, hz)], dim(PINK, 0.5), 1, 5)
    s, a, sh = title('PARADOX', 'PlayfairDisplay%5Bwght%5D.ttf', 140, 100, 'carved', spacing=22, variation=[500])
    s2 = s[::-1]; a2 = a[::-1]                          # its reflection, dim, under it
    top = int(np.nonzero(a.max(axis=1) > 0.5)[0].min()); bot = int(np.nonzero(a.max(axis=1) > 0.5)[0].max())
    shift = 2 * bot + 14 - H
    s = np.maximum(s, np.roll(s2, shift, axis=0) * 0.3); a = np.maximum(a, np.roll(a2, shift, axis=0) * 0.3)
    compose(27, sc.render(), s, a, sh, 'paradox', 'PX')

def meltdown():
    # A power station at night after it has gone wrong: the reactor hall broken open, a column of light rising out
    # of it into the sky, a tall stack beside it, a fence and its warning sign in front, the air full of specks.
    sc = Scene(); r = random.Random(78); hz = 860
    sc.sky(hz, low=(70, 14, 10), high=(4, 0, 2), power=1.8)
    cx = 520
    sc.h.polygon([(cx - 50, hz - 330), (cx + 50, hz - 330), (cx + 120, 0), (cx - 120, 0)], fill=(140, 50, 30))        # the column of light
    sc.g.polygon([(cx - 16, hz - 330), (cx + 16, hz - 330), (cx + 30, 0), (cx - 30, 0)], fill=(255, 140, 90))
    sc.d.polygon([(cx - 5, hz - 330), (cx + 5, hz - 330), (cx + 8, 0), (cx - 8, 0)], fill=(255, 235, 220))
    hall = [(150, hz), (150, hz - 300), (380, hz - 300), (420, hz - 360), (470, hz - 320), (560, hz - 380), (610, hz - 300), (900, hz - 300), (900, hz)]
    sc.d.polygon(hall, fill=(14, 3, 2)); sc.tube(hall, dim(ORANGE, 0.75), 2, 8)
    for k in range(8): sc.tube([(180 + k * 90, hz - 260), (180 + k * 90, hz - 30)], dim(RED, 0.3), 1, 4)
    for x in range(180, 880, 40):
        for y in range(hz - 240, hz - 40, 46):
            if r.random() < 0.15: sc.d.rectangle([x, y, x + 14, y + 18], fill=dim(ORANGE, 0.5))
    sx = 760                                           # the stack and its bands
    sc.d.polygon([(sx - 34, hz - 300), (sx - 22, hz - 760), (sx + 22, hz - 760), (sx + 34, hz - 300)], fill=(12, 2, 2))
    sc.tube([(sx - 34, hz - 300), (sx - 22, hz - 760), (sx + 22, hz - 760), (sx + 34, hz - 300)], dim(RED, 0.7), 1, 6)
    for k in range(4): y = hz - 720 + k * 60; sc.tube([(sx - 24, y), (sx + 24, y)], dim(ORANGE, 0.5), 1, 4)
    for y in range(hz, H): sc.d.line([(0, y), (W, y)], fill=mix((30, 8, 4), (4, 1, 1), (y - hz) / (H - hz)))
    fy = 1000                                          # the fence: posts, wire, a warning sign
    sc.tube([(0, fy - 130), (W, fy - 130)], dim(ORANGE, 0.5), 1, 4); sc.tube([(0, fy - 60), (W, fy - 60)], dim(ORANGE, 0.5), 1, 4)
    for k in range(-1, 12):
        x = k * 100 + 30; sc.tube([(x, fy), (x, fy - 160)], dim(RED, 0.7), 2, 6)
        for j in range(5): sc.d.line([(x, fy - 140 + j * 28), (x + 100, fy - 140 + (j + 1) * 28)], fill=dim(ORANGE, 0.25), width=1)
    wx, wy = 300, fy - 180                             # the warning sign: a trefoil in a triangle
    tri = [(wx, wy - 70), (wx + 80, wy + 60), (wx - 80, wy + 60)]
    sc.d.polygon(tri, fill=(40, 14, 2)); sc.tube(tri, ORANGE, 3, 10, closed=True)
    for k in range(3):
        a0 = -math.pi / 2 + k * 2 * math.pi / 3
        blade = [(wx, wy + 16)] + [(wx + 42 * math.cos(a0 + t), wy + 16 + 42 * math.sin(a0 + t)) for t in [i / 8 * 1.0 - 0.5 for i in range(9)]]
        sc.d.polygon(blade, fill=ORANGE)
    sc.d.ellipse([wx - 12, wy + 4, wx + 12, wy + 28], fill=(40, 14, 2)); sc.d.ellipse([wx - 7, wy + 9, wx + 7, wy + 23], fill=ORANGE)
    for _ in range(700):                               # specks in the air
        x, y = r.randint(0, W), r.randint(0, H); b = r.random()
        sc.t.point((x, y), fill=dim(mix(ORANGE, WHITE, 0.4), 0.2 + 0.6 * b))
        if b > 0.97: sc.g.ellipse([x - 3, y - 3, x + 3, y + 3], fill=ORANGE)
    s, a, sh = title('MELTDOWN', 'BlackOpsOne-Regular.ttf', 140, 110, 'stripe', spacing=8)
    compose(28, sc.render(), s, a, sh, 'meltdown', 'MD')

BATCH2 = [('negativespace', negativespace), ('nightdrive', nightdrive), ('unspoken', unspoken), ('cybershrine', cybershrine),
          ('stowaway', stowaway), ('chromefury', chromefury), ('ascension', ascension), ('refraction', refraction)]
BATCH3 = [('psistorm', psistorm), ('bloodwave', bloodwave), ('dustfall', dustfall), ('superposition', superposition),
          ('severed', severed), ('slingblade', slingblade), ('paradox', paradox), ('meltdown', meltdown)]
for name, fn in BATCH3 + BATCH2 + [('neonrain', neonrain), ('hellforge', hellforge), ('starcourt', starcourt), ('sandsea', sandsea), ('lightcycle', lightcycle),
                 ('lastlight', lastlight), ('hardwired', hardwired), ('dreamstate', dreamstate)]:
    if (only is None and (name, fn) not in BATCH3) or (only is not None and (name in only or ('batch2' in only and (name, fn) in BATCH2)
                                                                    or ('batch3' in only and (name, fn) in BATCH3))):
        fn(); print('done', name)
