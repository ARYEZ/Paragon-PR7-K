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
    globals()['LAST_TITLE_MASK'] = m                 # (1.36.0) the letters alone, for art set behind them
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
def neonGlyphs(sc, x, y, w, rows, col, r, size=1.0):
    # a vertical neon sign of made-up glyphs: a frame, then a stack of simple strokes (no real writing)
    cell = w * 1.15
    h = rows * cell + w * 0.3
    sc.d.rectangle([x - 3, y - 3, x + w + 3, y + h + 3], fill=(8, 1, 4))
    sc.tube([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], dim(col, 0.8), 2, 8, closed=True)
    for k in range(rows):
        cx, cy = x + w / 2, y + w * 0.25 + k * cell + cell / 2; s = w * 0.32
        kind = r.randint(0, 5); c = mix(col, WHITE, 0.25)
        if kind == 0: pts = [(cx - s, cy - s), (cx + s, cy - s), (cx + s, cy + s)]
        elif kind == 1: pts = [(cx - s, cy), (cx + s, cy), (cx, cy - s), (cx, cy + s)]
        elif kind == 2: pts = [(cx - s, cy - s), (cx - s, cy + s), (cx + s, cy + s)]
        elif kind == 3: pts = [(cx - s, cy - s * 0.4), (cx + s, cy - s * 0.4), (cx + s * 0.3, cy + s)]
        elif kind == 4: pts = [(cx, cy - s), (cx - s, cy + s), (cx + s, cy + s)]
        else: pts = [(cx - s, cy + s), (cx - s, cy - s), (cx + s, cy - s), (cx + s, cy + s)]
        if kind == 1: sc.tube(pts[:2], c, 2, 7); sc.tube(pts[2:], c, 2, 7)
        else: sc.tube(pts, c, 2, 7)
    sc.h.rectangle([x - w, y, x + 2 * w, y + h], fill=dim(col, 0.22))
    return h

def neonrainStreet():
    # (1.37.0, mock-up A) down in a street canyon: towers rising into fog either side, hung with vertical neon signs
    # of made-up glyphs and a flickering hologram panel; heavy rain lit by the signs; the wet street mirroring the
    # neon; figures under glowing umbrellas; steam from a vent; a hovercar's lights crossing high up.
    sc = Scene(); r = random.Random(71); vx, vy = W // 2, 600; street = 760
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=mix((4, 0, 4), (60, 10, 26), (1 - abs(y - vy) / H) ** 3))
    sc.h.ellipse([vx - 260, vy - 420, vx + 260, vy + 160], fill=(90, 24, 40))          # the fog's glow down the street
    def block(side, xin, xout, top, bottom, t):
        # a tower: its front face (dark, window bands lit), its side face running toward the street's vanishing
        # point (lit by the street's glow), its edge a neon tube; fading into the fog with depth t (1 far)
        base = mix((14, 3, 8), (70, 22, 38), t ** 1.2)
        x0, x1 = min(xin, xout), max(xin, xout)
        sc.d.rectangle([x0, top, x1, bottom], fill=base)
        k = 0.12                                        # the side face: from the inner edge part way to the VP
        sx = xin + (vx - xin) * k; stop = top + (vy - top) * k; sbot = bottom + (vy - bottom) * k
        side_ = [(xin, top), (sx, stop), (sx, sbot), (xin, bottom)]
        sc.d.polygon(side_, fill=mix(base, (120, 30, 60), 0.35))
        bright = 0.9 - 0.6 * t
        for yy in range(int(top) + 14, int(bottom) - 8, 18):     # window bands across the front
            if r.random() < 0.55:
                c = mix(base, mix(ORANGE, PINK, r.random()), 0.75 * bright)
                for xx in range(int(x0) + 6, int(x1) - 4, 9):
                    if r.random() < 0.7: sc.d.rectangle([xx, yy, xx + 5, yy + 5], fill=c)
        col = dim(hue(0.1 + 0.8 * r.random()), bright)
        if t < 0.7: sc.tube([(xin, bottom), (xin, top), (xout, top)], col, 2, 6)   # the far ones lost in the fog
        if r.random() < 0.5: sc.g.ellipse([(x0 + x1) / 2 - 5, top - 22, (x0 + x1) / 2 + 5, top - 12], fill=dim(RED, bright))
    for k in range(6, -1, -1):                          # towers in ranks, far to near, each side
        t = k / 6.0
        for side in (-1, 1):
            inner = vx + side * (36 + 330 * (1 - t) ** 1.5)
            outer = inner + side * (90 + 330 * (1 - t))
            top = vy - 140 - 880 * (1 - t) ** 1.3 - r.randint(0, 90)
            bottom = street + 60 * (1 - t)
            block(side, inner, outer, top, bottom, t)
            if r.random() < 0.85 and k < 6:             # a vertical sign hanging off the inner edge, over the street
                w = int(16 + 30 * (1 - t)); rows = r.randint(4, 8)
                sx = inner - w - 10 if side > 0 else inner + 10
                sy = top + r.randint(60, 240)
                neonGlyphs(sc, sx, sy, w, rows, hue(r.random()), r)
    # a hologram panel on the right: a big glowing glyph, scan lines through it, flickering
    hx0, hy0, hw, hh = 690, 250, 230, 300
    holo = Image.new('RGB', (W, H)); hd = ImageDraw.Draw(holo)
    hd.rectangle([hx0, hy0, hx0 + hw, hy0 + hh], outline=(255, 80, 140), width=3)
    for k in range(5):
        hd.arc([hx0 + 30 + k * 12, hy0 + 40 + k * 12, hx0 + hw - 30 - k * 12, hy0 + hh - 60 - k * 12], 200, 340, fill=(255, 120, 90), width=4)
    hd.polygon([(hx0 + hw / 2, hy0 + 70), (hx0 + hw - 50, hy0 + hh - 50), (hx0 + 50, hy0 + hh - 50)], outline=(255, 60, 120), width=4)
    ha = np.asarray(holo, np.float32) * np.where((np.arange(H) % 4 < 2), 1.0, 0.35)[:, None, None]
    sc.glow.paste(Image.fromarray(np.clip(np.asarray(sc.glow, np.float32) + ha * 0.8, 0, 255).astype(np.uint8)))
    sc.art.paste(Image.fromarray(np.clip(np.asarray(sc.art, np.float32) + ha * 0.4, 0, 255).astype(np.uint8)))
    sc.h.rectangle([hx0, hy0, hx0 + hw, hy0 + hh], fill=(90, 20, 50))
    # a hovercar crossing high up, its lights streaking
    for fx, fy, L, col in ((330, 470, 200, ORANGE), (560, 400, 120, PINK)):
        for k in range(L):
            c = dim(col, (k / L) ** 2)
            sc.g.point((fx + k, fy), fill=c); sc.d.point((fx + k, fy), fill=c)
        sc.d.polygon([(fx + L - 4, fy - 6), (fx + L + 34, fy - 8), (fx + L + 44, fy + 2), (fx + L - 2, fy + 4)], fill=(6, 1, 3))
        sc.g.ellipse([fx + L + 36, fy - 4, fx + L + 46, fy + 4], fill=(255, 230, 210))
        sc.h.polygon([(fx + L + 44, fy), (fx + L + 260, fy + 60), (fx + L + 260, fy - 40)], fill=(70, 30, 20))
    # the wet street: the scene above mirrored, blurred down, darker, rippled, plus pools of light
    for y in range(street, H): sc.d.line([(0, y), (W, y)], fill=mix((14, 2, 8), (3, 0, 2), (y - street) / (H - street)))
    up = ImageChops.add(sc.art, sc.glow.filter(ImageFilter.GaussianBlur(6)))
    refl = up.crop((0, street - (H - street), W, street)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur((3, 14)))
    ra = np.asarray(refl, np.float32)
    ripple = (0.55 + 0.45 * np.sin(np.arange(H - street)[:, None] * 0.35)) * np.linspace(0.75, 0.25, H - street)[:, None]
    floor = np.asarray(sc.art, np.float32)[street:H]
    sc.art.paste(Image.fromarray(np.clip(floor + ra * ripple[..., None] * 0.6, 0, 255).astype(np.uint8)), (0, street))
    for k in range(-6, 7):                             # the street's lines, faint, to the vanishing point
        sc.d.line([(vx + k * 8, street), (vx + k * 170, H)], fill=dim(GRIDC, 0.35), width=1)
    # figures under glowing umbrellas, rim-lit by the street's light
    for fx, fy, s in ((320, 930, 1.0), (770, 990, 1.35), (520, 860, 0.7), (880, 880, 0.8)):
        col = hue(r.random())
        body = [(fx - 16 * s, fy), (fx - 13 * s, fy - 46 * s), (fx - 11 * s, fy - 72 * s), (fx + 11 * s, fy - 72 * s),
                (fx + 13 * s, fy - 46 * s), (fx + 16 * s, fy)]
        sc.d.polygon(body, fill=(2, 0, 1)); sc.d.ellipse([fx - 8 * s, fy - 90 * s, fx + 8 * s, fy - 72 * s], fill=(2, 0, 1))
        sc.tube(body, mix(col, WHITE, 0.45), 2, 8); sc.tube(circle(fx, fy - 81 * s, 9 * s, 24), mix(col, WHITE, 0.45), 2, 6)
        dome = [(fx + 50 * s * math.cos(a), fy - 100 * s + 30 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 24)]
        sc.d.polygon(dome, fill=dim(col, 0.55)); sc.g.polygon(dome, fill=dim(col, 0.5))
        sc.tube(dome + [dome[0]], mix(col, WHITE, 0.2), 2, 8)
        sc.tube([(fx, fy - 130 * s), (fx, fy - 40 * s)], mix(col, WHITE, 0.6), 2, 8)   # the lit shaft
        sc.h.ellipse([fx - 70 * s, fy - 150 * s, fx + 70 * s, fy - 50 * s], fill=dim(col, 0.35))
        sc.h.ellipse([fx - 60 * s, fy - 8, fx + 60 * s, fy + 34], fill=dim(col, 0.3))             # its light on the wet street
    for k in range(8):                                 # steam from a vent
        sc.h.ellipse([200 - 30 - k * 10, 900 - k * 55 - 40, 200 + 30 + k * 10, 900 - k * 55 + 40], fill=(110 - k * 10, 60 - k * 6, 70 - k * 6))
        sc.t.ellipse([200 - 12 - k * 6, 900 - k * 55 - 14, 200 + 12 + k * 6, 900 - k * 55 + 14], outline=dim(mix(PINK, WHITE, 0.6), 0.25 - 0.025 * k))
    rr = random.Random(9)                              # heavy rain, brighter where it passes the light
    glowNow = np.asarray(sc.glow.filter(ImageFilter.GaussianBlur(30)), np.float32).max(axis=2)
    for _ in range(3200):
        x, y, L, b = rr.randint(-100, W), rr.randint(-60, H), rr.randint(20, 70), rr.random()
        lit = glowNow[min(H - 1, max(0, y)), min(W - 1, max(0, x))] / 255
        c = dim(mix(hue(x / W), WHITE, 0.3), min(0.8, 0.08 + 0.3 * b * b + 0.45 * lit))
        sc.t.line([(x, y), (x + L * 0.12, y + L)], fill=c, width=1)
    for _ in range(140):                               # splashes on the street
        x, y, w = rr.randint(0, W), rr.randint(street + 20, H - 10), rr.randint(6, 18)
        sc.t.ellipse([x - w, y - w // 4, x + w, y + w // 4], outline=dim(PINK, 0.5))
    s, a, sh = title('NEON RAIN', 'TiltNeon%5BXROT,YROT%5D.ttf', 165, 150, 'tube', broken=8)
    compose(5, sc.render(), s, a, sh, 'neonrain', 'NR')

def neonrainCity():
    # (1.37.0, mock-up B) the megacity from above at night: dark blocks to the horizon in layers of fog, a few towers
    # rising out of it, flare stacks bursting fire, searchlights sweeping low clouds, hovercars streaking, sheets of rain
    sc = Scene(); r = random.Random(72); hz = 560
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=mix((3, 0, 3), (70, 14, 30), (1 - abs(y - hz) / H) ** 4))
    for k in range(6):                                 # low clouds lit from below
        y = 120 + k * 70; sc.h.ellipse([-200 + r.randint(-100, 100), y - 30, W + 200, y + 30], fill=(50 + k * 6, 12, 26))
    for k in range(5):                                 # searchlights sweeping up into the clouds
        bx = 120 + k * 220 + r.randint(-40, 40); ang = math.radians(r.uniform(-25, 25))
        tx, ty = bx + math.sin(ang) * 700, hz - 700
        sc.h.polygon([(bx - 6, hz + 40), (bx + 6, hz + 40), (tx + 70, ty), (tx - 70, ty)], fill=(80, 40, 50))
    # the city: rows of blocks from the horizon toward us, each row bigger, lights in their windows, fog thinning
    for row in range(14):
        t = row / 13.0; y = hz + int(700 * t ** 1.6); size = 8 + 90 * t ** 1.5
        fog = 1 - t
        x = -r.randint(0, int(size))
        while x < W:
            w = size * r.uniform(0.6, 1.4); h = size * r.uniform(0.5, 2.4) * (1.6 if r.random() < 0.08 else 1)
            base = mix((8, 2, 6), (60, 16, 30), fog * 0.8)
            sc.d.rectangle([x, y - h, x + w, y + size], fill=base)
            if size > 5:
                for yy in range(int(y - h) + 4, int(y + size) - 2, max(4, int(size / 6))):
                    for xx in range(int(x) + 3, int(x + w) - 2, max(4, int(size / 7))):
                        if r.random() < 0.42: sc.d.rectangle([xx, yy, xx + max(1, size / 22), yy + max(1, size / 18)], fill=mix(base, mix(mix(ORANGE, WHITE, 0.25), PINK, r.random()), 0.95 - 0.4 * fog))
            x += w + size * r.uniform(0.05, 0.4)
    sc.h.rectangle([0, hz - 40, W, H], fill=(70, 26, 20))          # the city's warm haze
    for tx, th, tw in ((190, 560, 70), (800, 680, 90), (470, 430, 50), (980, 400, 46)):   # towers rising out of it
        y0 = hz + 120; sc.d.rectangle([tx, y0 - th, tx + tw, y0 + 200], fill=(10, 2, 6))
        sc.tube([(tx, y0 + 200), (tx, y0 - th), (tx + tw, y0 - th), (tx + tw, y0 + 200)], dim(hue(tx / W), 0.85), 2, 8)
        for yy in range(y0 - th + 10, y0 + 200, 12):
            for xx in range(tx + 6, tx + tw - 4, 9):
                if r.random() < 0.25: sc.d.rectangle([xx, yy, xx + 3, yy + 4], fill=mix((10, 2, 6), ORANGE, 0.6))
        sc.g.ellipse([tx + tw // 2 - 5, y0 - th - 16, tx + tw // 2 + 5, y0 - th - 6], fill=RED)
    for fx, fy, fh in ((330, 800, 150), (640, 760, 120), (110, 860, 180), (930, 820, 140)):   # flare stacks, bursting fire
        stack = [(fx - 26, fy + 140), (fx - 14, fy), (fx + 14, fy), (fx + 26, fy + 140)]   # a squat industrial chimney
        sc.d.polygon(stack, fill=(8, 2, 3)); sc.tube(stack, dim(RED, 0.75), 2, 6)
        sc.tube([(fx - 16, fy + 14), (fx + 16, fy + 14)], dim(ORANGE, 0.6), 2, 5)   # one lit band near the top
        fh = fh * 1.9
        for layer, (wk, hk, colL) in enumerate(((1.0, 1.0, (120, 12, 10)), (0.7, 0.8, (165, 30, 14)), (0.4, 0.55, (190, 55, 22)), (0.18, 0.3, (210, 110, 95)))):
            pts = []
            for i in range(25):                        # a flame: wide at the base, flickering to a point
                t = i / 24; w = 64 * wk * math.sin(min(1, t * 1.4) * math.pi * 0.5) * (1 - t) ** 0.7 * (1 + 0.25 * math.sin(t * 17 + fx))
                pts.append((fx - w, fy - t * fh * hk))
            pts += [(fx + (fx - x) + 4 * math.sin(i + fx), y) for i, (x, y) in enumerate(reversed(pts))]
            sc.d.polygon(pts, fill=colL)
            if layer < 2: sc.g.polygon(pts, fill=dim(colL, 0.45))
        sc.h.ellipse([fx - 150, fy - fh - 90, fx + 150, fy + 70], fill=(110, 22, 12))
        rs = random.Random(fx)                         # smoke rising from the flame, lit from below; sparks thrown up
        for k in range(7):
            sy = fy - fh - 40 - k * 55; sxo = k * 14; rad = 40 + k * 16
            sc.h.ellipse([fx + sxo - rad, sy - rad * 0.6, fx + sxo + rad, sy + rad * 0.6], fill=(70 - k * 7, 24 - k * 2, 18 - k * 2))
        for _ in range(26):
            a_ = rs.uniform(-0.6, 0.6); L = rs.uniform(20, 120); x0, y0 = fx + rs.uniform(-10, 10), fy - fh * rs.uniform(0.3, 0.9)
            sc.t.line([(x0, y0), (x0 + math.sin(a_) * L * 0.3, y0 - L * 0.3)], fill=mix((255, 180, 130), ORANGE, rs.random()), width=1)
    for _ in range(14):                                # hovercars streaking over the city
        fx, fy, L = r.randint(0, W), r.randint(hz - 260, hz + 260), r.randint(60, 220); col = r.choice((ORANGE, PINK, RED))
        for k in range(L):
            c = dim(col, (k / L) ** 2); sc.g.point((fx + k, fy + k * 0.08), fill=c); sc.d.point((fx + k, fy + k * 0.08), fill=c)
        sc.g.ellipse([fx + L - 4, fy + L * 0.08 - 4, fx + L + 4, fy + L * 0.08 + 4], fill=(255, 230, 210))
    rr = random.Random(10)                             # sheets of rain over it all
    for _ in range(2600):
        x, y, L, b = rr.randint(-200, W), rr.randint(-60, H), rr.randint(30, 90), rr.random()
        sc.t.line([(x, y), (x + L * 0.18, y + L)], fill=dim(mix(hue(x / W), WHITE, 0.25), 0.1 + 0.35 * b * b), width=1)
    s, a, sh = title('NEON RAIN', 'TiltNeon%5BXROT,YROT%5D.ttf', 165, 150, 'tube', broken=8)
    compose(5, sc.render(), s, a, sh, 'neonrain', 'NR')

def neonrain():
    # A rain-soaked neon city at night (the scene the owner approved first, kept as drawn).
    # (1.37.0, the owner's choice) NEON RAIN is now the megacity (B); the street canyon (A) and the first city are kept
    if _os.environ.get('NR_VARIANT') == 'A': return neonrainStreet()
    if _os.environ.get('NR_VARIANT', 'B') != 'OLD': return neonrainCity()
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
    HOLO = _os.environ.get('PARAGON_HOLO', '6389408')
    # Inspired by a picture the owner sent (our own woman, not the film's character): a giant hologram of a woman
    # leaning over the city in the haze, her hand reaching down towards a lone figure in a long coat on a walkway,
    # her light flickering in bands.
    sc = Scene(); r = random.Random(73); hz = 980
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=mix((10, 2, 6), (90, 26, 34), (y / H) ** 1.6))
    for k in range(9):                                 # towers faint in the haze
        x = 20 + k * 125 + r.randint(-20, 20); w = r.randint(60, 110); h = r.randint(300, 640)
        sc.tube([(x, hz), (x, hz - h), (x + w, hz - h), (x + w, hz)], dim(ORANGE, 0.12), 1, 3)
    # the woman: a photo traced into a hologram (tools/expansion_art/hologram_<id>.png, made by trace.py)
    holo = Image.open(HERE + '/hologram_' + HOLO + '.png').convert('RGBA')
    th = 1000; tw = int(holo.width * th / holo.height); holo = holo.resize((tw, th), Image.LANCZOS)
    hx0, hy0 = (40, 250) if tw < 760 else (0, 250)
    rgb = holo.convert('RGB'); al = holo.getchannel('A')
    lines = Image.new('RGB', (W, H)); lines.paste(rgb, (hx0, hy0), al)
    her = Image.new('L', (W, H)); her.paste(al, (hx0, hy0))          # where she is
    L_ = np.asarray(lines, np.float32); A_ = np.asarray(her, np.float32)[..., None] / 255
    rows = np.arange(H)[:, None, None]
    # (1.36.0, the owner's ask: a much stronger hologram) harder, wider scan lines, a wider colour split on her lines
    # themselves, two echoes, a see-through wash filling her, more glitches and sparkles, a projection beam below
    scan = np.where(rows % 6 < 2, 1.75, 0.32)                        # interlaced scan lines through her
    L_ = L_ * scan
    def shifted(arr, dx, dy): return np.roll(np.roll(arr, dx, axis=1), dy, axis=0)
    split = shifted(L_, -14, 0) * np.array([1.0, 0.2, 0.55]) + shifted(L_, 14, 0) * np.array([1.0, 0.6, 0.15])  # colour-split edges
    echo = shifted(L_, 0, -18) * 0.34 + shifted(L_, 6, -40) * 0.16    # two faint echoes, frames behind
    wash = (np.array([150, 40, 70], np.float32) * A_ * 0.28 * scan)  # the projection's light filling her, see-through
    holoArt = np.clip(L_ * 0.6 + echo + split * 0.35 + wash, 0, 255)
    holoGlow = np.clip(L_ * 1.0 + split * 0.6 + echo * 0.6 + wash * 0.8, 0, 255)
    sc.h.ellipse([hx0 + tw * 0.05, hy0 - 60, hx0 + tw * 0.95, hy0 + th * 0.85], fill=(80, 20, 40))
    beamX = hx0 + tw * 0.5                             # the projection beam: a cone of light rising from below into her
    sc.h.polygon([(beamX - 40, H), (beamX + 40, H), (hx0 + tw * 0.9, hy0 + th * 0.35), (hx0 + tw * 0.1, hy0 + th * 0.35)], fill=(70, 18, 34))
    for k in range(42):                                # light streaking up through her
        x = hx0 + r.randint(int(tw * 0.1), int(tw * 0.9)); y0 = hy0 + r.randint(100, th - 100); L = r.randint(80, 320)
        sc.h.line([(x, y0), (x, y0 - L)], fill=dim(hue(r.random()), 0.5), width=r.randint(2, 6))
        sc.t.line([(x, y0), (x, y0 - L * 0.6)], fill=dim(mix(PINK, WHITE, 0.5), 0.35), width=1)
    sc.art.paste(Image.fromarray(np.clip(np.asarray(sc.art, np.float32) + holoArt, 0, 255).astype(np.uint8)), (0, 0))
    sc.glow.paste(Image.fromarray(np.clip(np.asarray(sc.glow, np.float32) + holoGlow, 0, 255).astype(np.uint8)), (0, 0))
    edge = np.asarray(her.filter(ImageFilter.FIND_EDGES), np.float32)
    ys, xs = np.nonzero(edge > 60)
    for _ in range(620):                               # sparkles shed from her edges
        i = r.randrange(len(ys)); x, y = xs[i] + r.randint(-30, 30), ys[i] + r.randint(-30, 10); b = r.random()
        sc.t.point((x, y), fill=dim(mix(PINK, WHITE, 0.6), 0.4 + 0.6 * b))
        if b > 0.9: sc.g.ellipse([x - 3, y - 3, x + 3, y + 3], fill=dim(PINK, 0.9))
    cx, cy = hx0 + tw // 2, hy0 + 330
    for gi in range(15):                               # glitch bands where the projection slips, some flaring; her face
        if gi < 2:                                     # kept readable: only two thin, small slips across it
            y = r.randint(hy0 + 80, hy0 + 360); h = r.randint(3, 6); dx = r.choice((-1, 1)) * r.randint(10, 22)
        else:
            y = r.randint(hy0 + 400, hy0 + th - 160); h = r.randint(5, 26); dx = r.choice((-1, 1)) * r.randint(24, 90)
        for layer in (sc.art, sc.glow):
            band = layer.crop((hx0 - 80, y, hx0 + tw + 80, y + h)); layer.paste(band, (hx0 - 80 + dx, y))
        if r.random() < 0.7: sc.g.rectangle([hx0 + dx, y, hx0 + tw + dx, y + 2], fill=dim(hue(r.random()), 0.7))
        sc.t.line([(hx0, y), (hx0 + tw, y)], fill=(110, 40, 60), width=1)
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
    compose(23, sc.render(), s, a, sh_, 'dustfall' + _os.environ.get('PARAGON_HOLO_NAME', ''), 'DF')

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

def khopesh(sc, cx, cy, length, angleDeg=45.0, edge=None, mirror=False, glint=False, shapes=False, handleLength=1.0, stretch=(1.0, 1.0), drawHandle=True):
    # (1.36.0, the owner's reference) A sickle sword in silhouette: a long dark handle with gold inlay, a spike at the
    # neck, the blade sweeping out in a deep hooked curve to a point. Traced by hand from the shape (not the picture):
    # points in the reference's own pixels, the butt at (1880, 900) and the point at (20, 92), turned so the handle-to-
    # point line rises at angleDeg up to the left, scaled to `length` and centred on (cx, cy).
    blade = [(1096, 574), (1000, 528), (900, 478), (832, 430), (800, 395),              # neck top to the spike
             (788, 418), (760, 455), (690, 494), (600, 510), (500, 496), (420, 462), (350, 412), (292, 352),
             (256, 290), (240, 232), (246, 206), (292, 188),                              # the inner curve to the hook's point
             (276, 166), (240, 124), (190, 94), (130, 80), (60, 84), (20, 92),            # the hook's back to the tip
             (80, 110), (130, 136), (162, 186), (186, 252), (212, 322), (252, 392), (312, 452), (382, 502),
             (462, 546), (562, 580), (662, 595), (760, 592), (850, 578), (950, 596), (1050, 640)]   # the outer curve
    edge = edge or dim(ORANGE, 0.95)
    if not drawHandle: blade = blade + [(1320, 668)]   # no handle: the blade tapers off to a point instead
    a0 = math.atan2(92 - 900, 20 - 1880); a1 = math.radians(180 + angleDeg)
    fx = -1 if mirror else 1                           # mirror: the handle on the left, the point rising to the right
    ca, sa = math.cos(a1 - a0), math.sin(a1 - a0)
    k = length / math.hypot(1860, 808); mx, my = (1880 + 20) / 2, (900 + 92) / 2
    def T(p):
        x, y = p[0] - mx, p[1] - my
        return (cx + stretch[0] * fx * k * (x * ca - y * sa), cy + stretch[1] * k * (x * sa + y * ca))
    hw = 36                                            # the handle: neck to butt, rounded off
    ax_, ay_ = 1880 - 1084, 900 - 610; al = math.hypot(ax_, ay_); nx, ny = -ay_ / al * hw, ax_ / al * hw
    bx_, by_ = 1084 + ax_ * handleLength, 610 + ay_ * handleLength   # (1.36.0) the butt, square; the handle can be longer
    handle = [(1084 + nx, 610 + ny), (bx_ + nx, by_ + ny), (bx_ - nx, by_ - ny), (1084 - nx, 610 - ny)]
    # (1.36.0, the owner's ask: "rough around the edges") the traced points joined by smooth curves (Catmull-Rom),
    # sharp only at the real corners: the neck, the spike, the hook's point, the tip
    def spline(run, steps=14):
        out = []
        for i in range(len(run) - 1):
            p0, p1, p2 = run[max(i - 1, 0)], run[i], run[i + 1]; p3 = run[min(i + 2, len(run) - 1)]
            for s in range(steps):
                t = s / steps; t2, t3 = t * t, t * t * t
                out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                        + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
        return out + [run[-1]]
    corners = [0, 4, 16, 22, len(blade) - 1]
    runs = [spline(blade[corners[i]:corners[i + 1] + 1]) for i in range(len(corners) - 1)]
    outline = [p for r_ in runs for p in r_[:-1]] + [blade[-1]]
    B, Hd = [T(p) for p in outline], [T(p) for p in handle]
    cutting = [T(p) for p in runs[3]]                  # the outer curve, tip to neck
    SS = 4                                             # everything drawn at 4x and scaled down: smooth edges
    def big(pts): return [(x * SS, y * SS) for x, y in pts]
    def shrink(img): return img.resize((W, H), Image.LANCZOS)
    bm4 = Image.new('L', (W * SS, H * SS)); ImageDraw.Draw(bm4).polygon(big(B), fill=255)
    hm4 = Image.new('L', (W * SS, H * SS))
    if drawHandle: ImageDraw.Draw(hm4).polygon(big(Hd), fill=255)
    bmask, hmask = shrink(bm4), shrink(hm4); del bm4, hm4
    m = ImageChops.lighter(bmask, hmask)
    if shapes:                                         # (1.36.0) just the shapes, to letter in the title's own style
        rib = [((760, 592), (760, 455)), ((662, 595), (690, 494)), ((562, 580), (600, 510)), ((462, 546), (500, 496)),
               ((382, 502), (420, 462)), ((312, 452), (350, 412)), ((252, 392), (292, 352)), ((212, 322), (256, 290)),
               ((186, 252), (240, 232))]
        c4 = Image.new('L', (W * SS, H * SS)); cd = ImageDraw.Draw(c4); cw_ = max(2, int(2.2 * SS * length / 1500))
        for p, q in rib:
            p2 = (p[0] + (q[0] - p[0]) * 0.12, p[1] + (q[1] - p[1]) * 0.12); q2 = (q[0] + (p[0] - q[0]) * 0.12, q[1] + (p[1] - q[1]) * 0.12)
            cd.line(big([T(p2), T(q2)]), fill=255, width=cw_)
        for t0, t1, s in (((0.06, 0.5, 0.45), (0.56, 0.9, -0.45)) if drawHandle else ()):   # the handle's inlay
            pa = (1084 + ax_ * t0 + nx * s, 610 + ay_ * t0 + ny * s); pb = (1084 + ax_ * t1 + nx * s, 610 + ay_ * t1 + ny * s)
            cd.line(big([T(pa), T(pb)]), fill=255, width=cw_)
        ring = [(1084 + nx * 1.1, 610 + ny * 1.1), (1084 - nx * 1.1, 610 - ny * 1.1)]
        if drawHandle: cd.line(big([T(p) for p in ring]), fill=255, width=int(cw_ * 1.6))   # the collar where blade meets handle
        return dict(blade=bmask, handle=hmask, cuts=shrink(c4), tip=T((20, 92)), bladePath=B, handlePath=Hd if drawHandle else [])
    hard = m.point(lambda v: 255 if v > 8 else 0).filter(ImageFilter.MaxFilter(3))
    for layer in (sc.glow, sc.halo, sc.top): layer.paste((0, 0, 0), (0, 0), hard)   # nothing glows over the silhouette
    sc.art.paste((8, 3, 2), (0, 0), hmask)             # the handle black, as the reference's
    bx = [p[0] for p in B]; x0_, x1_ = min(bx), max(bx)  # the blade a dark gold, lit towards its hook
    grad = Image.linear_gradient('L').rotate(90).resize((max(2, int(x1_ - x0_)), H))
    if not mirror: grad = grad.transpose(Image.FLIP_LEFT_RIGHT)
    gold = Image.new('RGB', (W, H)); goldMask = Image.new('L', (W, H))
    goldMask.paste(grad, (int(x0_), 0))
    gold.paste((150, 74, 20), (0, 0), goldMask); gold.paste((56, 22, 8), (0, 0), ImageChops.invert(goldMask))
    sc.art.paste(gold, (0, 0), bmask)
    lines = []                                         # (points, colour, width, glow width, closed)
    lines.append((B, edge, 2, 9, True))                # the blade's edge lit
    lines.append((cutting, (255, 214, 150), 2, 5, False))   # its cutting edge (the outer curve) white-hot
    rib = [((760, 592), (760, 455)), ((662, 595), (690, 494)), ((562, 580), (600, 510)), ((462, 546), (500, 496)),
           ((382, 502), (420, 462)), ((312, 452), (350, 412)), ((252, 392), (292, 352)), ((212, 322), (256, 290)),
           ((186, 252), (240, 232))]
    for p, q in rib:                                   # kept a little inside the smoothed edges
        p2 = (p[0] + (q[0] - p[0]) * 0.1, p[1] + (q[1] - p[1]) * 0.1); q2 = (q[0] + (p[0] - q[0]) * 0.1, q[1] + (p[1] - q[1]) * 0.1)
        lines.append(([T(p2), T(q2)], dim(edge, 0.45), 1, 3, False))
    lines.append((Hd, dim(edge, 0.8), 2, 7, True))     # the handle's outline and its inlay
    for t0, t1, s in ((0.06, 0.5, 0.45), (0.56, 0.9, -0.45)):
        pa = (1084 + ax_ * t0 + nx * s, 610 + ay_ * t0 + ny * s); pb = (1084 + ax_ * t1 + nx * s, 610 + ay_ * t1 + ny * s)
        lines.append(([T(pa), T(pb)], dim(edge, 0.7), 1, 4, False))
    ring = [(1084 + nx * 1.25, 610 + ny * 1.25), (1084 - nx * 1.25, 610 - ny * 1.25)]
    lines.append(([T(p) for p in ring], edge, 3, 8, False))   # the collar at the neck
    art4, glow4 = Image.new('RGB', (W * SS, H * SS)), Image.new('RGB', (W * SS, H * SS))
    a4, g4 = ImageDraw.Draw(art4), ImageDraw.Draw(glow4)
    for pts, col, w_, gw, closed in lines:
        pts = big(list(pts) + ([pts[0]] if closed else []))
        g4.line(pts, fill=col, width=gw * SS, joint='curve')
        a4.line(pts, fill=mix(col, WHITE, 0.3), width=w_ * SS, joint='curve')
    sc.art.paste(ImageChops.lighter(sc.art, shrink(art4))); sc.glow.paste(ImageChops.lighter(sc.glow, shrink(glow4)))
    del art4, glow4
    if glint:                                          # a spark where the hook comes to its point
        gx, gy = T((20, 92)); s_ = length / 1600
        sc.h.ellipse([gx - 90 * s_, gy - 90 * s_, gx + 90 * s_, gy + 90 * s_], fill=(140, 70, 24))
        sc.g.ellipse([gx - 7 * s_, gy - 7 * s_, gx + 7 * s_, gy + 7 * s_], fill=(255, 230, 190))
        sc.d.ellipse([gx - 3 * s_, gy - 3 * s_, gx + 3 * s_, gy + 3 * s_], fill=(255, 255, 255))
        for ang, ln in ((0, 46), (90, 46), (45, 18), (135, 18)):
            dx, dy = math.cos(math.radians(ang)) * ln * s_, math.sin(math.radians(ang)) * ln * s_
            sc.g.line([(gx - dx, gy - dy), (gx + dx, gy + dy)], fill=(255, 200, 140), width=2)
            sc.d.line([(gx - dx * 0.6, gy - dy * 0.6), (gx + dx * 0.6, gy + dy * 0.6)], fill=(255, 245, 225), width=1)
    return m

def ironRain(sc, streaks, fallDeg=62):
    # (1.36.0, the owner's ask) a rain of iron: drop capsules falling together at one angle, each a white-hot head and a
    # long trail of fire behind it (head x, y, trail length, size)
    fall = math.radians(fallDeg); dxF, dyF = -math.cos(fall), math.sin(fall)
    for hx, hy, ln, sz in streaks:
        tx, ty = hx - dxF * ln, hy - dyF * ln; px, py = -dyF, dxF
        trail = []
        for k in range(11):
            t = k / 10; wdt = 6 * sz * (1 - t) ** 1.4 + 0.5
            trail.append((hx + (tx - hx) * t + px * wdt, hy + (ty - hy) * t + py * wdt))
        for k in range(10, -1, -1):
            t = k / 10; wdt = 6 * sz * (1 - t) ** 1.4 + 0.5
            trail.append((hx + (tx - hx) * t - px * wdt, hy + (ty - hy) * t - py * wdt))
        sc.g.polygon(trail, fill=dim(ORANGE, 0.55))
        for k in range(8):
            t0, t1 = k / 8, (k + 1) / 8
            col = mix(WHITE, mix(ORANGE, RED, k / 7), min(1, k / 2.5))
            sc.d.line([(hx + (tx - hx) * t0 * 0.9, hy + (ty - hy) * t0 * 0.9), (hx + (tx - hx) * t1 * 0.9, hy + (ty - hy) * t1 * 0.9)],
                      fill=dim(col, 1 - 0.85 * t0), width=max(1, int(3 * sz * (1 - t0))))
        sc.h.ellipse([hx - 40 * sz, hy - 40 * sz, hx + 40 * sz, hy + 40 * sz], fill=(120, 50, 18))
        sc.g.ellipse([hx - 6 * sz, hy - 6 * sz, hx + 6 * sz, hy + 6 * sz], fill=(255, 220, 170))
        sc.d.ellipse([hx - 3 * sz, hy - 3 * sz, hx + 3 * sz, hy + 3 * sz], fill=(255, 255, 255))

def swordBehindTitle(sc, sign, alpha, letters, cx, cy, length, angleDeg):
    # (1.36.0, the owner's choice: option A) the sickle sword on a diagonal behind the title: metal in the title's
    # gradient, darker than the letters, an even bright rim; the letters (and a thin gap round them) over it; a glint
    # at its point. Returns the title's sign and alpha with the sword in them.
    sw = khopesh(sc, cx, cy, length, angleDeg=angleDeg, mirror=True, shapes=True)
    gx, gy = sw['tip']
    sc.h.ellipse([gx - 60, gy - 60, gx + 60, gy + 60], fill=(140, 70, 24)); sc.g.ellipse([gx - 5, gy - 5, gx + 5, gy + 5], fill=(255, 230, 190))
    for ang, ln in ((0, 32), (90, 32), (45, 12), (135, 12)):
        dx, dy = math.cos(math.radians(ang)) * ln, math.sin(math.radians(ang)) * ln
        sc.g.line([(gx - dx, gy - dy), (gx + dx, gy + dy)], fill=(255, 200, 140), width=2)
    m = np.asarray(ImageChops.lighter(sw['blade'], sw['handle']), np.float32) / 255
    cuts = np.asarray(sw['cuts'], np.float32) / 255 * m
    ys, xs = np.nonzero(letters > 0.5); grad = gradient(xs.min(), xs.max())
    pts = sw['bladePath'] + sw['handlePath']; SS = 4
    X0, Y0 = int(min(p[0] for p in pts)) - 30, int(min(p[1] for p in pts)) - 30
    X1, Y1 = int(max(p[0] for p in pts)) + 30, int(max(p[1] for p in pts)) + 30
    U4 = Image.new('L', ((X1 - X0) * SS, (Y1 - Y0) * SS)); ud = ImageDraw.Draw(U4)
    for poly in (sw['bladePath'], sw['handlePath']): ud.polygon([((x - X0) * SS, (y - Y0) * SS) for x, y in poly], fill=255)
    def band(size): return ImageChops.subtract(U4.filter(ImageFilter.MaxFilter(size)), U4.filter(ImageFilter.MinFilter(size)))
    def place(img):
        out = np.zeros((H, W), np.float32); small = np.asarray(img.resize((X1 - X0, Y1 - Y0), Image.LANCZOS), np.float32) / 255
        y0c, y1c, x0c, x1c = max(0, Y0), min(H, Y1), max(0, X0), min(W, X1)
        out[y0c:y1c, x0c:x1c] = small[y0c - Y0:y1c - Y0, x0c - X0:x1c - X0]; return out
    rim, core = place(band(13)), place(band(5))
    lines = ((np.arange(H) % 4) < 3).astype(np.float32)[:, None]
    white = np.array(WHITE, np.float32)[None, None, :]
    body = grad * (m * 0.62 * (0.85 + 0.15 * lines))[..., None] * (1 - cuts * 0.6)[..., None]
    lit = grad * np.clip(rim * 1.1, 0, 1)[..., None]
    s2 = np.maximum(body, lit); s2 = 255 - (255 - s2) * (255 - white * (core * 0.5)[..., None]) / 255
    glowSrc = Image.fromarray(np.clip(grad * np.clip(m + rim, 0, 1)[..., None], 0, 255).astype(np.uint8))
    g1 = np.asarray(glowSrc.filter(ImageFilter.GaussianBlur(22)), np.float32); g2 = np.asarray(glowSrc.filter(ImageFilter.GaussianBlur(7)), np.float32)
    s2 = np.clip(s2 + (g1 + g2) * 0.35 * (1 - m[..., None]), 0, 255)
    mm = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8))
    a2 = np.clip(np.maximum(m, np.asarray(mm.filter(ImageFilter.GaussianBlur(30)), np.float32) / 255 * 3), 0, 1)
    tm = Image.fromarray((np.clip(letters, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.5))
    lt = (np.asarray(tm, np.float32) / 255)[..., None]
    sign = sign * lt + np.maximum(sign, s2) * (1 - lt)
    # the scene darkened under the sword so no stars show through it
    art = np.asarray(sc.art, np.float32) * (1 - np.clip(m * 1.2, 0, 1)[..., None] * (1 - lt))
    sc.art.paste(Image.fromarray(np.clip(art, 0, 255).astype(np.uint8)))
    return sign, np.maximum(alpha, a2)

def slingblade():
    # Deep in a mine: a great curved blade standing in the forge's light, hammered steel glowing at its edge;
    # behind it a pyramid of rank (tiers, triangular cells, plain marks, a radiant capstone; the owner's ask, in place
    # of the headframe's wheel), Mars rising behind it in a starry sky, wolves on the ridge, sparks
    # flying. Heavy industrial letters.
    sc = Scene(); r = random.Random(76); hz = 1000
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=mix((6, 1, 2), (60, 12, 6), (y / H) ** 2))
    for y in range(hz): sc.d.line([(0, y), (W, y)], fill=mix((3, 1, 4), (30, 7, 8), (y / hz) ** 2.2))   # space
    # (1.36.0, the owner's design, as the faceplate's) Mars low on the left, partly behind the pyramid; the sword behind
    # the title on a diagonal; a rain of iron falling over Mars and the pyramid
    mcx, mcy, mr = 330, 560, 200
    def open_sky(x, y):                                # not on Mars, the pyramid, the pistons or the ground
        if (x - mcx) ** 2 + (y - mcy) ** 2 < (mr + 6) ** 2: return False
        if y < 270 and 120 < x < 990: return False      # the title's band
        if y > 330 + (hz - 330) * abs(x - W // 2) / 400 - 10 and y > 300: return False
        return y < hz - 30
    sr = random.Random(77)
    for _ in range(900):
        x, y, b_ = sr.randint(0, W), sr.randint(0, hz), sr.random()
        if not open_sky(x, y): continue
        c = mix((0, 0, 0), mix(WHITE, hue(x / W), 0.4), 0.25 + 0.75 * b_ * b_); sc.d.point((x, y), fill=c)
        if b_ > 0.9: sc.d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=c)
    for _ in range(40):                                # a few bright stars with a glint
        x, y = sr.randint(20, W - 20), sr.randint(20, hz - 200)
        if not open_sky(x, y): continue
        c = mix(WHITE, hue(sr.random()), 0.3)
        sc.d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=c); sc.g.ellipse([x - 3, y - 3, x + 3, y + 3], fill=c)
        sc.d.line([(x - 6, y), (x + 6, y)], fill=dim(c, 0.5)); sc.d.line([(x, y - 6), (x, y + 6)], fill=dim(c, 0.5))
    if globals().get('WIDE_CROP'): mcx = -5000          # the faceplate's picture draws its own Mars
    # Mars, behind the pyramid and the title: lit from the upper left, darker markings, a polar cap, a thin atmosphere
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = (xx - mcx) / mr, (yy - mcy) / mr; rr = u * u + v * v; inside = rr < 1
    nz = np.sqrt(np.clip(1 - rr, 0, 1)); lit = np.clip(-0.45 * u - 0.25 * v + 0.86 * nz, 0, 1) ** 0.7
    mk = np.zeros_like(u)
    for k in range(9):                                 # surface markings: soft dark patches
        cu, cv, sz = r.uniform(-0.8, 0.8), r.uniform(-0.6, 0.7), r.uniform(0.12, 0.35)
        mk += np.exp(-(((u - cu) ** 2) / (sz * sz * 1.8) + ((v - cv) ** 2) / (sz * sz * 0.5))) * r.uniform(0.45, 0.8)
    mk += 0.12 * np.sin(u * 13 + 2.1) * np.sin(v * 9 + 0.7)
    cap = np.exp(-((u + 0.12) ** 2 / 0.08 + (v + 0.93) ** 2 / 0.005))
    mk = np.clip(mk, 0, 1.2)
    base = np.stack([245 - 120 * mk, 95 - 55 * mk, 52 - 32 * mk], -1)
    base = base * (1 - cap[..., None]) + np.array([235, 200, 190], np.float32) * cap[..., None]
    col = base * (0.06 + 0.94 * lit[..., None])
    art = np.asarray(sc.art, np.float32).copy(); art[inside] = np.clip(col[inside], 0, 255)
    sc.art.paste(Image.fromarray(art.astype(np.uint8)))
    sc.h.ellipse([mcx - mr - 40, mcy - mr - 40, mcx + mr + 40, mcy + mr + 40], fill=(110, 30, 14))
    sc.tube([(mcx + mr * math.cos(t), mcy + mr * math.sin(t)) for t in np.linspace(2.3, 5.0, 60)], dim(ORANGE, 0.45), 1, 8)   # the lit edge's atmosphere
    wx, wy = W // 2, 520
    if not globals().get('WIDE_CROP'):
        ironRain(sc, [(760, 330, 260, 1.0), (930, 480, 330, 1.3), (405, 470, 230, 0.9), (1040, 300, 200, 0.7),
                      (620, 620, 300, 1.2), (290, 640, 210, 0.8), (870, 700, 260, 1.0), (1080, 620, 240, 0.8)])
    # behind the blade, a pyramid of rank of our own: tiers from a narrow top to a broad base, the upper tiers cut into
    # triangular cells (the owner took their marks out: line work only), the apex glowing at the apex (not the books' own
    # sigils or winged emblem)
    ax, ay, bl, br_ = wx, 330, 150, 950                # apex, base corners at the horizon
    def edgeX(y, side): return ax + side * (ax - bl) * (y - ay) / (hz - ay)
    pyr = [(ax, ay), (br_, hz), (bl, hz)]
    sc.d.polygon(pyr, fill=(16, 4, 4)); sc.g.polygon(pyr, fill=(0, 0, 0))   # (1.36.0) the rain behind it hidden
    sc.tube(pyr, dim(ORANGE, 0.85), 3, 10, closed=True)
    sc.h.polygon(pyr, fill=(40, 10, 6))
    rows = [ay, 470, 600, 720, 860, hz]
    for y in rows[1:-1]: sc.tube([(edgeX(y, -1), y), (edgeX(y, 1), y)], dim(ORANGE, 0.75), 2, 7)
    for row, cells in ((0, 3), (1, 5)):                # the upper tiers in triangles, pointing up and down in turn
        y0, y1 = rows[row], rows[row + 1]
        if row == 0: y0 = rows[0] + 0                  # the first row starts at the apex's capstone line
        xl0, xr0, xl1, xr1 = edgeX(y0, -1), edgeX(y0, 1), edgeX(y1, -1), edgeX(y1, 1)
        n = (cells + 1) // 2
        tops = [xl0 + (xr0 - xl0) * k / max(1, n - 1) for k in range(n)] if n > 1 else [ax]
        bots = [xl1 + (xr1 - xl1) * k / n for k in range(n + 1)]
        for k in range(n):
            sc.tube([(bots[k], y1), (tops[k] if n > 1 else ax, y0), (bots[k + 1], y1)], dim(ORANGE, 0.6), 1, 5)
    for k in range(3):                                 # the lower tier in three cells
        xl, xr = edgeX(rows[4], -1), edgeX(rows[4], 1)
        x0 = xl + (xr - xl) * k / 3; x1 = xl + (xr - xl) * (k + 1) / 3
        if k: sc.tube([(x0 + 30, rows[3]), (x0 - 30, rows[4])], dim(ORANGE, 0.6), 1, 5)
    sc.g.ellipse([ax - 10, ay - 10, ax + 10, ay + 10], fill=(255, 200, 140)); sc.h.ellipse([ax - 120, ay - 120, ax + 120, ay + 120], fill=(120, 50, 20))   # the apex glowing
    for y in range(hz, H): sc.d.line([(0, y), (W, y)], fill=mix((50, 10, 4), (6, 1, 1), (y - hz) / (H - hz)))
    sc.tube([(0, hz), (W, hz)], dim(ORANGE, 0.6), 2, 8)
    sc.h.ellipse([wx - 260, hz - 120, wx + 260, hz + 120], fill=(170, 60, 20))          # the forge's light at its foot
    def wolf(x, y, k, d, howl=False):                  # a wolf in silhouette on the ridge, rimmed by the glow
        P = lambda pts: [(x + d * u * k, y + v * k) for u, v in pts]
        body = [(-40, 0), (-38, -20), (-30, -34), (0, -38), (24, -36), (34, -44)]
        body += [(40, -70), (46, -66), (48, -78), (54, -66), (70, -58), (54, -52)] if howl else [(40, -56), (46, -62), (50, -54), (70, -50), (70, -44), (50, -40)]
        body += [(40, -30), (36, -18), (38, 0), (32, 0), (30, -16), (-14, -18), (-20, 0), (-26, 0), (-28, -16), (-36, -12), (-56, -20), (-58, -16), (-40, -6)]
        q = P(body); sc.h.ellipse([x - 70 * k, y - 90 * k, x + 70 * k, y + 10 * k], fill=(110, 14, 34))
        wm = Image.new('L', (W, H)); ImageDraw.Draw(wm).polygon(q, fill=255); sc.glow.paste((0, 0, 0), (0, 0), wm)
        sc.d.polygon(q, fill=(0, 0, 0)); sc.g.line(q + [q[0]], fill=(255, 40, 80), width=3); sc.d.line(q + [q[0]], fill=(255, 90, 120), width=1)
    for x, kk, d, howl in ((205, 2.3, 1, True), (330, 1.3, 1, False), (790, 1.4, -1, False), (895, 1.8, -1, True)):
        sc.d.polygon([(x - 60 * kk, hz), (x - 30 * kk, hz - 16 * kk), (x + 40 * kk, hz - 18 * kk), (x + 70 * kk, hz)], fill=(6, 1, 1))   # a rock under each
        wolf(x, hz - 14 * kk, kk, d, howl)
    s, a, sh = title('SLINGBLADE', 'Anton-Regular.ttf', 150, 90, 'metal', spacing=8)
    if not globals().get('WIDE_CROP'):                 # the faceplate's picture draws its own
        s, a = swordBehindTitle(sc, s, a, globals()['LAST_TITLE_MASK'], 575, 215, 620, 24)
    compose(26, sc.render(), s, a, sh, 'slingblade', 'SB')

def paradox():
    # A dark forest of tall pines, a cave mouth in the rock at its heart with a ring of light inside where time
    # turns back on itself; a power station's cooling tower breathing steam above the trees. All of it doubled in a
    # still lake, as the past is in the present.
    sc = Scene(); r = random.Random(77); hz = 820
    sc.sky(hz, low=(50, 6, 24), high=(3, 0, 3), power=2.0)
    tx = 345                                           # the cooling tower set back, left of centre, behind the rock
    th = 690; left, right = [], []
    for i in range(21):                                # a cooling tower's curved waist
        t = i / 20; y = hz - th * t; w = (62 + 58 * ((t - 0.72) / 0.72) ** 2) * 1.05
        left.append((tx - w, y)); right.append((tx + w, y))
    sc.d.polygon(left + list(reversed(right)), fill=(12, 2, 6))
    sc.tube(left, dim(ORANGE, 0.42), 1, 5); sc.tube(right, dim(ORANGE, 0.42), 1, 5); sc.tube([left[-1], right[-1]], dim(ORANGE, 0.5), 1, 5)
    for i in (4, 8, 12, 16): sc.tube([left[i], right[i]], dim(RED, 0.25), 1, 3)
    sc.h.ellipse([tx - 70, hz - th - 24, tx + 70, hz - th + 24], fill=(60, 20, 20))
    for k in range(7): sc.tube(circle(tx + 20 + k * 24, hz - th - 30 - k * 22, 60 + k * 16, 30, 0.5)[2:24], dim(PINK, 0.3 - 0.035 * k), 1, 5)
    rock = [(250, hz), (300, hz - 230), (420, hz - 330), (560, hz - 360), (700, hz - 300), (800, hz - 180), (850, hz)]
    sc.d.polygon(rock, fill=(12, 2, 6)); sc.g.polygon(rock, fill=(0, 0, 0)); sc.h.polygon(rock, fill=(0, 0, 0))   # the tower stands behind it
    sc.tube(rock, dim(RED, 0.6), 1, 6)
    cave = [(440, hz), (452, hz - 190), (550, hz - 290), (648, hz - 190), (660, hz)]
    sc.d.polygon(cave, fill=(0, 0, 0)); sc.tube(cave, dim(ORANGE, 0.7), 2, 7)
    sc.h.ellipse([430, hz - 300, 670, hz - 10], fill=(160, 54, 40))
    for k, rad in enumerate((96, 72, 48)): sc.tube(circle(550, hz - 135, rad, 56), hue(k / 2), 2, 10)
    sc.g.ellipse([536, hz - 149, 564, hz - 121], fill=WHITE)
    for k in range(26):                                # pines: trunks and stacked boughs, nearer ones taller
        x = r.randint(-20, W + 20)
        if 230 < x < 870 and r.random() < 0.8: continue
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


# --------------------------------------------------------------------------------------------------------------- batch 4
def figure(sc, fx, fy, k=1.0, left=PINK, right=ORANGE):
    P = lambda pts: [(fx + x * k, fy + y * k) for x, y in pts]
    sc.d.polygon(P([(-12, 0), (-16, -60), (-10, -92), (10, -92), (16, -60), (12, 0)]), fill=(0, 0, 0))
    sc.d.ellipse([fx - 10 * k, fy - 114 * k, fx + 10 * k, fy - 92 * k], fill=(0, 0, 0))
    sc.tube(P([(-12, 0), (-16, -60), (-10, -92)]), left, 1, 4); sc.tube(P([(12, 0), (16, -60), (10, -92)]), right, 1, 4)
    sc.tube([(fx + 10 * k * math.cos(t / 8), fy + (-103 + 11 * math.sin(t / 8)) * k) for t in range(51)], left, 1, 4)

def atomicage():
    # The bright 1950s future: a space-age diner with a boomerang roof and a starburst sign, a needle tower crowned
    # by an atom, a flying saucer gliding over, a rocket on the horizon, sparkles in the sky.
    sc = Scene(); r = random.Random(81); hz = 900
    sc.sky(hz, low=(110, 24, 40), high=(10, 2, 8), power=1.6); sc.stars(160, hz - 200, seed=8)
    for _ in range(14):                                # starbursts
        x, y, L = r.randint(80, W - 80), r.randint(260, 700), r.randint(10, 26)
        for k in range(8): a = k * math.pi / 4; sc.g.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=dim(hue(r.random()), 0.8), width=2)
    tx = 760                                           # the needle tower and its atom
    sc.tube([(tx - 40, hz), (tx - 8, hz - 480), (tx + 8, hz - 480), (tx + 40, hz)], dim(ORANGE, 0.8), 2, 7)
    sc.tube([(tx - 70, hz - 300), (tx + 70, hz - 300), (tx + 50, hz - 330), (tx - 50, hz - 330)], ORANGE, 2, 7, closed=True)
    ax, ay = tx, hz - 560
    for k in range(3):
        a0 = k * math.pi / 3
        sc.tube([(ax + 90 * math.cos(t) * math.cos(a0) - 30 * math.sin(t) * math.sin(a0), ay + 90 * math.cos(t) * math.sin(a0) + 30 * math.sin(t) * math.cos(a0)) for t in [i / 40 * 2 * math.pi for i in range(41)]], hue(k / 2), 2, 8)
    sc.g.ellipse([ax - 14, ay - 14, ax + 14, ay + 14], fill=(255, 220, 200))
    dx0, dx1, dy = 120, 620, hz                       # the diner: glass front, a boomerang roof, a starburst sign
    roof = [(dx0 - 40, dy - 250), (dx0 + 260, dy - 200), (dx1 + 40, dy - 300)]
    sc.d.polygon([(dx0, dy), (dx0, dy - 230), (dx0 + 260, dy - 190), (dx1, dy - 270), (dx1, dy)], fill=(12, 2, 8))
    sc.tube(roof, PINK, 3, 10)
    for k in range(8):
        x = dx0 + 20 + k * 60; sc.tube([(x, dy), (x, dy - 160 + 10 * math.sin(k))], dim(ORANGE, 0.45), 1, 4)
        if r.random() < 0.6: sc.d.rectangle([x + 8, dy - 120, x + 50, dy - 60], fill=dim(ORANGE, 0.35))
    sc.tube([(dx0, dy - 170), (dx1, dy - 170)], dim(RED, 0.7), 1, 5)
    sx, sy = dx0 + 120, dy - 390                       # the sign on its pole
    sc.tube([(sx, dy - 230), (sx, sy + 40)], dim(RED, 0.8), 2, 6)
    for k in range(12):
        a = k * math.pi / 6; L = 70 if k % 2 == 0 else 40
        sc.tube([(sx, sy), (sx + L * math.cos(a), sy + L * math.sin(a))], hue(k / 11), 2, 7)
    sc.g.ellipse([sx - 18, sy - 18, sx + 18, sy + 18], fill=(255, 210, 180))
    ux, uy = 470, 420                                  # the flying saucer
    sc.d.ellipse([ux - 150, uy - 26, ux + 150, uy + 26], fill=(14, 2, 8)); sc.tube(circle(ux, uy, 150, 60, 0.17), mix(PINK, WHITE, 0.3), 2, 9)
    sc.tube([(ux - 60, uy - 16), (ux - 40, uy - 60), (ux + 40, uy - 60), (ux + 60, uy - 16)], dim(PINK, 0.8), 2, 7)
    for k in range(7): x = ux - 120 + k * 40; sc.g.ellipse([x - 6, uy - 4, x + 6, uy + 8], fill=hue(k / 6))
    sc.h.polygon([(ux - 50, uy + 26), (ux + 50, uy + 26), (ux + 140, uy + 260), (ux - 140, uy + 260)], fill=(70, 30, 30))
    rx = 960                                           # a rocket on the horizon
    sc.tube([(rx, hz - 260), (rx - 22, hz - 190), (rx - 22, hz - 60), (rx + 22, hz - 60), (rx + 22, hz - 190), (rx, hz - 260)], ORANGE, 2, 7)
    sc.tube([(rx - 22, hz - 100), (rx - 50, hz - 30), (rx - 22, hz - 60)], dim(RED, 0.8), 1, 5); sc.tube([(rx + 22, hz - 100), (rx + 50, hz - 30), (rx + 22, hz - 60)], dim(RED, 0.8), 1, 5)
    sc.floor(hz, rows=18, spread=150)
    s, a, sh = title('ATOMIC AGE', 'Righteous-Regular.ttf', 120, 105, 'stripe', spacing=8)
    compose(29, sc.render(), s, a, sh, 'atomicage', 'AA')

def hyperdrive():
    # The jump to light speed as a trance drop: stars streaking out from a point of light, rings of a tunnel rushing
    # past, the grid falling away below.
    sc = Scene(); r = random.Random(82); cx, cy = W // 2, 620
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=(6, 0, 6))
    sc.h.ellipse([cx - 180, cy - 180, cx + 180, cy + 180], fill=(180, 70, 80))
    sc.g.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=(255, 230, 220))
    for _ in range(520):                               # star streaks
        a = r.uniform(0, 2 * math.pi); d0 = r.uniform(40, 420); L = d0 * r.uniform(0.15, 0.6)
        x0, y0 = cx + d0 * math.cos(a), cy + d0 * math.sin(a); x1, y1 = cx + (d0 + L) * math.cos(a), cy + (d0 + L) * math.sin(a)
        c = dim(mix(hue(r.random()), WHITE, r.uniform(0, 0.5)), r.uniform(0.3, 1))
        (sc.g if r.random() < 0.25 else sc.d).line([(x0, y0), (x1, y1)], fill=c, width=1 if d0 < 200 else 2)
    for k in range(9):                                 # tunnel rings, nearer ones wider and brighter
        t = (k + 1) / 9; rad = 60 + 620 * t ** 2.2
        sc.tube(circle(cx, cy, rad, 80, 0.62), dim(hue(t), 0.15 + 0.55 * t), 1 + int(2 * t), 4 + int(6 * t))
    for k in range(12):                                # the ship's frame round the view: struts to the corners
        a = k / 12 * 2 * math.pi
    sc.tube([(0, 1050), (300, 900), (800, 900), (W, 1050)], dim(PINK, 0.7), 2, 8)
    sc.d.polygon([(0, 1050), (300, 900), (800, 900), (W, 1050), (W, H), (0, H)], fill=(8, 1, 6))
    for k in range(1, 8): t = k / 8; sc.tube([(300 + 500 * t, 900), (W * t * 1.0, H)], dim(RED, 0.35), 1, 4)
    for k in range(1, 5): y = 900 + k * 70; sc.tube([(300 - k * 70, y), (800 + k * 70, y)], dim(RED, 0.35), 1, 4)
    s, a, sh = title('HYPERDRIVE', 'RussoOne-Regular.ttf', 124, 110, 'tube', spacing=6)
    compose(30, sc.render(), s, a, sh, 'hyperdrive', 'HD')

def epic88():
    # A grand piano alone on a dark stage under one spotlight, its lid raised, eighty-eight keys glowing, light
    # rising off the strings into the dark.
    sc = Scene(); r = random.Random(83); hz = 960
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=mix((4, 0, 4), (40, 8, 18), (y / H) ** 2))
    sc.h.polygon([(470, 120), (630, 120), (960, hz + 40), (120, hz + 40)], fill=(90, 30, 40))   # the spotlight
    sc.h.ellipse([120, hz - 40, 960, hz + 120], fill=(110, 40, 40))
    # a concert grand side-on: the case with its curved tail, the lid raised on its prop, the keyboard at the left,
    # three legs, the lyre and pedals; light rising off the strings under the lid
    case = [(220, 760)]
    for i in range(1, 25):
        t = i / 24; x = 220 + 640 * t; y = 760 - 10 * t
        case.append((x, y))
    case += [(900, 760), (900, 830), (220, 830)]
    sc.d.polygon(case, fill=(14, 2, 8)); sc.tube(case, mix(PINK, WHITE, 0.25), 2, 9, closed=True)
    tail = [(860, 750), (895, 755), (905, 790), (900, 830)]
    sc.tube(tail, mix(PINK, WHITE, 0.25), 2, 8)
    lid = [(300, 752), (880, 748), (760, 470)]
    sc.d.polygon(lid, fill=(18, 3, 10)); sc.tube(lid, dim(ORANGE, 0.85), 2, 9, closed=True)
    sc.tube([(650, 750), (720, 520)], dim(ORANGE, 0.6), 1, 5)                                             # the prop
    for k in range(9):                                 # light rising off the strings
        x = 360 + k * 55; sc.h.line([(x, 745), (x + 40, 470 + 20 * k)], fill=dim(hue(k / 8), 0.35), width=6)
        sc.tube([(x, 752), (x + 50, 752)], dim(hue(k / 8), 0.5), 1, 3)
    kb = [(160, 780), (220, 780), (220, 830), (160, 830)]                                               # the keyboard's end and keys
    sc.d.polygon(kb, fill=(30, 8, 14)); sc.tube(kb, mix(PINK, WHITE, 0.4), 2, 7, closed=True)
    for i in range(10): sc.d.line([(164 + i * 6, 784), (164 + i * 6, 806)], fill=dim(hue(i / 9), 0.9), width=2)
    sc.tube([(150, 772), (230, 772)], dim(PINK, 0.7), 1, 5)
    for lx in (250, 560, 860):                         # legs
        sc.tube([(lx, 830), (lx - 6, 960), (lx + 14, 960), (lx + 20, 830)], dim(ORANGE, 0.7), 1, 5)
    sc.tube([(420, 830), (430, 930), (470, 930), (480, 830)], dim(ORANGE, 0.55), 1, 4)                 # the lyre
    for k in range(3): sc.tube([(434 + k * 12, 940), (440 + k * 12, 950)], dim(ORANGE, 0.7), 1, 3)
    # a bench
    sc.tube([(40, 860), (140, 860)], dim(PINK, 0.6), 2, 6); sc.tube([(50, 860), (50, 960)], dim(PINK, 0.4), 1, 4); sc.tube([(130, 860), (130, 960)], dim(PINK, 0.4), 1, 4)
    for _ in range(80):                                # dust in the beam
        x, y = r.randint(300, 800), r.randint(150, 900); sc.t.point((x, y), fill=dim(WHITE, r.uniform(0.2, 0.6)))
    sc.tube([(0, hz + 40), (W, hz + 40)], dim(RED, 0.5), 1, 5)
    s, a, sh = title('EPIC 88', 'AbrilFatface-Regular.ttf', 150, 100, 'carved', spacing=10)
    compose(31, sc.render(), s, a, sh, 'epic88', 'EP')

def maestro():
    # The conductor seen from behind on the podium, baton raised, the orchestra fanned out in arcs of music stands
    # and bows before him, the hall's lights rising.
    sc = Scene(); r = random.Random(84); cx, cy = W // 2, 760
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=mix((4, 0, 4), (50, 10, 22), (y / H) ** 1.5))
    for k in range(12):                                # the hall's lights fanning up
        a = math.pi * (1.1 + 0.8 * k / 11); sc.h.line([(cx, 900), (cx + 900 * math.cos(a), 900 + 900 * math.sin(a))], fill=dim(hue(k / 11), 0.35), width=10)
    for row in range(5):                               # arcs of players: stands and bows
        rad = 180 + row * 85; n = 9 + row * 3
        sc.tube(circle(cx, cy + 40, rad, 80, 0.42)[40:81], dim(hue(row / 4), 0.35), 1, 4)
        for i in range(n):
            a = math.pi * (1.05 + 0.9 * i / (n - 1)); x = cx + rad * math.cos(a); y = cy + 40 + rad * 0.42 * math.sin(a)
            sc.tube([(x - 8, y - 10), (x + 8, y - 14)], dim(ORANGE, 0.5), 1, 3)          # a stand
            sc.tube([(x, y), (x, y + 14)], dim(ORANGE, 0.35), 1, 3)
            if row < 3 and r.random() < 0.6: sc.tube([(x - 14, y + 4), (x + 16, y - 16)], dim(PINK, 0.55), 1, 3)   # a bow
    fx, fy = cx, 1180                                  # the conductor from behind on the podium, both arms up, the baton
    sc.d.rectangle([fx - 120, fy, fx + 120, H], fill=(10, 2, 6)); sc.tube([(fx - 120, fy), (fx + 120, fy)], ORANGE, 2, 8)
    coat = [(fx - 60, fy), (fx - 70, fy - 160), (fx - 50, fy - 250), (fx + 50, fy - 250), (fx + 70, fy - 160), (fx + 60, fy)]
    sc.d.polygon(coat, fill=(0, 0, 0)); sc.d.ellipse([fx - 30, fy - 312, fx + 30, fy - 250], fill=(0, 0, 0))
    sc.d.line([(fx - 50, fy - 240), (fx - 130, fy - 330), (fx - 170, fy - 420)], fill=(0, 0, 0), width=22)
    sc.d.line([(fx + 50, fy - 240), (fx + 120, fy - 340), (fx + 150, fy - 430)], fill=(0, 0, 0), width=22)
    sc.tube([(fx - 60, fy), (fx - 70, fy - 160), (fx - 50, fy - 240), (fx - 130, fy - 330), (fx - 170, fy - 420)], PINK, 1, 6)
    sc.tube([(fx + 60, fy), (fx + 70, fy - 160), (fx + 50, fy - 240), (fx + 120, fy - 340), (fx + 150, fy - 430)], ORANGE, 1, 6)
    sc.tube(circle(fx, fy - 281, 31, 40), mix(PINK, WHITE, 0.3), 1, 5)
    sc.tube([(fx + 150, fy - 430), (fx + 230, fy - 540)], (255, 236, 228), 2, 10)        # the baton
    sc.g.ellipse([fx + 222, fy - 552, fx + 240, fy - 534], fill=WHITE)
    s, a, sh = title('MAESTRO', 'CinzelDecorative-Bold.ttf', 128, 100, 'carved', spacing=12)
    compose(32, sc.render(), s, a, sh, 'maestro', 'MA')

def hextech():
    # Where two cities meet: a glowing hexagonal crystal held in a brass machine of gears, gilded spires above and
    # chimneys breathing chemical smog below.
    sc = Scene(); r = random.Random(85); cx, cy = W // 2, 560
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=mix((10, 2, 8), (40, 10, 14), (y / H) ** 1.2))
    for k in range(9):                                 # the spires above
        x = 60 + k * 125; h = r.randint(260, 460)
        sc.tube([(x - 30, 520), (x - 12, 520 - h), (x, 500 - h - 40), (x + 12, 520 - h), (x + 30, 520)], dim(ORANGE, 0.45), 1, 5)
    for k in range(10):                                # the chimneys below and their smog
        x = 40 + k * 115; h = r.randint(140, 300); sc.d.rectangle([x - 18, H - h, x + 18, H], fill=(8, 2, 6))
        sc.tube([(x - 18, H), (x - 18, H - h), (x + 18, H - h), (x + 18, H)], dim(RED, 0.4), 1, 4)
        for j in range(3): sc.h.ellipse([x - 40 - j * 30, H - h - 60 - j * 50, x + 40 + j * 40, H - h - 10 - j * 40], fill=dim(hue(0.2 + 0.2 * j), 0.18))
    def gear(gx, gy, rad, teeth, col):
        pts = []
        for i in range(teeth * 4 + 1):
            a = i / (teeth * 4) * 2 * math.pi; rr = rad + (14 if (i % 4) in (1, 2) else 0)
            pts.append((gx + rr * math.cos(a), gy + rr * math.sin(a)))
        sc.d.polygon(pts, fill=(16, 5, 4)); sc.tube(pts, col, 2, 7); sc.tube(circle(gx, gy, rad * 0.35, 30), dim(col, 0.7), 1, 4)
    gear(cx - 230, cy + 120, 110, 12, dim(ORANGE, 0.75)); gear(cx + 240, cy + 100, 130, 14, dim(ORANGE, 0.75)); gear(cx + 30, cy + 300, 90, 10, dim(RED, 0.8))
    sc.tube(circle(cx, cy, 200, 80), dim(ORANGE, 0.9), 3, 10)                            # the brass ring holding it
    for k in range(6): a = k * math.pi / 3 + math.pi / 6; sc.tube([(cx + 150 * math.cos(a), cy + 150 * math.sin(a)), (cx + 200 * math.cos(a), cy + 200 * math.sin(a))], ORANGE, 2, 7)
    sc.h.ellipse([cx - 220, cy - 220, cx + 220, cy + 220], fill=(160, 50, 80))
    hexa = lambda rad: [(cx + rad * math.cos(k * math.pi / 3 + math.pi / 6), cy + rad * math.sin(k * math.pi / 3 + math.pi / 6)) for k in range(7)]
    sc.d.polygon(hexa(130), fill=(60, 10, 30)); sc.tube(hexa(130), mix(PINK, WHITE, 0.4), 3, 12)
    sc.tube(hexa(90), PINK, 2, 9); sc.tube(hexa(50), mix(PINK, WHITE, 0.6), 2, 8)
    for k in range(6): sc.tube([(cx, cy), hexa(130)[k]], dim(PINK, 0.6), 1, 4)
    sc.g.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(255, 220, 230))
    for _ in range(40):                                # arcs of energy off the crystal
        a = r.uniform(0, 2 * math.pi); pts = bolt(r, cx + 130 * math.cos(a), cy + 130 * math.sin(a), cx + 200 * math.cos(a + 0.2), cy + 200 * math.sin(a + 0.2), 4, 10)
        if r.random() < 0.4: sc.g.line(pts, fill=dim(PINK, 0.8), width=2)
    s, a, sh = title('HEXTECH', 'Rajdhani-SemiBold.ttf', 150, 100, 'tube', spacing=18)
    compose(33, sc.render(), s, a, sh, 'hextech', 'HX')

def stolensky():
    # A perfect suburb under a false sky: rows of houses with picket fences, a painted sky of panels on a vast
    # ceiling, one panel fallen out showing the dark rock beyond, the mountain's walls closing round it.
    sc = Scene(); r = random.Random(86); hz = 880
    # the ceiling: a dome of sky panels in perspective, painted clouds on them
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=(4, 0, 4))
    for row in range(8):                               # row 0 the far edge (low, narrow), row 7 overhead (high, wide)
        t0, t1 = row / 8, (row + 1) / 8
        y0, y1 = 760 - 560 * t0 ** 1.4, 760 - 560 * t1 ** 1.4
        cols = 6 + row
        for c in range(cols):
            f0, f1 = c / cols, (c + 1) / cols; w0 = 300 + 520 * t0 ** 1.4; w1 = 300 + 520 * t1 ** 1.4
            p = [(W / 2 - w0 + 2 * w0 * f0, y0), (W / 2 - w0 + 2 * w0 * f1, y0), (W / 2 - w1 + 2 * w1 * f1, y1), (W / 2 - w1 + 2 * w1 * f0, y1)]
            if row == 4 and c == 3:                    # the fallen panel: the dark rock behind
                sc.d.polygon(p, fill=(2, 0, 2)); sc.tube(p + [p[0]], RED, 2, 8)
                for k in range(5): sc.tube(bolt(r, p[0][0] + 10, p[0][1] - 5, p[2][0] - 10, p[2][1] + 5, 4, 8), dim(RED, 0.4), 1, 3)
                continue
            sc.d.polygon(p, fill=mix((130, 50, 50), (70, 20, 40), t0)); sc.tube(p + [p[0]], dim(hue(t0), 0.45), 1, 4)
    for _ in range(14):                                # painted clouds on the panels
        x, y, w = r.randint(150, 950), r.randint(230, 720), r.randint(60, 140)
        sc.tube(circle(x, y, w, 30, 0.3)[2:16], dim(WHITE, 0.4), 1, 4)
    for side in (-1, 1):                               # the mountain's rock walls
        sc.d.polygon([(W / 2 + side * 300, 760), (W / 2 + side * 820, 200), (W / 2 + side * 1200, 200), (W / 2 + side * 1200, hz), (W / 2 + side * 300, hz)], fill=(6, 1, 3))
        sc.tube([(W / 2 + side * 820, 200), (W / 2 + side * 300, 760), (W / 2 + side * 300, hz), (W / 2 + side * 900, hz - 10)], dim(RED, 0.5), 1, 5)
    sc.d.rectangle([0, 0, W, 200], fill=(4, 0, 3)); sc.tube([(W / 2 - 820, 200), (W / 2 + 820, 200)], dim(RED, 0.5), 1, 5)
    for y in range(hz, H): sc.d.line([(0, y), (W, y)], fill=mix((30, 8, 12), (8, 2, 4), (y - hz) / (H - hz)))
    for k in range(7):                                 # houses with pitched roofs and lit windows, a picket fence
        x = 130 + k * 130; w = 90; h = 70
        sc.d.polygon([(x - w / 2, hz + 60), (x - w / 2, hz + 60 - h), (x, hz - 10 - h), (x + w / 2, hz + 60 - h), (x + w / 2, hz + 60)], fill=(12, 3, 6))
        sc.tube([(x - w / 2, hz + 60), (x - w / 2, hz + 60 - h), (x, hz - 10 - h), (x + w / 2, hz + 60 - h), (x + w / 2, hz + 60)], dim(hue(k / 6), 0.8), 1, 6)
        sc.d.rectangle([x - 26, hz + 10, x - 8, hz + 30], fill=dim(ORANGE, 0.7)); sc.d.rectangle([x + 8, hz + 10, x + 26, hz + 30], fill=dim(ORANGE, 0.5))
    for k in range(60): x = 60 + k * 17; sc.tube([(x, hz + 110), (x, hz + 84), (x + 4, hz + 78), (x + 8, hz + 84), (x + 8, hz + 110)], dim(WHITE, 0.4), 1, 3)
    sc.tube([(40, hz + 96), (W - 40, hz + 96)], dim(WHITE, 0.35), 1, 3)
    figure(sc, 560, hz + 190, 1.2)
    s, a, sh = title('STOLEN SKY', 'Quicksand%5Bwght%5D.ttf', 120, 100, 'clean', spacing=20, variation=[400])
    compose(34, sc.render(), s, a, sh, 'stolensky', 'SK')

def drowneddeco():
    # A city of art deco towers under the sea: light falling through the water from far above, a great deco arch
    # with a sunburst, bubbles rising, a lone diver's lamp.
    sc = Scene(); r = random.Random(87)
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=mix((40, 10, 30), (4, 0, 6), (y / H) ** 0.8))
    for k in range(9):                                 # light falling through the water
        x = 150 + k * 110 + r.randint(-30, 30); sc.h.polygon([(x - 10, 0), (x + 10, 0), (x + 90, 1100), (x - 40, 1100)], fill=dim(hue(k / 8), 0.18))
    for k in range(6):                                 # deco towers: stepped tops, vertical lines
        x = 60 + k * 190; w = 110; h = 520 + r.randint(-80, 160)
        tower = [(x, H), (x, H - h), (x + 15, H - h), (x + 15, H - h - 50), (x + 35, H - h - 50), (x + 35, H - h - 100), (x + w - 35, H - h - 100),
                 (x + w - 35, H - h - 50), (x + w - 15, H - h - 50), (x + w - 15, H - h), (x + w, H - h), (x + w, H)]
        sc.d.polygon(tower, fill=(10, 2, 8)); sc.tube(tower, dim(hue(k / 5), 0.45), 1, 5)
        for j in range(3): sc.tube([(x + 30 + j * 25, H - h + 20), (x + 30 + j * 25, H - 60)], dim(hue(k / 5), 0.25), 1, 3)
        sc.tube([(x + w / 2, H - h - 100), (x + w / 2, H - h - 170)], dim(ORANGE, 0.6), 1, 5)
    cx, cy = W // 2, 760                               # the great arch with a sunburst
    sc.d.polygon([(cx - 220, H), (cx - 220, cy), (cx + 220, cy), (cx + 220, H)], fill=(12, 3, 8))
    sc.tube(circle(cx, cy, 220, 60)[30:61], ORANGE, 3, 10); sc.tube([(cx - 220, cy), (cx - 220, H)], ORANGE, 3, 10); sc.tube([(cx + 220, cy), (cx + 220, H)], ORANGE, 3, 10)
    sc.tube(circle(cx, cy, 180, 60)[30:61], dim(PINK, 0.8), 2, 7)
    for k in range(13):
        a = math.pi + k / 12 * math.pi; sc.tube([(cx + 40 * math.cos(a), cy + 40 * math.sin(a)), (cx + 170 * math.cos(a), cy + 170 * math.sin(a))], hue(k / 12), 2, 7)
    sc.g.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=(255, 200, 170))
    for _ in range(140):                               # bubbles rising
        x, y, rr = r.randint(80, W - 80), r.randint(150, H), r.randint(3, 12)
        sc.tube(circle(x, y, rr, 16), dim(mix(PINK, WHITE, 0.4), r.uniform(0.3, 0.8)), 1, 3)
    dx, dy = 800, 980                                  # a diver's lamp in the dark
    sc.h.polygon([(dx, dy), (dx - 260, dy + 180), (dx - 120, dy + 260)], fill=(90, 40, 30))
    sc.g.ellipse([dx - 10, dy - 10, dx + 10, dy + 10], fill=(255, 220, 190))
    s, a, sh = title('DROWNED DECO', 'PoiretOne-Regular.ttf', 108, 110, 'clean', spacing=14)
    compose(35, sc.render(), s, a, sh, 'drowneddeco', 'DD')

def neweden():
    # A cathedral front with a great rose window over a square, tall banners hanging, searchlights crossing the
    # night, ranks of figures standing in rows below.
    sc = Scene(); r = random.Random(88); hz = 960
    sc.sky(hz, low=(60, 8, 20), high=(4, 0, 4), power=1.8)
    for tx, a0 in ((95, 0.35), (1005, -0.35)):         # watchtowers at the square's edges, their searchlights crossing
        top = hz - 520
        sc.d.polygon([(tx - 40, hz), (tx - 22, top), (tx + 22, top), (tx + 40, hz)], fill=(8, 1, 4))
        sc.tube([(tx - 40, hz), (tx - 22, top), (tx + 22, top), (tx + 40, hz)], dim(RED, 0.6), 1, 5)
        for j in range(5): y = hz - j * 100; w = 40 - 18 * j / 5; sc.tube([(tx - w, y), (tx + w * 0.9, y - 100)], dim(RED, 0.3), 1, 3)
        sc.d.rectangle([tx - 50, top - 60, tx + 50, top], fill=(10, 2, 6)); sc.tube([(tx - 50, top), (tx - 50, top - 60), (tx + 50, top - 60), (tx + 50, top)], ORANGE, 2, 7)
        sc.tube([(tx - 60, top - 60), (tx, top - 100), (tx + 60, top - 60)], dim(ORANGE, 0.7), 1, 5)
        lx, ly = tx + (24 if a0 > 0 else -24), top - 30
        for a in (a0, a0 * 2.2):
            ex, ey = lx + 1100 * math.sin(a), ly - 1100 * math.cos(a) * 0.55
            sc.h.polygon([(lx, ly - 6), (lx, ly + 6), (ex + 90, ey), (ex - 90, ey)], fill=(160, 60, 60))
            sc.g.polygon([(lx, ly - 2), (lx, ly + 2), (ex + 24, ey), (ex - 24, ey)], fill=(70, 26, 26))
        sc.g.ellipse([lx - 9, ly - 9, lx + 9, ly + 9], fill=(255, 230, 210))
    cx = W // 2                                        # the cathedral front: two towers, a gable, the rose window, doors
    front = [(cx - 330, hz), (cx - 330, 380), (cx - 290, 290), (cx - 250, 380), (cx - 250, 470), (cx, 330), (cx + 250, 470), (cx + 250, 380),
             (cx + 290, 290), (cx + 330, 380), (cx + 330, hz)]
    sc.d.polygon(front, fill=(10, 2, 6)); sc.tube(front, dim(ORANGE, 0.7), 2, 8)
    rx, ry = cx, 560
    sc.tube(circle(rx, ry, 120, 60), ORANGE, 2, 9); sc.tube(circle(rx, ry, 40, 30), PINK, 2, 7)
    for k in range(12):
        a = k * math.pi / 6; sc.tube([(rx + 40 * math.cos(a), ry + 40 * math.sin(a)), (rx + 120 * math.cos(a), ry + 120 * math.sin(a))], hue(k / 11), 1, 5)
        sc.tube(circle(rx + 85 * math.cos(a + math.pi / 12), ry + 85 * math.sin(a + math.pi / 12), 14, 16), dim(hue(k / 11), 0.7), 1, 4)
    sc.h.ellipse([rx - 140, ry - 140, rx + 140, ry + 140], fill=(110, 30, 40))
    for x in (cx - 160, cx, cx + 160):                 # the doors
        sc.tube([(x - 50, hz), (x - 50, hz - 150), (x, hz - 210), (x + 50, hz - 150), (x + 50, hz)], dim(PINK, 0.7), 2, 7)
    for x in (cx - 290, cx + 290):                     # banners
        sc.d.rectangle([x - 34, 420, x + 34, 820], fill=(60, 6, 14)); sc.tube([(x - 34, 420), (x - 34, 820), (x, 860), (x + 34, 820), (x + 34, 420)], RED, 2, 8)
        sc.tube([(x, 520), (x, 600)], dim(ORANGE, 0.9), 2, 6)                     # a stark winged emblem
        for sd in (-1, 1):
            sc.tube([(x, 545), (x + sd * 30, 525), (x + sd * 28, 540), (x + sd * 22, 545), (x + sd * 26, 556), (x + sd * 16, 562), (x, 570)], dim(ORANGE, 0.9), 1, 5)
        sc.tube([(x - 12, 512), (x, 500), (x + 12, 512)], dim(ORANGE, 0.9), 1, 5)
    for y in range(hz, H): sc.d.line([(0, y), (W, y)], fill=mix((24, 4, 10), (6, 1, 3), (y - hz) / (H - hz)))
    def soldier(x, y, k, col):                         # a soldier in a helmet, a rifle on the shoulder
        body = [(x - 10 * k, y), (x - 13 * k, y - 62 * k), (x - 9 * k, y - 76 * k), (x + 9 * k, y - 76 * k), (x + 13 * k, y - 62 * k), (x + 10 * k, y)]
        sc.d.polygon(body, fill=(0, 0, 0)); sc.d.chord([x - 11 * k, y - 96 * k, x + 11 * k, y - 74 * k], 180, 360, fill=(0, 0, 0))
        sc.tube(body, col, 1, 3); sc.tube([(x - 13 * k, y - 85 * k), (x - 9 * k, y - 95 * k), (x + 9 * k, y - 95 * k), (x + 13 * k, y - 85 * k)], col, 1, 3)
        sc.tube([(x + 8 * k, y - 50 * k), (x + 16 * k, y - 110 * k)], col, 1, 3)
    for row in range(4):                               # ranks of soldiers in formation in the square, smaller further back
        k = 0.45 + row * 0.18; y = hz + 50 + row * 70
        for i in range(-6, 7):
            soldier(cx + i * (70 * k + 10), y, k, dim(hue((i + 6) / 12), 0.3 + 0.15 * row))
    for x in (cx - 105, cx + 105):                     # guards at the main door
        soldier(x, hz, 1.25, ORANGE)
    fy = H - 60                                        # barbed wire across the foreground
    for k in range(-1, 12): sc.tube([(k * 100 + 20, fy + 40), (k * 100 + 20, fy - 70)], dim(RED, 0.7), 2, 5)
    for j, y in enumerate((fy - 60, fy - 25, fy + 10)):
        sc.tube([(0, y), (W, y + 6)], dim(ORANGE, 0.45), 1, 3)
        for x in range(10 + j * 17, W, 34): sc.d.line([(x - 5, y - 5), (x + 5, y + 5)], fill=dim(ORANGE, 0.6), width=2); sc.d.line([(x - 5, y + 5), (x + 5, y - 5)], fill=dim(ORANGE, 0.6), width=2)
    s, a, sh = title('NEW EDEN', 'SairaStencilOne-Regular.ttf', 128, 95, 'metal', spacing=10)   # the owner's choice of three
    compose(36, sc.render(), s, a, sh, 'neweden', 'NE')


# --------------------------------------------------------------------------------------------------------------- batch 5
def cactus(sc, x, base, h, col):
    sc.tube([(x, base), (x, base - h)], col, 3, 9)
    sc.tube([(x, base - h * 0.45), (x - 28, base - h * 0.45), (x - 28, base - h * 0.7)], col, 2, 7)
    sc.tube([(x, base - h * 0.6), (x + 24, base - h * 0.6), (x + 24, base - h * 0.85)], col, 2, 7)

def gunslinger():
    # High noon on the plain: the sun high over the mesas, a frontier town on the horizon (false fronts, a water
    # tower, a church steeple), heat haze, cacti, the road running out to it. (The owner took the centre figure out.)
    sc = Scene(); r = random.Random(91); hz = 860
    sc.sky(hz, low=(150, 50, 24), high=(20, 4, 6), power=1.4)
    cx, cy = W // 2, 470                               # the sun high overhead: noon
    sc.h.ellipse([cx - 320, cy - 320, cx + 320, cy + 320], fill=(170, 70, 40))
    sc.d.ellipse([cx - 200, cy - 200, cx + 200, cy + 200], fill=(255, 140, 70)); sc.g.ellipse([cx - 200, cy - 200, cx + 200, cy + 200], outline=(255, 200, 150), width=8)
    mesa = [(0, hz), (0, hz - 140), (90, hz - 150), (130, hz - 230), (300, hz - 240), (330, hz - 150), (420, hz - 120), (470, hz), (620, hz), (680, hz - 110),
            (760, hz - 200), (950, hz - 210), (990, hz - 120), (W, hz - 100), (W, hz)]
    sc.d.polygon(mesa, fill=(20, 4, 4)); sc.tube(mesa[1:-1], dim(ORANGE, 0.75), 2, 7)
    for y in range(hz, H): sc.d.line([(0, y), (W, y)], fill=mix((80, 26, 10), (14, 3, 2), (y - hz) / (H - hz)))
    for side in (-1, 1): sc.tube([(cx + side * 20, hz), (cx + side * 420, H)], dim(ORANGE, 0.5), 1, 5)       # the road
    cactus(sc, 160, hz + 60, 200, dim(RED, 0.85)); cactus(sc, 930, hz + 90, 240, dim(PINK, 0.8)); cactus(sc, 820, hz + 20, 110, dim(RED, 0.6))
    # the town on the horizon where the road leads: false fronts, a water tower, a church steeple
    tb = hz + 2
    for x, w, h in ((cx - 170, 50, 46), (cx - 112, 40, 36), (cx - 66, 56, 52), (cx + 4, 44, 40), (cx + 54, 60, 48), (cx + 120, 42, 34)):
        front = [(x, tb), (x, tb - h + 8), (x + 6, tb - h + 8), (x + 6, tb - h), (x + w - 6, tb - h), (x + w - 6, tb - h + 8), (x + w, tb - h + 8), (x + w, tb)]
        sc.d.polygon(front, fill=(16, 4, 4)); sc.tube(front, dim(ORANGE, 0.85), 1, 5)
        sc.d.rectangle([x + w / 2 - 5, tb - h + 18, x + w / 2 + 5, tb - h + 28], fill=dim(ORANGE, 0.6))
    wx = cx - 220                                      # the water tower
    sc.tube([(wx - 14, tb), (wx - 10, tb - 50)], dim(ORANGE, 0.6), 1, 3); sc.tube([(wx + 14, tb), (wx + 10, tb - 50)], dim(ORANGE, 0.6), 1, 3)
    sc.d.rectangle([wx - 18, tb - 80, wx + 18, tb - 50], fill=(16, 4, 4)); sc.tube([(wx - 18, tb - 50), (wx - 18, tb - 80), (wx + 18, tb - 80), (wx + 18, tb - 50)], dim(ORANGE, 0.85), 1, 5, closed=True)
    sc.tube([(wx - 22, tb - 80), (wx, tb - 94), (wx + 22, tb - 80)], dim(ORANGE, 0.7), 1, 4)
    sx = cx + 200                                      # the church and its steeple
    church = [(sx - 26, tb), (sx - 26, tb - 40), (sx, tb - 60), (sx + 26, tb - 40), (sx + 26, tb)]
    sc.d.polygon(church, fill=(16, 4, 4)); sc.tube(church, dim(ORANGE, 0.85), 1, 5)
    sc.tube([(sx - 8, tb - 52), (sx - 8, tb - 92), (sx, tb - 110), (sx + 8, tb - 92), (sx + 8, tb - 58)], dim(ORANGE, 0.85), 1, 5)
    sc.tube([(sx - 6, tb - 124), (sx + 6, tb - 124)], dim(ORANGE, 0.7), 1, 3); sc.tube([(sx, tb - 116), (sx, tb - 132)], dim(ORANGE, 0.7), 1, 3)
    for k in range(6):                                 # heat haze shimmering over the town and the road
        y = hz - 4 + k * 9; x0 = cx - 260 + 20 * math.sin(k); sc.t.line([(x0, y), (x0 + 520, y)], fill=dim(ORANGE, 0.22 - 0.025 * k), width=2)
    for _ in range(60): sc.t.point((r.randint(0, W), r.randint(hz, H)), fill=dim(ORANGE, r.uniform(0.2, 0.5)))
    s, a, sh = title('GUNSLINGER', 'Rye-Regular.ttf', 108, 105, 'metal', spacing=6)
    compose(37, sc.render(), s, a, sh, 'gunslinger', 'GS')

def machinesupremacy():
    # Down a rain-soaked neon street at night: towers either side covered in signs, cables strung overhead, and at
    # the street's end a colossal machine standing over the city, its visor and its core burning red, drones round
    # its head; the wet street holding the reflection of it all.
    sc = Scene(); r = random.Random(92); vx, vy = W // 2, 700; hz = 1000
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=mix((50, 8, 26), (4, 0, 4), (1 - min(1, y / vy)) ** 1.3) if y < hz else (6, 1, 4))
    # the machine rising behind the buildings at the street's end: a sentinel's head and shoulders, one red eye-slit
    mx, my = vx, 360
    sc.h.ellipse([mx - 240, my - 160, mx + 240, my + 260], fill=(80, 14, 30))
    head = [(mx - 58, my - 10), (mx - 70, my - 90), (mx - 40, my - 150), (mx + 40, my - 150), (mx + 70, my - 90), (mx + 58, my - 10), (mx + 30, my + 20), (mx - 30, my + 20)]
    torso = [(mx - 230, my + 340), (mx - 240, my + 120), (mx - 170, my + 60), (mx - 60, my + 40), (mx + 60, my + 40), (mx + 170, my + 60), (mx + 240, my + 120), (mx + 230, my + 340)]
    sc.d.polygon(torso, fill=(12, 2, 8)); sc.tube(torso, mix(PINK, WHITE, 0.2), 2, 8, closed=True)
    for side in (-1, 1):
        sc.tube([(mx + side * 60, my + 40), (mx + side * 120, my + 200), (mx + side * 60, my + 340)], dim(PINK, 0.45), 1, 4)       # chest plates
        sc.tube([(mx + side * 240, my + 120), (mx + side * 160, my + 160), (mx + side * 130, my + 340)], dim(PINK, 0.4), 1, 4)
        for k in range(5): y = my + 180 + k * 26; sc.tube([(mx + side * 150, y), (mx + side * 205, y + 4)], dim(ORANGE, 0.55), 1, 3)   # vents
        for k in range(3): sc.tube([(mx + side * (20 + k * 10), my + 20), (mx + side * (40 + k * 14), my + 60)], dim(RED, 0.6), 1, 3)  # neck cables
    for k in range(4): sc.tube([(mx - 50 + k * 4, my + 100 + k * 50), (mx + 50 - k * 4, my + 100 + k * 50)], dim(RED, 0.5), 1, 3)
    sc.d.polygon(head, fill=(14, 2, 8)); sc.tube(head, mix(PINK, WHITE, 0.3), 2, 9, closed=True)
    sc.tube([(mx - 40, my - 150), (mx, my - 120), (mx + 40, my - 150)], dim(PINK, 0.5), 1, 4)
    sc.g.rectangle([mx - 56, my - 84, mx + 56, my - 66], fill=(255, 30, 40)); sc.d.rectangle([mx - 46, my - 79, mx + 46, my - 71], fill=(255, 215, 205))   # the eye-slit
    sc.h.ellipse([mx - 140, my - 130, mx + 140, my - 20], fill=(220, 30, 40))
    for _ in range(9):                                 # drones circling its head
        a = r.uniform(0, 2 * math.pi); rr = r.uniform(150, 240); x, y = mx + rr * math.cos(a), my - 70 + 0.4 * rr * math.sin(a)
        sc.tube([(x - 10, y), (x + 10, y)], dim(ORANGE, 0.8), 1, 4); sc.g.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 80, 70))
    # the buildings at the far end of the street, hiding the machine below its chest
    x = vx - 200
    while x < vx + 200:
        w = r.randint(30, 60); h = r.randint(80, 200); top = 700 - h
        sc.d.rectangle([x, top, x + w, hz], fill=(10, 2, 6)); sc.g.rectangle([x, top, x + w, hz], fill=(0, 0, 0)); sc.h.rectangle([x, top, x + w, hz], fill=(0, 0, 0))
        sc.tube([(x, hz), (x, top), (x + w, top), (x + w, hz)], dim(hue((x - vx + 200) / 400), 0.55), 1, 4)
        for wy in range(top + 10, hz - 10, 18):
            for wx in range(x + 5, x + w - 5, 10):
                if r.random() < 0.25: sc.d.rectangle([wx, wy, wx + 4, wy + 6], fill=dim(ORANGE, 0.5))
        x += w + 4
    # towers lining the street in one-point perspective, covered in signs
    for side in (-1, 1):
        for k in range(7):
            t0, t1 = k / 7, (k + 1) / 7
            xa = vx + side * (180 + 420 * t0 ** 1.6); xb = vx + side * (180 + 420 * t1 ** 1.6)
            top_a = 520 - 520 * t0 ** 1.3; top_b = 520 - 520 * t1 ** 1.3
            bot_a = hz + 40 * t0; bot_b = hz + 40 * t1
            face = [(xa, top_a), (xb, top_b), (xb, bot_b), (xa, bot_a)]
            sc.d.polygon(face, fill=(8 + k, 1, 6)); sc.g.polygon(face, fill=(0, 0, 0)); sc.h.polygon(face, fill=(0, 0, 0))
            sc.tube([(xa, top_a), (xb, top_b)], dim(hue(0.5 + side * 0.45 * t0), 0.7 + 0.3 * t0), 1, 6)
            sc.tube([(xb, top_b), (xb, bot_b)], dim(hue(0.5 + side * 0.45 * t0), 0.6), 1, 5)
            sc.tube([(xa, top_a), (xa, bot_a)], dim(hue(0.5 + side * 0.45 * t0), 0.4), 1, 4)
            for j in range(int(20 + 40 * t0)):           # lit windows in rows
                u = r.random(); v = r.uniform(0.1, 0.9)
                x = xa + (xb - xa) * u; yt = top_a + (top_b - top_a) * u; yb = bot_a + (bot_b - bot_a) * u; y = yt + (yb - yt) * v
                sc.d.rectangle([x - 2 - 3 * t0, y - 3, x + 2 + 3 * t0, y + 3], fill=dim(ORANGE, 0.5))
            if r.random() < 0.85:                       # a vertical sign hung off the tower
                c = hue(r.random()); x = xb - side * 10; y0 = top_b + 40 + r.uniform(0, 120); hh = 80 + 220 * t1; ww = 12 + 30 * t1
                x0_, x1_ = (x, x + ww) if side < 0 else (x - ww, x)
                sc.d.rectangle([x0_, y0, x1_, y0 + hh], fill=dim(c, 0.25)); sc.g.rectangle([x0_, y0, x1_, y0 + hh], outline=c, width=max(2, int(4 * t1)))
                for g_ in range(int(3 + 4 * t1)):
                    gy = y0 + 12 + g_ * (hh - 20) / (3 + 4 * t1); sc.d.line([(x0_ + 4, gy), (x1_ - 4, gy)], fill=mix(c, WHITE, 0.4), width=2)
    for k in range(4):                                 # cables strung across the street, sagging
        y0 = 120 + k * 90; L = [(0, y0), (W / 2, y0 + 60 + k * 10), (W, y0 - 10)]
        sc.tube([(L[0][0] + (L[2][0] - L[0][0]) * t, y0 + (L[2][1] - y0) * t + (60 + k * 10) * math.sin(math.pi * t)) for t in [i / 30 for i in range(31)]], dim(RED, 0.3), 1, 3)
    # the wet street: the city reflected, the lane lines running to the machine
    refl = sc.art.crop((0, hz - (H - hz), W, hz)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur((2, 10)))
    sc.art.paste(ImageChops.add(sc.art.crop((0, hz, W, H)), ImageChops.multiply(refl, Image.new('RGB', refl.size, (110, 110, 110)))), (0, hz))
    rg = sc.glow.crop((0, hz - (H - hz), W, hz)).transpose(Image.FLIP_TOP_BOTTOM)
    sc.glow.paste(ImageChops.add(sc.glow.crop((0, hz, W, H)), ImageChops.multiply(rg, Image.new('RGB', rg.size, (80, 80, 80)))), (0, hz))
    for side in (-1, 1): sc.tube([(vx + side * 30, hz), (vx + side * 360, H)], dim(ORANGE, 0.4), 1, 4)
    rain(sc, 600, seed=19)
    s, a, sh = title('MACHINE SUPREMACY', 'Bungee-Regular.ttf', 78, 100, 'tube', spacing=4)
    compose(38, sc.render(), s, a, sh, 'machinesupremacy', 'MS')

def lastday():
    # A sealed city of the 1970s future: domes linked by tubes and a monorail, a glowing sun-disc over a pyramid
    # at its heart, and outside the domes, overgrown ruins and a lone figure running towards the way out.
    sc = Scene(); r = random.Random(93); hz = 900
    sc.sky(hz, low=(110, 34, 30), high=(14, 3, 8), power=1.5); sc.stars(120, 500, seed=31)
    for (cx, cy, rad, col) in ((300, hz, 230, PINK), (700, hz, 300, ORANGE), (980, hz, 160, RED)):
        sc.d.pieslice([cx - rad, cy - rad, cx + rad, cy + rad], 180, 360, fill=(14, 3, 8))
        for k in range(7):                             # the dome's ribs
            a = math.pi * (1 + k / 6); sc.d.line([(cx, cy), (cx + rad * math.cos(a), cy + rad * math.sin(a))], fill=dim(col, 0.25), width=1)
        for k in range(1, 4): sc.tube(circle(cx, cy, rad, 60, k / 4)[30:61], dim(col, 0.3), 1, 3)
        sc.tube(circle(cx, cy, rad, 60)[30:61], col, 2, 9)
    sc.tube([(300, hz - 120), (700, hz - 140)], dim(PINK, 0.7), 2, 6); sc.tube([(300, hz - 100), (700, hz - 120)], dim(PINK, 0.4), 1, 4)   # a linking tube
    mono = [(0, hz - 330), (240, hz - 310), (520, hz - 340), (860, hz - 300), (W, hz - 320)]
    sc.tube(mono, dim(ORANGE, 0.6), 1, 5)
    for x in (120, 420, 760, 1000): sc.tube([(x, hz - 320), (x, hz)], dim(ORANGE, 0.35), 1, 3)
    sc.d.rounded_rectangle([480, hz - 352, 560, hz - 322], 10, fill=(20, 4, 8)); sc.tube([(480, hz - 337), (560, hz - 340)], WHITE, 1, 5)
    pyr = [(600, hz), (700, hz - 200), (800, hz)]      # the pyramid at the heart, a sun-disc over it
    sc.d.polygon(pyr, fill=(16, 4, 8)); sc.tube(pyr, mix(ORANGE, WHITE, 0.3), 2, 8)
    sc.h.ellipse([640, hz - 330, 760, hz - 210], fill=(200, 90, 60)); sc.tube(circle(700, hz - 270, 46, 40), (255, 210, 160), 2, 10)
    for k in range(12): a = k * math.pi / 6; sc.tube([(700 + 56 * math.cos(a), hz - 270 + 56 * math.sin(a)), (700 + 76 * math.cos(a), hz - 270 + 76 * math.sin(a))], dim(ORANGE, 0.8), 1, 4)
    sc.floor(hz, rows=16, spread=150)
    for k in range(8):                                 # overgrown ruins outside: broken columns and vines
        x = 60 + k * 140 + r.randint(-20, 20); h = r.randint(40, 120); y = hz + 140 + (k % 2) * 30
        sc.tube([(x, y), (x, y - h), (x + 22, y - h + 12), (x + 22, y)], dim(RED, 0.5), 1, 4)
        sc.tube([(x - 6, y - h * 0.8), (x + 8, y - h * 0.6), (x - 4, y - h * 0.3), (x + 12, y - 4)], dim(PINK, 0.4), 1, 3)
    figure(sc, 300, 1180, 1.2)
    sc.tube([(312, 1080), (340, 1130)], ORANGE, 1, 4)  # mid-stride
    s, a, sh = title('LAST DAY', 'TurretRoad-Bold.ttf', 138, 100, 'stripe', spacing=14)
    compose(39, sc.render(), s, a, sh, 'lastday', 'LD')

def playground():
    # A children's playground made evil: a blood-red sky, a high fence and barbed wire caging it in, crows on the wire,
    # a watchtower's searchlight; the swing set leaning, one swing hanging by a broken chain, the other moving on its
    # own; a cracked slide running down into a black pit; a tilted merry-go-round; the hopscotch's last square
    # crumbled into the pit; a lone ball left behind; the red light glaring over it all. The title dripping.
    sc = Scene(); r = random.Random(94); hz = 880
    sc.sky(hz, low=(140, 10, 16), high=(10, 0, 2), power=1.5)
    sc.h.ellipse([W / 2 - 500, hz - 260, W / 2 + 500, hz + 120], fill=(110, 8, 10))
    for y in range(hz, H): sc.d.line([(0, y), (W, y)], fill=mix((40, 4, 6), (6, 0, 1), (y - hz) / (H - hz)))
    for _ in range(14):                                # cracks across the ground
        x0, y0 = r.randint(60, W - 60), r.randint(hz + 30, H - 40)
        sc.d.line(bolt(r, x0, y0, x0 + r.randint(-140, 140), y0 + r.randint(-30, 60), 5, 14), fill=(70, 8, 8), width=2)
    # far off, out of reach: a clear glass piggy bank hanging high on a chain, full of money, lit from above
    bx, by, bw, bh = 600, 430, 86, 60
    sc.h.polygon([(bx - 20, 0), (bx + 20, 0), (bx + 150, by + 90), (bx - 150, by + 90)], fill=(70, 30, 20))
    sc.h.ellipse([bx - 170, by - 130, bx + 170, by + 130], fill=(150, 70, 30))
    for k in range(int((by - bh - 10) / 14)):        # the chain, link by link, up out of the picture
        y = k * 14; sc.d.ellipse([bx - 3, y, bx + 3, y + 12], outline=(120, 60, 40), width=2)
    sc.tube([(bx, by - bh - 12), (bx, by - bh + 2)], dim(ORANGE, 0.6), 1, 3)
    sc.d.ellipse([bx - bw, by - bh, bx + bw, by + bh], fill=(26, 8, 8))
    for k in range(70):                                # the money inside, gold notes and coins piled up
        u = r.uniform(-1, 1); v = r.uniform(-0.15, 1)
        if u * u + v * v > 0.82: continue
        x, y = bx + u * bw, by + v * bh; a0 = r.uniform(0, math.pi); L, T = r.uniform(14, 22), r.uniform(6, 9)
        c = mix((250, 130, 50), (190, 60, 24), r.random())
        if r.random() < 0.7:
            ca, sa = math.cos(a0), math.sin(a0)
            pts = [(x + l * ca - t * sa, y + (l * sa + t * ca) * 0.5) for l, t in ((L, T), (L, -T), (-L, -T), (-L, T))]
            sc.d.polygon(pts, fill=c, outline=(110, 30, 12))
        else:
            sc.d.ellipse([x - 5, y - 4, x + 5, y + 4], fill=c)
    sc.g.ellipse([bx - bw * 0.7, by - 4, bx + bw * 0.7, by + bh * 0.8], fill=(70, 18, 4))   # the money's glow
    sc.tube(circle(bx, by, bw, 60, bh / bw), dim(WHITE, 0.55), 1, 6, closed=True)          # the glass
    sc.tube([(bx + bw - 4, by - 18), (bx + bw + 22, by - 14), (bx + bw + 22, by + 12), (bx + bw - 4, by + 16)], dim(WHITE, 0.5), 1, 4)   # the snout
    sc.d.ellipse([bx + bw + 12, by - 6, bx + bw + 16, by - 1], fill=(200, 160, 150)); sc.d.ellipse([bx + bw + 12, by + 3, bx + bw + 16, by + 8], fill=(200, 160, 150))
    for ex in (bx + 26, bx + 52):                      # the ears
        sc.tube([(ex - 12, by - bh + 8), (ex, by - bh - 16), (ex + 10, by - bh + 4)], dim(WHITE, 0.5), 1, 4)
    for lx2 in (bx - 50, bx - 22, bx + 24, bx + 52):    # the legs
        sc.tube([(lx2 - 8, by + bh - 10), (lx2 - 8, by + bh + 12), (lx2 + 8, by + bh + 12), (lx2 + 8, by + bh - 8)], dim(WHITE, 0.45), 1, 3)
    sc.tube([(bx - bw - 2, by - 6), (bx - bw - 16, by - 14), (bx - bw - 10, by + 2)], dim(WHITE, 0.4), 1, 3)   # the tail
    sc.tube([(bx - 14, by - bh + 2), (bx + 14, by - bh + 2)], dim(ORANGE, 0.8), 2, 4)                          # the coin slot
    sc.tube(circle(bx - 20, by - 10, 50, 30, 0.7)[17:24], dim(WHITE, 0.75), 1, 4)                              # light on the glass
    # the watchtower beyond the fence, its searchlight sweeping
    tx = 980
    sc.tube([(tx - 30, hz), (tx - 18, hz - 340), (tx + 18, hz - 340), (tx + 30, hz)], dim(RED, 0.55), 1, 5)
    sc.d.rectangle([tx - 40, hz - 400, tx + 40, hz - 340], fill=(10, 1, 2)); sc.tube([(tx - 40, hz - 340), (tx - 40, hz - 400), (tx + 40, hz - 400), (tx + 40, hz - 340)], dim(ORANGE, 0.7), 1, 5, closed=True)
    sc.h.polygon([(tx - 30, hz - 370), (tx - 24, hz - 380), (360, hz + 140), (120, hz + 120)], fill=(120, 40, 40))
    sc.g.ellipse([tx - 40, hz - 384, tx - 20, hz - 364], fill=(255, 220, 200))
    # the fence and its barbed wire, crows on it
    fy = hz + 10
    for k in range(-1, 12):
        x = k * 100 + 30; sc.tube([(x, fy), (x - 6, fy - 300), (x + 20, fy - 330)], dim(RED, 0.6), 2, 5)
    for k in range(12):
        x0 = k * 100 + 30
        for j in range(7): sc.d.line([(x0, fy - j * 40), (x0 + 100, fy - (j + 1) * 40)], fill=(60, 8, 10), width=1); sc.d.line([(x0 + 100, fy - j * 40), (x0, fy - (j + 1) * 40)], fill=(60, 8, 10), width=1)
    for row in (fy - 300, fy - 318):
        pts = [(x, row + 10 * math.sin(x / 26)) for x in range(-10, W + 10, 8)]
        sc.tube(pts, dim(ORANGE, 0.5), 1, 3)
        for x in range(0, W, 26): sc.d.line([(x - 5, row - 5), (x + 5, row + 5)], fill=dim(ORANGE, 0.6), width=2)
    for x in (230, 270, 640, 690, 870):                # crows
        y = fy - 300 + 10 * math.sin(x / 26) - 2
        sc.d.polygon([(x - 14, y), (x - 6, y - 16), (x + 6, y - 18), (x + 16, y - 10), (x + 10, y - 2)], fill=(0, 0, 0))
        sc.d.polygon([(x + 12, y - 16), (x + 24, y - 14), (x + 14, y - 10)], fill=(0, 0, 0))
        sc.g.point((x + 10, y - 15), fill=(255, 60, 50))
    # the swing set, leaning: one swing on a broken chain, the other moving on its own
    sw = [(110, hz + 120), (190, 560), (430, 590), (490, hz + 120)]
    sc.tube(sw, PINK, 2, 8)
    sc.tube([(240, 568), (230, 790)], dim(PINK, 0.6), 1, 4); sc.tube([(272, 572), (262, 700)], dim(PINK, 0.6), 1, 4)   # one chain snapped
    sc.tube([(218, 800), (250, 770)], ORANGE, 3, 8)
    for k in range(3): sc.d.line([(262, 700 + k * 10), (266 + k * 3, 708 + k * 10)], fill=dim(PINK, 0.6), width=2)
    sx0, ang = 380, 0.42
    ex, ey = sx0 + 250 * math.sin(ang), 586 + 250 * math.cos(ang)
    sc.tube([(sx0 - 16, 586), (ex - 16, ey)], dim(PINK, 0.6), 1, 4); sc.tube([(sx0 + 16, 588), (ex + 16, ey)], dim(PINK, 0.6), 1, 4)
    sc.tube([(ex - 30, ey), (ex + 30, ey)], ORANGE, 3, 8)
    for k in range(3): sc.tube(circle(ex - 70 - k * 18, ey - 10, 50 + k * 18, 30, 0.5)[18:26], dim(WHITE, 0.25 - 0.06 * k), 1, 3)   # motion arcs
    # the slide, cracked, running down into a black pit
    px, py = 690, hz + 170
    sc.d.ellipse([px - 130, py - 40, px + 130, py + 40], fill=(0, 0, 0)); sc.tube(circle(px, py, 130, 50, 40 / 130), dim(RED, 0.8), 2, 8)
    sc.h.ellipse([px - 160, py - 60, px + 160, py + 60], fill=(0, 0, 0))
    sc.tube([(560, hz + 60), (560, 620)], dim(RED, 0.8), 2, 6)
    for k in range(6): sc.tube([(548, 640 + k * 40), (572, 640 + k * 40)], dim(RED, 0.6), 1, 4)
    sc.tube([(560, 620), (600, 620), (690, py - 10)], ORANGE, 3, 9); sc.tube([(570, 640), (610, 640), (700, py - 2)], dim(ORANGE, 0.6), 1, 5)
    sc.d.line(bolt(r, 610, 650, 660, 740, 4, 8), fill=(10, 0, 0), width=3)
    # a tilted merry-go-round, rusted
    mx, my = 300, hz + 250
    sc.d.ellipse([mx - 120, my - 30, mx + 120, my + 30], fill=(14, 2, 3)); sc.tube(circle(mx, my, 120, 50, 0.25), dim(ORANGE, 0.7), 2, 7)
    for k in range(4): a = k * math.pi / 2 + 0.3; sc.tube([(mx + 110 * math.cos(a), my + 27 * math.sin(a)), (mx + 100 * math.cos(a), my + 27 * math.sin(a) - 60)], dim(RED, 0.6), 1, 4)
    sc.tube([(mx - 100, my - 60), (mx + 100, my - 40)], dim(RED, 0.6), 1, 4)
    # the hopscotch, its last square crumbled into the pit
    for k in range(6):
        y0 = 1220 - k * 38; w = 58 - k * 4; x0 = 560 + k * 18
        sc.tube([(x0 - w, y0), (x0 + w, y0), (x0 + w - 4, y0 - 34), (x0 - w + 4, y0 - 34)], dim(WHITE, 0.5), 1, 3, closed=True)
        sc.d.text((x0 - 4, y0 - 28), str(k + 1), fill=dim(WHITE, 0.55))
    sc.d.text((660, 1000), '7', fill=(90, 10, 10))
    sc.g.ellipse([840, 1150, 880, 1190], outline=dim(PINK, 0.7), width=3); sc.d.ellipse([842, 1152, 878, 1188], fill=(30, 4, 8))   # the ball
    sc.d.arc([846, 1156, 874, 1184], 200, 320, fill=dim(PINK, 0.6), width=2)
    # the traffic light on red, glaring, and the lamp flickering
    lx, ly = 120, 640
    sc.d.rectangle([lx - 30, ly - 120, lx + 30, ly + 60], fill=(8, 1, 3)); sc.tube([(lx - 30, ly - 120), (lx + 30, ly - 120), (lx + 30, ly + 60), (lx - 30, ly + 60)], dim(ORANGE, 0.6), 1, 5, closed=True)
    sc.tube([(lx, ly + 60), (lx, hz + 120)], dim(ORANGE, 0.5), 2, 5)
    sc.g.ellipse([lx - 22, ly - 110, lx + 22, ly - 66], fill=(255, 30, 40)); sc.h.ellipse([lx - 200, ly - 260, lx + 260, ly + 160], fill=(170, 10, 20))
    for y in (ly - 46, ly + 14): sc.tube(circle(lx, y + 8, 18, 24), dim(WHITE, 0.15), 1, 3)
    sc.tube([(840, hz + 60), (840, 420), (780, 400)], dim(ORANGE, 0.55), 2, 6)
    sc.g.ellipse([764, 398, 796, 424], fill=(200, 120, 90))
    s, a, sh = title('PLAYGROUND', 'Fredoka%5Bwdth,wght%5D.ttf', 104, 100, 'tube', spacing=4, variation=[75, 600])
    # the title dripping: drips running down from the bottoms of the letters
    ys, xs = np.nonzero(a > 0.6)
    bottom = ys.max(); s = s.copy(); a = a.copy()
    for _ in range(24):
        cand = xs[ys > bottom - 6]
        if len(cand) == 0: break
        x = int(r.choice(list(cand))); L = r.randint(16, 70); w = r.uniform(2.5, 5)
        for dy in range(L):
            y = bottom + dy; rr = w * (1 - 0.5 * dy / L)
            x0, x1 = int(x - rr), int(x + rr) + 1
            s[y, x0:x1] = np.maximum(s[y, x0:x1], np.array([230, 20, 30], np.float32)); a[y, x0:x1] = 1
        yy = bottom + L; rr = int(w + 1)
        for dy in range(-rr, rr + 1):
            for dx in range(-rr, rr + 1):
                if dx * dx + dy * dy <= rr * rr: s[yy + dy, x + dx] = (240, 30, 40); a[yy + dy, x + dx] = 1
    compose(40, sc.render(), s, a, sh, 'playground', 'PG')

def finaldivide():
    # Heaven against hell at a crossroads: on the left the way to a farmhouse and a cornfield in a pale dawn, on the
    # right a hellish city of casinos under a red sky, smoke and flames, a blood moon, and a welcome sign of our own
    # (SIN CITY) in the famous sign's shape; a lone figure stands where the roads part.
    sc = Scene(); r = random.Random(95); hz = 820; cx = W // 2
    for y in range(H):
        for x0, x1, lo, hi in ((0, cx, (150, 70, 70), (30, 10, 20)), (cx, W, (190, 34, 8), (20, 0, 2))):
            if y < hz: sc.d.line([(x0, y), (x1, y)], fill=mix(hi, lo, (y / hz) ** 1.6))
    sc.d.line([(cx, 0), (cx, hz)], fill=(10, 2, 6), width=2)
    sc.h.ellipse([80, hz - 160, 420, hz + 60], fill=(170, 90, 70))                 # the dawn
    house = [(170, hz), (170, hz - 90), (240, hz - 150), (310, hz - 90), (310, hz)]  # the farmhouse, a windmill, corn
    sc.d.polygon(house, fill=(20, 5, 8)); sc.tube(house, dim(ORANGE, 0.85), 2, 7)
    sc.d.rectangle([222, hz - 70, 258, hz - 30], fill=dim(ORANGE, 0.8))
    sc.tube([(380, hz), (390, hz - 200), (400, hz)], dim(PINK, 0.7), 1, 5)
    for k in range(6): a = k * math.pi / 3 + 0.3; sc.tube([(390, hz - 200), (390 + 60 * math.cos(a), hz - 200 + 60 * math.sin(a))], dim(PINK, 0.8), 1, 5)
    for k in range(18): x = 20 + k * 26; sc.tube([(x, hz + 10), (x + 4, hz - 40 - 10 * math.sin(k))], dim(ORANGE, 0.45), 1, 3)
    # hell's own city: a red sky burning up from below, flames licking up behind spiked casino towers, smoke rolling
    # over, embers rising, the wheel on fire and a neon sign with horns on the tallest tower
    sc.h.rectangle([cx, hz - 260, W, hz + 40], fill=(170, 40, 10))
    for k in range(10):                                # smoke rolling over the city
        x = cx + 30 + k * 55; y = 180 + r.randint(0, 120)
        sc.tube(circle(x, y, 60 + r.randint(0, 40), 30, 0.45)[1:16], dim(RED, 0.25), 1, 5)
    for k in range(34):                                # flames behind the towers
        x = cx + 10 + k * 16 + r.randint(-6, 6); h = r.randint(90, 300); w = r.randint(16, 34)
        tongue = [(x - w, hz), (x - w * 0.4, hz - h * 0.55), (x + r.randint(-10, 10), hz - h), (x + w * 0.5, hz - h * 0.5), (x + w, hz)]
        sc.g.polygon(tongue, fill=dim(mix(RED, ORANGE, r.random() * 0.6), 0.42)); sc.d.polygon(tongue, fill=mix((70, 6, 4), (150, 30, 8), r.random()))
    for k in range(9):                                 # the casino towers, their tops spiked
        x = cx + 40 + k * 55; h = r.randint(140, 380); top = hz - h
        tower = [(x, hz), (x, top), (x + 8, top - 26), (x + 16, top), (x + 22, top - 40), (x + 28, top), (x + 36, top - 26), (x + 44, top), (x + 44, hz)]
        sc.d.polygon(tower, fill=(14, 1, 4)); sc.g.polygon(tower, fill=(0, 0, 0))
        sc.tube(tower, dim(mix(RED, ORANGE, r.random() * 0.5), 0.85), 1, 5)
        for j in range(int(h / 40)): sc.d.rectangle([x + 8, top + 14 + j * 40, x + 36, top + 26 + j * 40], fill=dim(mix(RED, ORANGE, r.random()), 0.6))
    mx, my, mr = cx + 280, hz - 470, 140               # a huge blood-red moon over the city, smoke drifting across it
    sc.h.ellipse([mx - mr - 120, my - mr - 120, mx + mr + 120, my + mr + 120], fill=(130, 14, 10))
    sc.d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(200, 36, 22)); sc.g.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(90, 10, 6))
    sc.tube(circle(mx, my, mr, 80), dim(RED, 0.9), 2, 10)
    for (dx, dy, rr) in ((-40, -30, 26), (30, 20, 18), (-10, 60, 14), (50, -50, 12), (-60, 40, 10), (20, -10, 8)):
        sc.d.ellipse([mx + dx - rr, my + dy - rr, mx + dx + rr, my + dy + rr], fill=(120, 16, 10))
    for k in range(4):                                 # smoke across its face
        y = my - 60 + k * 38; sc.d.line([(mx - mr - 40, y + 10 * math.sin(k)), (mx + mr + 60, y - 14)], fill=(60, 8, 6), width=8 + k * 3)
        sc.g.line([(mx - mr - 40, y + 10 * math.sin(k)), (mx + mr + 60, y - 14)], fill=(0, 0, 0), width=8 + k * 3)
    # the welcome sign: a long diamond on two posts, WELCOME in a row of circles, TO FABULOUS, SIN CITY, a star on top
    sx, sy = cx + 150, hz - 230
    sc.tube([(sx - 40, sy + 70), (sx - 40, hz)], dim(ORANGE, 0.6), 2, 6); sc.tube([(sx + 40, sy + 70), (sx + 40, hz)], dim(ORANGE, 0.6), 2, 6)
    sign = [(sx - 150, sy), (sx - 120, sy - 70), (sx, sy - 92), (sx + 120, sy - 70), (sx + 150, sy), (sx + 120, sy + 70), (sx, sy + 92), (sx - 120, sy + 70)]
    sc.d.polygon(sign, fill=(40, 6, 8)); sc.g.polygon(sign, fill=(0, 0, 0)); sc.h.polygon(sign, fill=(0, 0, 0)); sc.tube(sign, (255, 120, 80), 2, 9, closed=True)
    sc.tube([(sx - 140, sy - 4), (sx - 112, sy - 62), (sx, sy - 82), (sx + 112, sy - 62), (sx + 140, sy - 4), (sx + 112, sy + 62), (sx, sy + 82), (sx - 112, sy + 62)], dim(ORANGE, 0.7), 1, 4, closed=True)
    for i, ch in enumerate('WELCOME'):                 # the row of circles, a letter in each
        x = sx - 84 + i * 28; y = sy - 50 - 6 * math.sin(math.pi * i / 6)
        sc.d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(250, 220, 200)); sc.g.ellipse([x - 13, y - 13, x + 13, y + 13], outline=RED, width=3)
        sc.d.text((x - 5, y - 11), ch, fill=(160, 20, 20), font=ImageFont.truetype(FONTS + '/BebasNeue-Regular.ttf', 20))
    sc.d.text((sx - 44, sy - 32), 'TO FABULOUS', fill=(255, 220, 200), font=ImageFont.truetype(FONTS + '/KaushanScript-Regular.ttf', 18))
    f = ImageFont.truetype(FONTS + '/Rye-Regular.ttf', 40)
    sc.d.text((sx - 100, sy - 10), 'SIN CITY', fill=(255, 225, 205), font=f); sc.g.text((sx - 100, sy - 10), 'SIN CITY', fill=RED, font=f)
    for k in range(10):                                # the star on top
        a = k * math.pi / 5; L = 26 if k % 2 == 0 else 12; sc.tube([(sx, sy - 120), (sx + L * math.cos(a - math.pi / 2), sy - 120 + L * math.sin(a - math.pi / 2))], ORANGE, 2, 6)
    sc.tube([(sx, sy - 92), (sx, sy - 108)], dim(ORANGE, 0.8), 1, 4)
    for k in range(13): sc.g.ellipse([sx - 150 + k * 25 - 2, sy + 100 - 2, sx - 150 + k * 25 + 2, sy + 100 + 2], fill=dim(ORANGE, 0.8))
    for _ in range(160):                               # embers rising
        x, y = cx + r.randint(10, W - cx - 10), r.randint(120, hz); b_ = r.random()
        sc.t.point((x, y), fill=dim(mix(ORANGE, (255, 220, 160), b_), 0.4 + 0.6 * b_))
        if b_ > 0.9: sc.g.ellipse([x - 3, y - 3, x + 3, y + 3], fill=ORANGE)
    for y in range(hz, H): sc.d.line([(0, y), (W, y)], fill=mix((30, 8, 10), (6, 1, 3), (y - hz) / (H - hz)))
    fx, fy = cx, 1090                                  # the road from us splitting left and right
    sc.tube([(cx - 260, H), (fx - 30, fy), (100, hz + 20)], dim(ORANGE, 0.75), 2, 7)
    sc.tube([(cx + 260, H), (fx + 30, fy), (W - 100, hz + 20)], dim(PINK, 0.75), 2, 7)
    sc.tube([(fx, fy - 30), (cx, hz + 30)], dim(RED, 0.6), 1, 5)
    sc.tube([(cx, hz + 30), (cx - 30, hz + 30)], dim(ORANGE, 0.6), 1, 4)
    figure(sc, fx, fy, 1.4)
    s, a, sh = title('FINAL DIVIDE', 'IMFeENsc28P.ttf', 118, 100, 'carved', spacing=8)
    compose(41, sc.render(), s, a, sh, 'finaldivide', 'FD')

def darkdescent():
    # A buried silo cut away: floor after floor of a vast round shaft going down into the dark, the lights of each
    # level fading as it goes, a spiral stair zigzagging through them, a lone figure with a lamp on it.
    sc = Scene(); r = random.Random(96); cx = W // 2; top, bot = 260, H - 40; rx = 380
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=(4, 0, 3))
    sc.d.rectangle([0, 0, W, top - 40], fill=(16, 4, 8))                          # the ground above, the sky's last light
    sc.tube([(0, top - 40), (W, top - 40)], dim(ORANGE, 0.6), 1, 6)
    for k in range(28):                                # rock: cracks either side
        x = r.choice((r.randint(20, cx - rx - 30), r.randint(cx + rx + 30, W - 20))); y = r.randint(top, bot)
        sc.d.line([(x, y), (x + r.randint(-40, 40), y + r.randint(20, 80))], fill=(30, 8, 12), width=1)
    sc.tube([(cx - rx, top - 40), (cx - rx, bot)], dim(RED, 0.6), 2, 7); sc.tube([(cx + rx, top - 40), (cx + rx, bot)], dim(RED, 0.6), 2, 7)
    n = 9
    for k in range(n):                                 # the levels, each a floor ellipse and lit rooms round its wall
        t = k / (n - 1); y = top + (bot - top - 60) * t; fade = 1 - 0.85 * t
        sc.d.chord([cx - rx, y - 46, cx + rx, y + 46], 0, 180, fill=(10, 2, 6))
        sc.tube(circle(cx, y, rx, 80, 46 / rx), dim(hue(t), 0.75 * fade + 0.1), 1 + int(2 * fade), 4 + int(5 * fade))
        for j in range(8):
            x = cx - rx + 40 + j * (2 * rx - 80) / 7
            if r.random() < 0.7: sc.d.rectangle([x - 12, y - 60, x + 12, y - 40], fill=dim(ORANGE, 0.55 * fade + 0.05))
        sc.d.ellipse([cx - 60, y - 8, cx + 60, y + 8], fill=(2, 0, 1)); sc.tube(circle(cx, y, 60, 40, 8 / 60), dim(PINK, 0.4 * fade + 0.1), 1, 4)  # the stairwell
    pts = []                                           # the spiral stair round the stairwell, down through every level
    for i in range(400):
        u = i / 399; y = top + (bot - top - 60) * u; a = u * (n - 1) * 2 * math.pi
        pts.append((cx + 70 * math.cos(a), y + 10 * math.sin(a)))
    sc.tube(pts, mix(PINK, WHITE, 0.25), 1, 6)
    sc.h.ellipse([cx - 120, bot - 120, cx + 120, bot + 40], fill=(30, 6, 14))
    fx, fy = pts[60]; figure(sc, fx + 6, fy, 0.7)
    sc.h.ellipse([fx - 30, fy - 90, fx + 50, fy - 20], fill=(200, 140, 80)); sc.g.ellipse([fx + 12, fy - 62, fx + 24, fy - 50], fill=(255, 230, 190))
    s, a, sh = title('DARK DESCENT', 'ShareTechMono-Regular.ttf', 112, 90, 'terminal', spacing=8)
    compose(42, sc.render(), s, a, sh, 'darkdescent', 'DK')

def highnoon():
    # The old West seen from the operators' side: a control room at night. Through its long slanted window the moon
    # over the mesas and, faint across the sky, the lattice of the dome the park is built under. On the table below,
    # the frontier town as a glowing model: the land in contour lines, two mesas, the street's wireframe fronts, a
    # railroad curving through with its train, a rider half solid, half wireframe. Two operators, black against it.
    # A clean technical title, its lower half breaking into scan lines. Nothing from the show itself.
    sc = Scene(); r = random.Random(97); cx = W // 2
    win = [(20, 280), (1080, 280), (1030, 700), (70, 700)]          # the window, leaning out at the top
    for y in range(280, 700): sc.d.line([(0, y), (W, y)], fill=mix((6, 0, 4), (60, 10, 18), ((y - 280) / 420) ** 1.4))
    sc.stars(260, 640, seed=97)
    sc.h.ellipse([cx - 500, 420, cx + 500, 860], fill=(90, 14, 24))
    mx, my, mr = 850, 380, 38                          # a crescent moon
    sc.d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(255, 210, 190)); sc.g.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(110, 60, 50))
    sc.d.ellipse([mx - mr + 16, my - mr - 8, mx + mr + 16, my + mr - 8], fill=(10, 1, 5)); sc.g.ellipse([mx - mr + 16, my - mr - 8, mx + mr + 16, my + mr - 8], fill=(0, 0, 0))
    sc.h.ellipse([mx - 140, my - 140, mx + 140, my + 140], fill=(70, 30, 30))
    R, hz = 900, 700                                   # the dome's lattice across the sky
    for k in range(2, 8):
        lat = k / 9 * math.pi / 2; y = hz - R * math.sin(lat); rx = R * math.cos(lat)
        sc.d.line([(cx + rx * math.cos(t), y - 0.12 * rx * math.sin(t)) for t in np.linspace(0, math.pi, 60)], fill=dim(PINK, 0.32), width=1)
    for k in range(-6, 7):
        th = k / 7 * math.pi / 2
        sc.d.line([(cx + R * math.cos(t) * math.sin(th), hz - R * math.sin(t)) for t in np.linspace(0, math.pi / 2, 40)], fill=dim(PINK, 0.32), width=1)
    ridge = [(70, 700), (70, 610), (180, 600), (220, 540), (380, 530), (420, 600), (560, 620), (640, 590), (700, 520), (880, 515), (920, 590), (1030, 600), (1030, 700)]
    sc.d.polygon(ridge, fill=(16, 3, 6)); sc.tube(ridge[1:-1], dim(ORANGE, 0.55), 1, 5)
    for _ in range(26):                                # the park's lights, far off
        x, y = r.randint(120, 980), r.randint(650, 690); sc.d.point((x, y), fill=(255, 150, 90)); sc.g.point((x, y), fill=(160, 60, 30))
    # the room: everything outside the window dark, the glow kept to the glass
    room = Image.new('L', (W, H), 255); ImageDraw.Draw(room).polygon(win, fill=0)
    for y in range(H):
        pass
    roomArt = Image.new('RGB', (W, H)); rd = ImageDraw.Draw(roomArt)
    for y in range(H): rd.line([(0, y), (W, y)], fill=mix((14, 3, 6), (4, 1, 2), y / H))
    sc.art.paste(roomArt, (0, 0), room); sc.glow.paste((0, 0, 0), (0, 0), room); sc.halo.paste((0, 0, 0), (0, 0), room)
    sc.tube(win, dim(RED, 0.75), 3, 9, closed=True)
    for k in range(1, 6):                              # the mullions
        t = k / 6; top = 20 + t * 1060; bot = 70 + t * 960
        sc.d.line([(top, 280), (bot, 700)], fill=(10, 2, 4), width=10); sc.tube([(top + 5, 280), (bot + 5, 700)], dim(RED, 0.45), 1, 4)
    for x0 in (160, 520, 760):                         # reflections on the glass
        sc.d.line([(x0, 300), (x0 + 120, 680)], fill=(40, 12, 18), width=6)
    # the console under the window
    sc.d.polygon([(40, 700), (1060, 700), (1100, 790), (0, 790)], fill=(18, 4, 8)); sc.tube([(40, 700), (1060, 700)], dim(PINK, 0.6), 2, 6)
    for k in range(9):
        x = 70 + k * 110; c = hue(k / 8)
        sc.d.rectangle([x, 718, x + 70, 752], fill=dim(c, 0.25)); sc.tube([(x, 718), (x + 70, 718), (x + 70, 752), (x, 752)], dim(c, 0.8), 1, 4, closed=True)
        pts = [(x + 4 + j * 6, 742 - 18 * abs(math.sin(j * 0.7 + k))) for j in range(11)]
        sc.d.line(pts, fill=dim(WHITE, 0.6), width=1)
        for j in range(4): sc.g.ellipse([x + 8 + j * 16, 764, x + 14 + j * 16, 770], fill=dim(c, 0.9 if (j + k) % 3 else 0.3))
    # the table and its model of the town
    tx, ty, trx, tr = cx, 1090, 420, 92
    sc.d.polygon([(tx - trx, ty), (tx - trx + 30, H), (tx + trx - 30, H), (tx + trx, ty)], fill=(12, 3, 6))
    sc.d.ellipse([tx - trx, ty - tr, tx + trx, ty + tr], fill=(20, 4, 10)); sc.tube(circle(tx, ty, trx, 90, tr / trx), PINK, 2, 9)
    sc.tube(circle(tx, ty, trx - 24, 90, tr / trx), dim(ORANGE, 0.5), 1, 5)
    sc.h.ellipse([tx - trx - 60, ty - 260, tx + trx + 60, ty + 40], fill=(120, 30, 50))
    def M(u, v, h=0):                                  # the model's place on the table: u across, v away, h up
        return (tx + u * 370, ty - 170 - v * 100 - h)
    for k in range(9):                                 # the land in contour lines
        rr = 1 - k * 0.1
        pts = [M(rr * math.cos(t) * (1 + 0.08 * math.sin(3 * t + 1)), rr * math.sin(t) * (1 + 0.1 * math.sin(2 * t)), k * 4) for t in np.linspace(0, 2 * math.pi, 120)]
        sc.d.line(pts, fill=dim(PINK, 0.35), width=1)
    for mu, mv, mh in ((-0.6, 0.35, 70), (0.55, 0.45, 90)):   # two mesas
        for k in range(8):
            w = 0.24 - k * 0.012
            pts = [M(mu + w * math.cos(t), mv + 0.6 * w * math.sin(t), 30 + k * mh / 8) for t in np.linspace(0, 2 * math.pi, 50)]
            sc.tube(pts, dim(ORANGE, 0.5 + 0.04 * k), 1, 3)
    track = [(-0.95, -0.1), (-0.5, 0.05), (-0.1, -0.25), (0.3, -0.35), (0.7, -0.15), (0.95, 0.05)]   # the railroad
    def tr_at(t):
        i = min(int(t * (len(track) - 1)), len(track) - 2); f = t * (len(track) - 1) - i
        (u0, v0), (u1, v1) = track[i], track[i + 1]; return u0 + (u1 - u0) * f, v0 + (v1 - v0) * f
    rails = [M(*tr_at(t), 34) for t in np.linspace(0, 1, 80)]
    sc.tube(rails, dim(ORANGE, 0.9), 1, 4)
    for t in np.linspace(0.02, 0.98, 34):
        u, v = tr_at(t); a_, b_ = M(u, v - 0.035, 34), M(u, v + 0.035, 34); sc.d.line([a_, b_], fill=dim(ORANGE, 0.6), width=1)
    for j, t in enumerate((0.70, 0.66, 0.62)):         # the train
        u, v = tr_at(t); x, y = M(u, v, 34)
        hgt = 22 if j == 0 else 16
        sc.tube([(x - 13, y), (x - 13, y - hgt), (x + 13, y - hgt), (x + 13, y)], WHITE if j == 0 else dim(WHITE, 0.6), 1, 4, closed=True)
        if j == 0: sc.tube([(x + 6, y - hgt), (x + 6, y - hgt - 10)], WHITE, 1, 4); sc.g.ellipse([x + 3, y - hgt - 26, x + 15, y - hgt - 14], fill=dim(WHITE, 0.4))
    for k in range(5):                                 # the street: tiny wireframe fronts on both sides
        for side in (-1, 1):
            u, v = -0.1 + k * 0.07, 0.02 + side * 0.1
            x, y = M(u, v, 36); w, h = 16, 22 + (k % 2) * 8
            sc.tube([(x - w / 2, y), (x - w / 2, y - h), (x - w / 2 + 4, y - h), (x - w / 2 + 4, y - h - 6), (x + w / 2 - 4, y - h - 6), (x + w / 2 - 4, y - h), (x + w / 2, y - h), (x + w / 2, y)], hue(0.3 + k * 0.12), 1, 3)
    x, y = M(-0.32, 0.0, 36)                           # a rider: solid below, wireframe above
    sc.d.polygon([(x - 14, y), (x - 12, y - 12), (x + 14, y - 14), (x + 16, y), (x + 10, y), (x + 9, y - 6), (x - 8, y - 6), (x - 9, y)], fill=(255, 120, 60))
    sc.tube([(x - 2, y - 12), (x - 3, y - 28), (x + 4, y - 28), (x + 3, y - 12)], dim(PINK, 0.9), 1, 3, closed=True)
    sc.tube([(x - 8, y - 32), (x + 8, y - 32)], dim(PINK, 0.9), 1, 3); sc.tube([(x - 3, y - 32), (x - 2, y - 38), (x + 3, y - 38), (x + 4, y - 32)], dim(PINK, 0.9), 1, 3)
    for k in range(10):                                # the projection rising from the table
        u = -0.95 + k * 0.21; x0, y0 = tx + u * trx * 0.9, ty - tr * 0.45 * math.sqrt(max(0, 1 - u * u * 0.8))
        sc.d.line([(x0, y0), M(u * 0.95, 0, 20)], fill=dim(PINK, 0.15), width=1)
    for y in range(int(ty - 330), int(ty - 60), 5): sc.top.paste((10, 2, 6), (int(tx - 380), y, int(tx + 380), y + 1))
    # two operators against it
    for ox, side in ((215, 1), (885, -1)):
        body = [(ox - 140, H), (ox - 120, 1130), (ox - 70, 1085), (ox - 30, 1075), (ox + 30, 1075), (ox + 70, 1085), (ox + 120, 1130), (ox + 140, H)]
        sh_ = Image.new('L', (W, H)); dd = ImageDraw.Draw(sh_); dd.polygon(body, fill=255); dd.ellipse([ox - 40, 990, ox + 40, 1082], fill=255)
        sc.art.paste((3, 1, 2), (0, 0), sh_); sc.glow.paste((0, 0, 0), (0, 0), sh_); sc.halo.paste((0, 0, 0), (0, 0), sh_)
        rim = [(ox + side * 40 * math.cos(t), 1036 + 46 * math.sin(t)) for t in np.linspace(-1.9, 1.2, 30)]
        rim += [(ox + side * 30, 1075), (ox + side * 70, 1085), (ox + side * 120, 1130), (ox + side * 140, H)]
        sc.tube(rim, dim(PINK, 0.85), 2, 8)
        sc.tube([(ox - side * 40 * math.cos(t), 1036 + 46 * math.sin(t)) for t in np.linspace(-1.4, 0.4, 16)], dim(ORANGE, 0.35), 1, 4)
    s, a, sh = title('HIGHNOON', 'ChakraPetch-SemiBold.ttf', 116, 98, 'tube', spacing=14)
    ys, xs = np.nonzero(a > 0.7); t0, t1 = ys.min(), ys.max(); cut = int(t0 + 0.6 * (t1 - t0))
    s = s.copy(); a = a.copy(); y = cut
    while y < t1 + 40:                                 # its lower part breaking into scan lines
        band = r.randint(4, 8); shift = r.randint(-10, 10)
        s[y:y + band] = np.roll(s[y:y + band], shift, axis=1); a[y:y + band] = np.roll(a[y:y + band], shift, axis=1)
        y += band; s[y:y + 2] *= 0.25; a[y:y + 2] *= 0.3; y += 2
    compose(43, sc.render(), s, a, sh, 'highnoon', 'HN')

def origin():
    # Back to where it began: the grid, a horizon, and one perfect saw wave of light running across it, its echo
    # stacked softly behind it like unison voices.
    sc = Scene(); r = random.Random(98); hz = 820
    sc.sky(hz, low=(70, 10, 30), high=(4, 0, 4), power=2.4); sc.stars(200, hz - 100, seed=5)
    sc.h.ellipse([W / 2 - 400, hz - 150, W / 2 + 400, hz + 150], fill=(110, 30, 40))
    def saw(y0, amp, period, phase, col, w, gw):
        pts = []
        x = -period * phase
        while x < W + period:
            pts += [(x, y0 + amp), (x + period, y0 - amp), (x + period, y0 + amp)]
            x += period
        sc.tube(pts, col, w, gw)
    for k in range(6, -1, -1):                         # the unison copies, detuned a little, behind the main wave
        t = k / 6; saw(560 + 14 * k, 110, 220 * (1 + 0.04 * (k - 3)), 0.13 * k, dim(hue(t), 0.25 + 0.75 * (1 - t) ** 2), 1 if k else 3, 4 if k else 12)
    sc.floor(hz, rows=22, spread=140)
    s, a, sh = title('ORIGIN', 'Outfit%5Bwght%5D.ttf', 150, 110, 'tube', spacing=40, variation=[300])
    compose(44, sc.render(), s, a, sh, 'origin', 'OG')

BATCH2 = [('negativespace', negativespace), ('nightdrive', nightdrive), ('unspoken', unspoken), ('cybershrine', cybershrine),
          ('stowaway', stowaway), ('chromefury', chromefury), ('ascension', ascension), ('refraction', refraction)]
BATCH3 = [('psistorm', psistorm), ('bloodwave', bloodwave), ('dustfall', dustfall), ('superposition', superposition),
          ('severed', severed), ('slingblade', slingblade), ('paradox', paradox), ('meltdown', meltdown)]
BATCH4 = [('atomicage', atomicage), ('hyperdrive', hyperdrive), ('epic88', epic88), ('maestro', maestro),
          ('hextech', hextech), ('stolensky', stolensky), ('drowneddeco', drowneddeco), ('neweden', neweden)]
def offworld():
    # Off world: an alien plain under a ringed planet rising, two small moons, a colony of domes and spires on the
    # grid, and a shuttle climbing away on a trail of light. A wide 1970s title.
    sc = Scene(); r = random.Random(101); hz = 860; cx = W // 2
    sc.sky(hz, low=(110, 14, 40), high=(4, 0, 6), power=2.0); sc.stars(420, hz - 40, seed=101)
    px, py, pr = cx + 120, hz - 140, 330                 # the planet, its rings
    sc.h.ellipse([px - pr - 120, py - pr - 120, px + pr + 120, py + pr + 120], fill=(110, 24, 36))
    for y in range(int(py - pr), int(hz)):
        hw = math.sqrt(max(0, pr * pr - (y - py) ** 2))
        sc.d.line([(px - hw, y), (px + hw, y)], fill=mix((120, 26, 40), (24, 4, 10), (y - py + pr) / (2 * pr)))
    for k in range(7): yy = py - pr + 60 + k * 70; hw = math.sqrt(max(0, pr * pr - (yy - py) ** 2)); sc.d.line([(px - hw, yy), (px + hw, yy)], fill=(60, 10, 22), width=6)
    sc.tube([(px + pr * math.cos(t), py + pr * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 80)], dim(ORANGE, 0.8), 2, 9)
    for k, (rx, col) in enumerate(((560, PINK), (620, RED), (680, ORANGE))):
        pts = [(px + rx * math.cos(t), py + rx * 0.16 * math.sin(t) - 30) for t in np.linspace(0, 2 * math.pi, 140)]
        back = [p for i, p in enumerate(pts) if math.sin(i / 139 * 2 * math.pi) < 0]
        front = [p for i, p in enumerate(pts) if math.sin(i / 139 * 2 * math.pi) >= 0]
        sc.tube(back, dim(col, 0.35), 1, 4); sc.tube(front, dim(col, 0.8), 2, 8)
    for mx, my, mr in ((180, 300, 30), (300, 420, 14)):   # two moons
        sc.d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(230, 170, 160)); sc.g.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(80, 40, 40))
        sc.d.ellipse([mx - mr + mr * 0.5, my - mr, mx + mr + mr * 0.5, my + mr], fill=(30, 4, 12))
    sc.d.rectangle([0, hz - 4, W, H], fill=(0, 0, 0)); sc.floor(hz)
    for x0, w, h in ((150, 120, 70), (300, 80, 50), (720, 150, 90), (900, 90, 55)):   # the colony's domes
        sc.d.pieslice([x0 - w, hz - h, x0 + w, hz + h], 180, 360, fill=(20, 4, 12))
        sc.tube([(x0 + w * math.cos(t), hz - h * math.sin(t)) for t in np.linspace(0, math.pi, 40)], dim(PINK, 0.8), 2, 7)
        for k in range(1, 4): sc.tube([(x0 + w * (k / 4) * math.cos(t), hz - h * math.sin(t)) for t in np.linspace(0.3, math.pi - 0.3, 20)], dim(PINK, 0.3), 1, 3)
    for x, h in ((470, 260), (520, 200), (600, 320), (640, 180)):  # spires
        sc.d.polygon([(x - 14, hz), (x, hz - h), (x + 14, hz)], fill=(14, 3, 8)); sc.tube([(x - 14, hz), (x, hz - h), (x + 14, hz)], dim(ORANGE, 0.8), 1, 6)
        sc.g.ellipse([x - 4, hz - h - 4, x + 4, hz - h + 4], fill=RED)
    sx, sy = 380, 520                                    # the shuttle climbing away on its trail
    trail = [(600 - (600 - sx) * (1 - (1 - t) ** 2), hz - 40 - (hz - 40 - sy) * t) for t in np.linspace(0, 1, 40)]
    sc.tube(trail, WHITE, 2, 12); sc.h.line(trail, fill=(150, 60, 60), width=40)
    sc.d.polygon([(sx - 16, sy + 10), (sx - 4, sy - 26), (sx + 8, sy + 8)], fill=(255, 220, 210)); sc.g.ellipse([sx - 20, sy - 30, sx + 12, sy + 14], fill=(160, 90, 80))
    s, a, sh = title('OFFWORLD', 'KronaOne-Regular.ttf', 92, 104, 'stripe', spacing=10)
    compose(45, sc.render(), s, a, sh, 'offworld', 'OW')

def steeltitans():
    # Two titans squaring off in the city at night: giant machines of our own design, one lit pink, one orange,
    # in fighting stances between the towers, the pink one's punch meeting the orange one's fist in a burst of
    # sparks; broken towers, smoke, the street below. A heavy condensed industrial title.
    sc = Scene(); r = random.Random(102); hz = 1080; cx = W // 2
    sc.sky(hz, low=(110, 14, 30), high=(4, 0, 4), power=1.6)
    sc.h.ellipse([cx - 300, 320, cx + 300, 760], fill=(160, 60, 60))
    for layer, (k0, dk, col) in enumerate(((0.3, 0, (14, 3, 8)), (0.6, 0, (10, 2, 5)))):   # the towers, two rows
        x = -20 + layer * 40
        while x < W + 40:
            w = r.randint(50, 110); h = r.randint(260, 640) - layer * 120
            top = hz - h; broken = r.random() < 0.25
            body = [(x, hz), (x, top + (30 if broken else 0)), (x + w * 0.5, top + (0 if not broken else r.randint(-10, 50))), (x + w, top + (50 if broken else 0)), (x + w, hz)]
            sc.d.polygon(body, fill=col); sc.tube(body[1:-1], dim(hue(x / W), 0.35 + 0.25 * layer), 1, 4)
            for wy in range(int(top + 60), hz - 20, 26):
                for wx in range(int(x + 8), int(x + w - 10), 16):
                    if r.random() < 0.3: c = mix((255, 130, 70), (255, 60, 90), r.random()); sc.d.rectangle([wx, wy, wx + 6, wy + 10], fill=dim(c, 0.5 + 0.3 * layer))
            x += w + r.randint(10, 40)
    for _ in range(6):                                 # smoke rising
        x0 = r.randint(80, 1000); 
        for j in range(8): rr = 30 + j * 14; sc.h.ellipse([x0 - rr + j * 8, 700 - j * 60 - rr, x0 + rr + j * 8, 700 - j * 60 + rr], fill=(40, 10, 14))
    for y in range(hz - 40, H): sc.d.line([(0, y), (W, y)], fill=mix((40, 8, 14), (6, 1, 3), (y - hz + 40) / (H - hz + 40)))
    for k in range(-8, 9): sc.d.line([(cx + k * 30, hz - 40), (cx + k * 140, H)], fill=dim(GRIDC, 0.4), width=1)
    def titan(px, k, d, col, eye, pose):
        # one titan in a pose: the body (pelvis, torso, head, shoulder) leaned about the hip; the arms and legs by
        # their joints, so each titan can be put in its own fighting stance
        hx_, hy_ = pose['hip']; lean = pose['lean']
        def B(x, y):                                   # a body point (hip at 0, 0) leaned and put on the hip
            return (hx_ + x * math.cos(lean) - y * math.sin(lean), hy_ + x * math.sin(lean) + y * math.cos(lean))
        L = lambda x, y: (px + d * x * k, hz - 20 + y * k)
        parts = []
        def limb(p0, p1, w0, w1):
            (x0, y0), (x1, y1) = L(*p0), L(*p1); dx, dy = x1 - x0, y1 - y0; n = math.hypot(dx, dy) or 1; nx, ny = -dy / n, dx / n
            parts.append([(x0 + nx * w0 * k, y0 + ny * w0 * k), (x1 + nx * w1 * k, y1 + ny * w1 * k), (x1 - nx * w1 * k, y1 - ny * w1 * k), (x0 - nx * w0 * k, y0 - ny * w0 * k)])
        def plate(pts, body=True): parts.append([L(*(B(*p) if body else p)) for p in pts])
        def fist(c):
            x, y = c; plate([(x - 30, y - 28), (x + 30, y - 28), (x + 32, y + 26), (x - 28, y + 28)], False)
        def foot(c, toe=1):
            x, y = c; plate([(x - 30 * toe, y), (x + 40 * toe, y), (x + 32 * toe, y - 26), (x - 26 * toe, y - 26)], False)
        hip = (hx_, hy_); bs, fs = B(-60, -185), B(80, -180)
        # behind the body: the back leg and back arm
        limb(hip, pose['bknee'], 28, 24); limb(pose['bknee'], pose['bfoot'], 22, 18); foot(pose['bfoot'], pose.get('btoe', 1))
        limb(bs, pose['belbow'], 18, 16); limb(pose['belbow'], pose['bfist'], 16, 14); fist(pose['bfist'])
        plate([(-55, -35), (60, -35), (62, 20), (-58, 20)])                             # pelvis
        plate([(-75, -30), (75, -30), (100, -170), (65, -225), (-65, -225), (-95, -170)])   # torso
        plate([(-10, -225), (60, -230), (78, -275), (40, -300), (-5, -285)])            # head
        limb(hip, pose['fknee'], 28, 24); limb(pose['fknee'], pose['ffoot'], 22, 18); foot(pose['ffoot'], pose.get('ftoe', 1))
        plate([(30, -230), (115, -210), (120, -150), (45, -140)])                       # front shoulder
        limb(fs, pose['felbow'], 20, 18); limb(pose['felbow'], pose['ffist'], 18, 16); fist(pose['ffist'])
        m = Image.new('L', (W, H)); md = ImageDraw.Draw(m)
        for q in parts: md.polygon(q, fill=255)
        sc.art.paste((12, 2, 6), (0, 0), m); sc.glow.paste((0, 0, 0), (0, 0), m); sc.halo.paste((0, 0, 0), (0, 0), m)
        for i, q in enumerate(parts): sc.tube(q, dim(col, 0.55 if i < 6 else 0.9), 2, 7, closed=True)
        for y in range(-200, -40, 26): sc.tube([L(*B(-60, y)), L(*B(80, y + 6))], dim(col, 0.35), 1, 3)   # armour lines
        vis = [L(*B(30, -268)), L(*B(76, -262)), L(*B(74, -252)), L(*B(32, -256))]
        sc.d.polygon(vis, fill=eye); sc.g.polygon(vis, fill=eye)
        e = L(*B(50, -260)); sc.h.ellipse([e[0] - 60, e[1] - 60, e[0] + 60, e[1] + 60], fill=dim(eye, 0.5))
        core = L(*B(20, -130)); sc.d.ellipse([core[0] - 16, core[1] - 16, core[0] + 16, core[1] + 16], fill=eye); sc.g.ellipse([core[0] - 26, core[1] - 26, core[0] + 26, core[1] + 26], fill=dim(eye, 0.8))
        return L(*pose['ffist'])
    lunge = dict(hip=(0, -240), lean=0.4, bknee=(-120, -125), bfoot=(-260, 0), fknee=(130, -160), ffoot=(160, 0),
                 felbow=(290, -405), ffist=(440, -455), belbow=(-70, -330), bfist=(40, -290))      # a lunging straight punch
    guard = dict(hip=(0, -300), lean=-0.22, bknee=(-70, -160), bfoot=(-130, 0), fknee=(110, -255), ffoot=(100, -110), ftoe=1,
                 felbow=(150, -410), ffist=(190, -560), belbow=(-190, -390), bfist=(-150, -580))  # blocking high, knee up, the other fist cocked
    f1 = titan(230, 1.05, 1, PINK, (255, 120, 180), lunge)
    titan(880, 1.05, -1, ORANGE, (255, 150, 70), guard)
    f2 = (880 - 170 * 1.05, hz - 20 - 470 * 1.05)        # the orange forearm, where the punch lands
    hx, hy = (f1[0] + f2[0]) / 2, (f1[1] + f2[1]) / 2   # the clash
    sc.h.ellipse([hx - 200, hy - 200, hx + 200, hy + 200], fill=(170, 70, 70))
    sc.g.ellipse([hx - 18, hy - 18, hx + 18, hy + 18], fill=WHITE); sc.d.ellipse([hx - 10, hy - 10, hx + 10, hy + 10], fill=WHITE)
    for k in range(10):
        ang = r.uniform(0, 2 * math.pi); L_ = r.randint(90, 220)
        sc.tube(bolt(r, hx, hy, hx + L_ * math.cos(ang), hy + L_ * math.sin(ang), 5, 16), mix(WHITE, hue(r.random()), 0.4), 1, 5)
    for _ in range(80):                                # sparks flying
        ang = r.uniform(0, 2 * math.pi); d_ = r.uniform(20, 320); x, y = hx + d_ * math.cos(ang), hy + d_ * math.sin(ang) * 0.8 + d_ * d_ / 900
        sc.t.ellipse([x - 2, y - 2, x + 2, y + 2], fill=mix(WHITE, ORANGE, r.random()))
    x = -30                                            # low buildings in front, round the titans' feet
    while x < W + 30:
        w = r.randint(60, 120); h = r.randint(70, 170); top = H - 40 - h
        sc.d.rectangle([x, top, x + w, H], fill=(6, 1, 3)); sc.glow.paste((0, 0, 0), (x, top, x + w, H)); sc.halo.paste((0, 0, 0), (x, top, x + w, H))
        sc.tube([(x, top), (x + w, top)], dim(hue(x / W), 0.5), 1, 4)
        for wy in range(top + 14, H - 50, 22):
            for wx in range(x + 8, x + w - 10, 16):
                if r.random() < 0.35: sc.d.rectangle([wx, wy, wx + 6, wy + 9], fill=(150, 60, 40))
        x += w + r.randint(6, 20)
    for _ in range(30):                                # debris on the street
        x, y = r.randint(0, W), r.randint(hz - 10, H - 20); w = r.randint(8, 26)
        sc.d.polygon([(x, y), (x + w, y - r.randint(3, 10)), (x + w + 4, y + 6), (x + 2, y + 8)], fill=(20, 4, 8))
    s, a, sh = title('STEEL TITANS', 'Teko%5Bwght%5D.ttf', 150, 70, 'metal', spacing=6, variation=[600])
    compose(46, sc.render(), s, a, sh, 'steeltitans', 'ST')

def wickedgame():
    # A vast walled maze seen from above at dusk: towering walls (a maze of our own, made by a random walk) running
    # out to the horizon round a grassy clearing in the middle, a fire glowing there by a lookout post, one great door
    # in the clearing's wall standing open with light spilling into the corridors and a runner heading out; ivy on the
    # nearest walls. The title in a maze typeface.
    sc = Scene(); r = random.Random(103); cx = W // 2; hzY = 300
    sc.sky(hzY + 40, low=(160, 40, 30), high=(14, 2, 8), power=1.4)
    for y in range(hzY, H): sc.d.line([(0, y), (W, y)], fill=mix((30, 8, 10), (6, 1, 3), (y - hzY) / (H - hzY)))
    N, R, D, Hc, f, wallH = 25, 10.0, 1.9, 7.0, 290.0, 2.0
    cell = 2 * R / N
    def S(u, v, h=0.0):                                # ground (u across, v away, both -R..R) to the screen
        z = D + (v + R) * 1.0
        return (cx + f * u / z, hzY + f * (Hc - h) / z)
    # the maze: a random walk carving passages, the middle 7 x 7 cells left open as the clearing
    lo, hi = N // 2 - 3, N // 2 + 3
    walls = {}
    for i in range(N):
        for j in range(N):
            walls[(i, j, 'E')] = i < N - 1; walls[(i, j, 'N')] = j < N - 1
    seen = set(); stack = [(0, 0)]; seen.add((0, 0))
    inClear = lambda i, j: lo <= i <= hi and lo <= j <= hi
    for i in range(lo, hi + 1):
        for j in range(lo, hi + 1): seen.add((i, j))
    while stack:
        i, j = stack[-1]
        nb = [(i + di, j + dj) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= i + di < N and 0 <= j + dj < N and (i + di, j + dj) not in seen]
        if not nb: stack.pop(); continue
        ni, nj = r.choice(nb); seen.add((ni, nj)); stack.append((ni, nj))
        if ni != i: walls[(min(i, ni), j, 'E')] = False
        else: walls[(i, min(j, nj), 'N')] = False
    for i in range(lo, hi + 1):                        # the clearing open inside, walled round
        for j in range(lo, hi + 1):
            if i < hi: walls[(i, j, 'E')] = False
            if j < hi: walls[(i, j, 'N')] = False
    mid = N // 2; doors = [(mid, lo - 1, 'N'), (mid, hi, 'N'), (lo - 1, mid, 'E'), (hi, mid, 'E')]
    for dd in doors: walls[dd] = False                 # the four doors' gaps
    for i in range(lo, hi + 1):
        walls[(i, lo - 1, 'N')] = walls.get((i, lo - 1, 'N'), True) if (i, lo - 1, 'N') not in doors else False
    segs = []
    for (i, j, side), on in walls.items():
        if not on: continue
        if side == 'E': segs.append(((i + 1) * cell - R, j * cell - R, (i + 1) * cell - R, (j + 1) * cell - R))
        else: segs.append((i * cell - R, (j + 1) * cell - R, (i + 1) * cell - R, (j + 1) * cell - R))
    segs += [(-R, -R, R, -R), (-R, R, R, R), (-R, -R, -R, R), (R, -R, R, R)]
    # the clearing's grass, its fire and lookout
    g0, g1 = lo * cell - R, (hi + 1) * cell - R
    gr = [S(g0, g0), S(g1, g0), S(g1, g1), S(g0, g1)]
    sc.d.polygon(gr, fill=(50, 14, 22))
    for k in range(1, 14): t = k / 14; sc.d.line([S(g0 + (g1 - g0) * t, g0), S(g0 + (g1 - g0) * t, g1)], fill=(70, 20, 30), width=1)
    fx, fy = S(0.3, 0.6); sc.h.ellipse([fx - 120, fy - 80, fx + 120, fy + 60], fill=(200, 80, 30)); sc.g.ellipse([fx - 8, fy - 10, fx + 8, fy + 4], fill=(255, 150, 60)); sc.d.ellipse([fx - 4, fy - 8, fx + 4, fy + 2], fill=(255, 220, 160))
    lx, ly = S(-1.6, 1.4); lt = S(-1.6, 1.4, 1.4)
    sc.tube([(lx - 6, ly), (lt[0] - 3, lt[1]), (lt[0] + 3, lt[1]), (lx + 6, ly)], dim(ORANGE, 0.7), 1, 4)
    sc.tube([(lt[0] - 12, lt[1]), (lt[0] + 12, lt[1]), (lt[0], lt[1] - 12)], dim(ORANGE, 0.8), 1, 4, closed=True)
    # the open door nearest us: light spilling out down the corridor
    du = (mid + 0.5) * cell - R; dv = lo * cell - R
    beam = [S(du - cell * 0.5, dv), S(du + cell * 0.5, dv), S(du + cell * 0.5, dv - cell * 4), S(du - cell * 0.5, dv - cell * 4)]
    sc.h.polygon(beam, fill=(200, 110, 60)); sc.d.polygon(beam, fill=(120, 50, 30))
    # the walls, far to near
    segs.sort(key=lambda q: -((q[1] + q[3]) / 2))
    for (u0, v0, u1, v1) in segs:
        b0, b1, t0, t1 = S(u0, v0), S(u1, v1), S(u0, v0, wallH), S(u1, v1, wallH)
        near = 1 - ((v0 + v1) / 2 + R) / (2 * R)
        sc.d.polygon([b0, b1, t1, t0], fill=mix((26, 6, 10), (80, 22, 26), near))
        if near > 0.4:
            for q in (0.25, 0.5, 0.75): sc.d.line([(b0[0] + (t0[0] - b0[0]) * q, b0[1] + (t0[1] - b0[1]) * q), (b1[0] + (t1[0] - b1[0]) * q, b1[1] + (t1[1] - b1[1]) * q)], fill=mix((26, 6, 10), (110, 34, 34), near), width=1)
        col = hue((u0 + u1) / (4 * R) + 0.5)
        sc.tube([t0, t1], dim(col, 0.35 + 0.6 * near), 1 + int(near * 2), 3 + int(near * 6))
        if near > 0.55:
            for (x, y0), (_, y1) in ((b0, t0), (b1, t1)): sc.d.line([(x, y0), (x, y1)], fill=dim(col, 0.4), width=1)
            if r.random() < 0.6:                       # ivy
                for _ in range(3):
                    t = r.random(); x = b0[0] + (b1[0] - b0[0]) * t; ytop = t0[1] + (t1[1] - t0[1]) * t; ybot = b0[1] + (b1[1] - b0[1]) * t
                    L = r.uniform(0.3, 0.8) * (ybot - ytop)
                    pts = [(x + 4 * math.sin(j * 0.7), ytop + j * L / 10) for j in range(11)]
                    sc.d.line(pts, fill=dim(PINK, 0.5), width=2)
                    for px_, py_ in pts[1::2]: sc.d.ellipse([px_ - 3, py_ - 2, px_ + 3, py_ + 2], fill=dim(PINK, 0.6))
    # the door itself, swung open, and the runner heading out
    dl, dr = S(du - cell * 0.5, dv), S(du - cell * 0.5, dv, wallH)
    sc.tube([dl, dr], WHITE, 2, 10); sc.tube([S(du + cell * 0.5, dv), S(du + cell * 0.5, dv, wallH)], WHITE, 2, 10)
    rx, ry = S(du, dv - cell * 2.2)
    sc.d.ellipse([rx - 4, ry - 22, rx + 4, ry - 14], fill=(0, 0, 0)); sc.d.line([(rx, ry - 14), (rx + 2, ry - 4)], fill=(0, 0, 0), width=5)
    sc.d.line([(rx + 2, ry - 4), (rx - 4, ry + 4)], fill=(0, 0, 0), width=3); sc.d.line([(rx + 2, ry - 4), (rx + 8, ry + 2)], fill=(0, 0, 0), width=3)
    for k in range(5): sc.h.rectangle([0, hzY + k * 16, W, hzY + 8 + k * 16], fill=(70, 20, 30))   # haze at the far end
    s, a, sh = title('WICKED GAME', 'RubikMaze-Regular.ttf', 118, 86, 'metal', spacing=4)
    compose(47, sc.render(), s, a, sh, 'wickedgame', 'WG')

def ronin():
    # Feudal Japan: a castle keep on its stone base against a vast red sun, cranes flying across it,
    # a mountain behind, a village of tiled roofs and lanterns below the keep, a torii gate standing
    # in the bay among curling woodblock waves, a foreign ship's sails with its lanterns lit, a cherry branch with
    # petals falling; on the hill a lone swordsman by a stone lantern and a windswept pine, plain war banners behind
    # him. Nothing from any one film or series. A brush-cut title.
    sc = Scene(); r = random.Random(104); hz = 860; cx = W // 2
    sc.sky(hz, low=(170, 40, 30), high=(16, 2, 8), power=1.5)
    sun = (cx - 40, 520, 250)
    sc.h.ellipse([sun[0] - 420, sun[1] - 420, sun[0] + 420, sun[1] + 420], fill=(140, 30, 20))
    sc.d.ellipse([sun[0] - sun[2], sun[1] - sun[2], sun[0] + sun[2], sun[1] + sun[2]], fill=(235, 50, 40)); sc.g.ellipse([sun[0] - sun[2], sun[1] - sun[2], sun[0] + sun[2], sun[1] + sun[2]], fill=(80, 10, 6))
    for k in range(4): y = 440 + k * 70; sc.d.line([(0, y), (W, y + 10)], fill=mix((16, 2, 8), (170, 40, 30), (y / hz) ** 1.5), width=6)   # thin clouds over the sun
    for k, (bx, by, s_) in enumerate(((560, 330, 1.9), (680, 380, 1.6), (470, 410, 1.4), (760, 450, 1.2), (390, 470, 1.0))):   # cranes across the sun
        P = lambda pts: [(bx + x * s_, by + y * s_) for x, y in pts]
        sc.d.polygon(P([(-46, -18), (-10, 0), (0, -4), (10, 0), (46, -22), (14, 6), (0, 8), (-14, 6)]), fill=(10, 1, 4))
        sc.d.line(P([(0, 0), (-30, 10), (-44, 8)]), fill=(10, 1, 4), width=max(2, int(3 * s_)))   # neck
        sc.d.line(P([(0, 4), (34, 12)]), fill=(10, 1, 4), width=2)                                # legs
        sc.g.point(P([(-44, 8)])[0], fill=RED)
    mtn = [(80, hz), (430, 470), (470, 455), (520, 470), (900, hz)]
    sc.d.polygon(mtn, fill=(40, 6, 12)); sc.tube(mtn[:4] + [(900, hz)], dim(PINK, 0.5), 1, 5)
    sc.tube([(410, 500), (450, 490), (470, 512), (500, 492), (540, 505)], dim(WHITE, 0.6), 1, 4)
    for y in range(hz, H): sc.d.line([(0, y), (W, y)], fill=mix((50, 10, 14), (6, 1, 3), (y - hz) / (H - hz)))
    for k in range(10): y = hz + 12 + k * 14; sc.d.line([(560, y), (W, y)], fill=dim(ORANGE, 0.25 - 0.02 * k), width=1)   # the bay
    tx0, tbase = 690, hz + 50                          # the torii gate standing in the bay
    for lx in (tx0 - 50, tx0 + 50): sc.d.rectangle([lx - 7, tbase - 150, lx + 7, tbase], fill=(200, 30, 30)); sc.g.rectangle([lx - 7, tbase - 150, lx + 7, tbase], fill=(120, 10, 10))
    sc.d.rectangle([tx0 - 72, tbase - 132, tx0 + 72, tbase - 122], fill=(200, 30, 30))
    kas = [(tx0 - 96, tbase - 168), (tx0 - 70, tbase - 156), (tx0 + 70, tbase - 156), (tx0 + 96, tbase - 168), (tx0 + 88, tbase - 150), (tx0 - 88, tbase - 150)]
    sc.d.polygon(kas, fill=(220, 40, 34)); sc.g.polygon(kas, fill=(140, 16, 12)); sc.tube(kas, ORANGE, 1, 6, closed=True)
    for k in range(6): y = tbase + 6 + k * 8; sc.d.line([(tx0 - 60 + k * 3, y), (tx0 + 60 - k * 3, y)], fill=dim((200, 30, 30), 0.5 - 0.07 * k), width=3)   # its reflection
    for k in range(9):                                 # woodblock waves curling in the bay
        wx, wy = 590 + k * 62, hz + 92 + (k % 2) * 22
        sc.tube([(wx - 30, wy + 10), (wx - 10, wy - 6), (wx + 10, wy - 10)] + [(wx + 14 + 10 * math.cos(t), wy + 2 + 10 * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi * 1.1, 12)], dim(PINK, 0.6), 1, 4)
        for j in range(3): sc.g.point((wx + 2 + j * 6, wy - 12 - j * 2), fill=WHITE)
    shx, shy = 880, hz + 10                            # the foreign ship
    sc.d.polygon([(shx - 100, shy - 10), (shx + 90, shy - 10), (shx + 70, shy + 20), (shx - 80, shy + 20)], fill=(8, 1, 3))
    for mxp, hgt in ((-50, 170), (10, 200), (60, 140)):
        sc.tube([(shx + mxp, shy - 10), (shx + mxp, shy - 10 - hgt)], dim(ORANGE, 0.6), 1, 4)
        for j in range(2):
            y0 = shy - 10 - hgt + 20 + j * hgt * 0.42; sw = 34 - j * 4
            sc.d.polygon([(shx + mxp - sw, y0), (shx + mxp + sw, y0), (shx + mxp + sw + 6, y0 + hgt * 0.34), (shx + mxp - sw - 6, y0 + hgt * 0.34)], fill=(30, 8, 10))
            sc.tube([(shx + mxp - sw, y0), (shx + mxp + sw, y0), (shx + mxp + sw + 6, y0 + hgt * 0.34), (shx + mxp - sw - 6, y0 + hgt * 0.34)], dim(WHITE, 0.45), 1, 3, closed=True)
    for lx in (shx - 70, shx - 10, shx + 50): sc.g.ellipse([lx - 4, shy - 2, lx + 4, shy + 6], fill=(255, 150, 60)); sc.d.ellipse([lx - 2, shy, lx + 2, shy + 4], fill=(255, 220, 160))
    sc.d.line([(shx - 40, shy + 26), (shx + 30, shy + 30)], fill=dim(ORANGE, 0.4), width=2)
    kx, base = 330, hz + 40                            # the castle keep
    sc.d.polygon([(kx - 170, base), (kx - 130, base - 120), (kx + 130, base - 120), (kx + 170, base)], fill=(18, 4, 8))
    for j in range(5): sc.d.line([(kx - 165 + j * 4, base - j * 24), (kx + 165 - j * 4, base - j * 24)], fill=(40, 10, 12), width=1)
    y = base - 120
    for tier, (w, h) in enumerate(((120, 80), (96, 70), (74, 62), (52, 56))):
        sc.d.rectangle([kx - w + 20, y - h, kx + w - 20, y], fill=(14, 3, 6))
        for wx in range(-w + 40, w - 20, 26): sc.d.rectangle([kx + wx, y - h + 22, kx + wx + 10, y - h + 40], fill=(255, 130, 60)); sc.g.rectangle([kx + wx, y - h + 22, kx + wx + 10, y - h + 40], fill=(90, 30, 10))
        roof = [(kx - w - 18, y - h + 6), (kx - w + 26, y - h - 14), (kx + w - 26, y - h - 14), (kx + w + 18, y - h + 6)]
        sc.d.polygon(roof + [(kx + w - 10, y - h - 4), (kx - w + 10, y - h - 4)], fill=(22, 4, 8)); sc.tube(roof, ORANGE if tier % 2 == 0 else RED, 2, 8)
        y -= h + 14
    sc.tube([(kx - 20, y + 14), (kx, y - 10), (kx + 20, y + 14)], ORANGE, 2, 8)
    for row in range(3):                               # the village below the keep: tiled roofs and lanterns
        for k in range(7 - row):
            vx_ = 40 + k * 78 + row * 30 + r.randint(-8, 8); vy_ = base + 30 + row * 46; w = r.randint(28, 40)
            sc.d.rectangle([vx_ - w + 8, vy_ - 18, vx_ + w - 8, vy_ + 20], fill=(12, 2, 5))
            roof = [(vx_ - w - 6, vy_ - 14), (vx_ - w + 8, vy_ - 30), (vx_ + w - 8, vy_ - 30), (vx_ + w + 6, vy_ - 14)]
            sc.d.polygon(roof, fill=(20, 4, 8)); sc.tube(roof, dim(hue(k / 7), 0.6), 1, 4)
            if r.random() < 0.6: sc.d.rectangle([vx_ - 6, vy_ - 6, vx_ + 4, vy_ + 6], fill=(255, 140, 60)); sc.g.rectangle([vx_ - 6, vy_ - 6, vx_ + 4, vy_ + 6], fill=(110, 40, 10))
            if r.random() < 0.3: sc.d.ellipse([vx_ + w - 14, vy_ - 10, vx_ + w - 4, vy_ + 4], fill=(255, 60, 50)); sc.g.ellipse([vx_ + w - 18, vy_ - 14, vx_ + w, vy_ + 8], fill=(160, 20, 16))
    br = [(-20, 160), (80, 190), (180, 200), (260, 240), (330, 250)]      # the cherry branch
    sc.tube(br, (60, 10, 20), 6, 2); sc.d.line(br, fill=(20, 4, 8), width=8)
    for _ in range(90):
        bx, by = r.choice(br); x, y = bx + r.randint(-40, 60), by + r.randint(-30, 50)
        sc.d.ellipse([x - 7, y - 6, x + 7, y + 6], fill=dim(PINK, r.uniform(0.6, 1))); sc.g.ellipse([x - 4, y - 4, x + 4, y + 4], fill=dim(PINK, 0.6))
    for _ in range(40): x, y = r.randint(100, 1000), r.randint(260, 1100); sc.d.ellipse([x - 4, y - 3, x + 4, y + 3], fill=dim(PINK, 0.7))
    hill = [(560, H), (640, 1070), (760, 1030), (900, 1050), (1100, 1010), (1100, H)]
    sc.d.polygon(hill, fill=(4, 1, 2)); sc.tube(hill[1:-1], dim(RED, 0.6), 1, 5)
    for bx, top, col in ((640, 800, RED), (690, 830, ORANGE)):   # plain war banners behind him
        sc.d.line([(bx, 1050), (bx, top)], fill=(10, 1, 4), width=4); sc.d.line([(bx, top + 4), (bx + 34, top + 4)], fill=(10, 1, 4), width=3)
        flag = [(bx + 2, top + 6), (bx + 34, top + 6), (bx + 32, top + 190), (bx + 2, top + 186)]
        sc.d.polygon(flag, fill=dim(col, 0.45)); sc.tube(flag, col, 1, 6, closed=True)
        for k in range(3): sc.d.line([(bx + 4, top + 50 + k * 50), (bx + 31, top + 50 + k * 50)], fill=dim(col, 0.8), width=2)
    sc.d.line([(1080, 1015), (1040, 940), (1050, 880), (990, 830)], fill=(8, 1, 3), width=14, joint='curve')   # a windswept pine
    for px_, py_, w in ((990, 830, 70), (1050, 870, 56), (950, 880, 50), (1040, 935, 44)):
        sc.d.ellipse([px_ - w, py_ - 16, px_ + w, py_ + 12], fill=(8, 1, 3)); sc.tube([(px_ - w + 10, py_ - 12), (px_ + w - 10, py_ - 14)], dim(PINK, 0.5), 1, 4)
    lx, ly = 960, 1030                                 # a stone lantern
    sc.d.rectangle([lx - 26, ly - 12, lx + 26, ly], fill=(10, 2, 4)); sc.d.rectangle([lx - 8, ly - 70, lx + 8, ly - 12], fill=(10, 2, 4))
    sc.d.rectangle([lx - 20, ly - 108, lx + 20, ly - 70], fill=(10, 2, 4)); sc.d.rectangle([lx - 10, ly - 100, lx + 10, ly - 78], fill=(255, 150, 60)); sc.g.rectangle([lx - 12, ly - 102, lx + 12, ly - 76], fill=(200, 80, 20))
    roof = [(lx - 36, ly - 104), (lx - 12, ly - 128), (lx + 12, ly - 128), (lx + 36, ly - 104)]
    sc.d.polygon(roof, fill=(10, 2, 4)); sc.tube(roof, dim(ORANGE, 0.7), 1, 4); sc.h.ellipse([lx - 90, ly - 180, lx + 90, ly - 20], fill=(120, 40, 10))
    fx, fy, k = 790, 1034, 1.6                         # the swordsman
    P = lambda pts: [(fx + x * k, fy + y * k) for x, y in pts]
    sc.d.polygon(P([(-26, 0), (-14, -70), (-10, -92), (12, -92), (18, -70), (32, 0)]), fill=(0, 0, 0))
    sc.d.ellipse([fx - 9 * k, fy - 112 * k, fx + 11 * k, fy - 90 * k], fill=(0, 0, 0)); sc.d.polygon(P([(-30, -104), (32, -104), (1, -124)]), fill=(0, 0, 0))   # the hat
    sc.halo.paste((0, 0, 0), (int(fx - 50 * k), int(fy - 125 * k), int(fx + 50 * k), fy))
    sc.tube(P([(14, -60), (90, -110)]), WHITE, 2, 7)  # the blade
    sc.g.line(P([(-26, 0), (-14, -70), (-10, -92)]), fill=PINK, width=3); sc.g.line(P([(-30, -104), (1, -124), (32, -104)]), fill=dim(ORANGE, 0.8), width=2)
    s, a, sh = title('RONIN', 'Shojumaru-Regular.ttf', 140, 84, 'carved', spacing=18)
    compose(48, sc.render(), s, a, sh, 'ronin', 'RN')

def nightreign():
    # A vampire's castle: gothic towers on a cliff against a full moon, windows and a great rose window burning
    # blood red, bats swarming across the moon, red mist in the valley, a winding road up to the gate; below, a
    # graveyard with a coffin standing open and glowing; battlements in front (the owner took the caped figure off
    # them). A gothic title.
    sc = Scene(); r = random.Random(105); hz = 900; cx = W // 2
    sc.sky(hz, low=(80, 6, 20), high=(4, 0, 4), power=1.6); sc.stars(200, 600, seed=105)
    mx, my, mr = cx + 60, 470, 230
    sc.h.ellipse([mx - 400, my - 400, mx + 400, my + 400], fill=(120, 40, 50))
    sc.d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(235, 150, 150)); sc.g.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(70, 20, 24))
    for _ in range(14): x, y, rr = mx + r.randint(-150, 150), my + r.randint(-150, 150), r.randint(10, 34); sc.d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(210, 125, 130))
    cliff = [(0, H), (0, 900), (160, 860), (260, 780), (340, 760), (760, 760), (840, 800), (980, 900), (W, 940), (W, H)]
    sc.d.polygon(cliff, fill=(8, 1, 3)); sc.tube(cliff[1:-1], dim(RED, 0.6), 1, 5)
    def tower(x, w, h, base):
        sc.d.rectangle([x - w, base - h, x + w, base], fill=(10, 1, 4))
        sc.d.polygon([(x - w - 8, base - h), (x, base - h - w * 3.2), (x + w + 8, base - h)], fill=(10, 1, 4))
        sc.tube([(x - w - 8, base - h), (x, base - h - w * 3.2), (x + w + 8, base - h)], dim(ORANGE, 0.7), 1, 5)
        sc.tube([(x - w, base - h), (x - w, base)], dim(RED, 0.5), 1, 4); sc.tube([(x + w, base - h), (x + w, base)], dim(RED, 0.5), 1, 4)
        for k in range(int(h / 70)):
            yy = base - h + 30 + k * 70
            sc.d.rectangle([x - 5, yy, x + 5, yy + 26], fill=(255, 40, 50)); sc.d.pieslice([x - 5, yy - 5, x + 5, yy + 5], 180, 360, fill=(255, 40, 50)); sc.g.rectangle([x - 5, yy, x + 5, yy + 26], fill=(150, 6, 16))
    for x, w, h in ((380, 30, 300), (460, 22, 380), (640, 22, 360), (720, 32, 280), (300, 20, 200), (800, 20, 210)): tower(x, w, h, 770)
    sc.d.rectangle([420, 560, 680, 770], fill=(12, 2, 5))                        # the great hall
    sc.d.polygon([(410, 560), (550, 440), (690, 560)], fill=(12, 2, 5)); sc.tube([(410, 560), (550, 440), (690, 560)], ORANGE, 2, 7)
    rx, ry, rr = 550, 600, 50                                                    # the rose window
    sc.d.ellipse([rx - rr, ry - rr, rx + rr, ry + rr], fill=(200, 20, 30)); sc.g.ellipse([rx - rr, ry - rr, rx + rr, ry + rr], fill=(200, 10, 20))
    for k in range(12): t = k / 12 * 2 * math.pi; sc.d.line([(rx, ry), (rx + rr * math.cos(t), ry + rr * math.sin(t))], fill=(40, 4, 8), width=3)
    sc.tube(circle(rx, ry, rr, 60), ORANGE, 2, 8); sc.tube(circle(rx, ry, rr * 0.45, 40), dim(ORANGE, 0.7), 1, 4)
    sc.d.rectangle([530, 700, 570, 770], fill=(255, 80, 40)); sc.d.pieslice([530, 680, 570, 720], 180, 360, fill=(255, 80, 40)); sc.g.rectangle([530, 690, 570, 770], fill=(140, 20, 10))
    road = [(550, 772), (620, 820), (500, 880), (700, 960), (420, 1060), (620, H)]
    sc.tube(road, dim(ORANGE, 0.45), 2, 6)
    for k in range(5): sc.h.rectangle([0, 860 + k * 50, W, 880 + k * 50], fill=(90, 8, 20))   # red mist
    sc.h.ellipse([mx - mr - 60, my - mr - 60, mx + mr + 60, my + mr + 60], fill=(120, 10, 24))
    for _ in range(140):                                                         # bats streaming from the spires
        t = r.random(); x = 470 + t * 560 + r.gauss(0, 40); y = 330 - t * 160 + r.gauss(0, 50) + 80 * math.sin(t * 6)
        s_ = 6 + 10 * t
        sc.d.polygon([(x - s_, y - s_ * 0.3), (x - s_ * 0.4, y), (x, y - s_ * 0.2), (x + s_ * 0.4, y), (x + s_, y - s_ * 0.3), (x, y + s_ * 0.3)], fill=(0, 0, 0))
    # the graveyard below the cliff, a coffin standing open
    for x, y, kind in ((640, 1150, 'stone'), (720, 1120, 'cross'), (820, 1160, 'stone'), (900, 1110, 'cross'), (980, 1170, 'stone'), (1050, 1120, 'cross'), (760, 1210, 'cross'), (600, 1220, 'stone')):
        if kind == 'stone':
            g_ = [(x - 22, y), (x - 22, y - 50), (x - 12, y - 64), (x + 12, y - 64), (x + 22, y - 50), (x + 22, y)]
            sc.d.polygon(g_, fill=(10, 2, 4)); sc.tube(g_, dim(PINK, 0.45), 1, 3)
        else:
            sc.d.rectangle([x - 5, y - 80, x + 5, y], fill=(10, 2, 4)); sc.d.rectangle([x - 22, y - 62, x + 22, y - 52], fill=(10, 2, 4))
            sc.tube([(x, y), (x, y - 80)], dim(ORANGE, 0.45), 1, 3); sc.tube([(x - 22, y - 57), (x + 22, y - 57)], dim(ORANGE, 0.45), 1, 3)
    cfx, cfy = 860, 1240                                # the open coffin, propped up, glowing red inside
    coffin = [(cfx - 34, cfy), (cfx - 48, cfy - 120), (cfx - 26, cfy - 170), (cfx + 26, cfy - 170), (cfx + 48, cfy - 120), (cfx + 34, cfy)]
    sc.d.polygon(coffin, fill=(200, 20, 36)); sc.g.polygon(coffin, fill=(170, 10, 24)); sc.tube(coffin, ORANGE, 2, 7, closed=True)
    sc.h.ellipse([cfx - 160, cfy - 220, cfx + 160, cfy + 40], fill=(180, 20, 30))
    lid = [(cfx + 40, cfy + 4), (cfx + 70, cfy - 110), (cfx + 64, cfy - 166), (cfx + 100, cfy - 150), (cfx + 120, cfy - 100), (cfx + 106, cfy + 10)]
    sc.d.polygon(lid, fill=(16, 3, 6)); sc.tube(lid, dim(RED, 0.8), 1, 5, closed=True)
    # the battlements in front
    bat = [(0, H), (0, 1050)]
    for k in range(6): x0 = k * 90; bat += [(x0, 1050), (x0, 1020), (x0 + 50, 1020), (x0 + 50, 1050)]
    bat += [(540, 1050), (560, H)]
    sc.d.polygon(bat, fill=(5, 1, 2)); sc.tube(bat[1:-1], dim(RED, 0.7), 1, 5)
    for gl in (sc.glow, sc.halo): gl.paste((0, 0, 0), (0, 1020, 560, H))
    s, a, sh = title('NIGHT REIGN', 'PirataOne-Regular.ttf', 140, 70, 'carved', spacing=4)
    compose(49, sc.render(), s, a, sh, 'nightreign', 'NG')

def sunthrone():
    # An Afrofuturist kingdom: a throne on a stepped dais under a great sun disc patterned like woven cloth, towers
    # with flared crowns either side, acacia trees on the savanna, a maglev track arcing across. A geometric title.
    sc = Scene(); r = random.Random(106); hz = 860; cx = W // 2
    sc.sky(hz, low=(190, 60, 24), high=(30, 4, 10), power=1.3)
    sx, sy, sr = cx, 520, 270
    sc.h.ellipse([sx - 480, sy - 480, sx + 480, sy + 480], fill=(130, 30, 12))
    sc.d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(230, 60, 30)); sc.g.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(60, 10, 4))
    for ring in range(4):                              # the sun's woven pattern
        rr = sr - 30 - ring * 55; n = 18 + ring * -3
        for k in range(n):
            t = k / n * 2 * math.pi + ring * 0.3
            a0 = (sx + rr * math.cos(t), sy + rr * math.sin(t)); a1 = (sx + (rr - 40) * math.cos(t + math.pi / n), sy + (rr - 40) * math.sin(t + math.pi / n)); a2 = (sx + rr * math.cos(t + 2 * math.pi / n), sy + rr * math.sin(t + 2 * math.pi / n))
            sc.d.polygon([a0, a1, a2], fill=(170, 24, 30) if (k + ring) % 2 else (250, 100, 44))
    for k in range(24): t = k / 24 * 2 * math.pi; sc.tube([(sx + (sr + 14) * math.cos(t), sy + (sr + 14) * math.sin(t)), (sx + (sr + 60 + 30 * (k % 2)) * math.cos(t), sy + (sr + 60 + 30 * (k % 2)) * math.sin(t))], ORANGE, 2, 8)
    sc.tube(circle(sx, sy, sr, 100), WHITE, 2, 10)
    for side in (-1, 1):                               # the towers
        for x, h, w in ((cx + side * 400, 520, 46), (cx + side * 500, 380, 34)):
            body = [(x - w * 0.6, hz), (x - w * 0.4, hz - h), (x - w * 1.2, hz - h - 50), (x + w * 1.2, hz - h - 50), (x + w * 0.4, hz - h), (x + w * 0.6, hz)]
            sc.d.polygon(body, fill=(20, 4, 8)); sc.tube(body, dim(ORANGE, 0.85), 2, 7)
            for k in range(int(h / 40)): sc.d.line([(x - w * 0.4, hz - 30 - k * 40), (x + w * 0.4, hz - 30 - k * 40)], fill=(255, 110, 50), width=2)
            sc.g.ellipse([x - 6, hz - h - 70, x + 6, hz - h - 58], fill=PINK)
    track = [(cx + 700 * math.cos(t), hz - 60 - 280 * math.sin(t)) for t in np.linspace(0.05, math.pi - 0.05, 80)]
    sc.tube(track, dim(PINK, 0.8), 2, 7)
    t0 = 0.6; tr = [(cx + 700 * math.cos(t), hz - 60 - 280 * math.sin(t)) for t in np.linspace(t0, t0 + 0.25, 10)]
    sc.tube(tr, WHITE, 6, 14)
    for y in range(hz, H): sc.d.line([(0, y), (W, y)], fill=mix((90, 30, 12), (10, 3, 2), (y - hz) / (H - hz)))
    for x, s_ in ((150, 1.0), (930, 0.8), (60, 0.6)):  # acacia trees
        sc.d.line([(x, hz + 40), (x + 6 * s_, hz - 60 * s_)], fill=(8, 2, 3), width=int(12 * s_))
        for bx in (-60, -20, 30, 70): sc.d.line([(x + 6 * s_, hz - 50 * s_), (x + bx * s_, hz - 84 * s_)], fill=(8, 2, 3), width=int(6 * s_))
        sc.d.ellipse([x - 100 * s_, hz - 110 * s_, x + 110 * s_, hz - 78 * s_], fill=(8, 2, 3))
        sc.tube([(x - 100 * s_ + 10, hz - 100 * s_), (x + 110 * s_ - 10, hz - 104 * s_)], dim(ORANGE, 0.5), 1, 4)
    steps = 5                                          # the dais and its throne
    for k in range(steps):
        w = 360 - k * 50; y = H - 120 - k * 34
        sc.d.polygon([(cx - w, y + 34), (cx - w + 20, y), (cx + w - 20, y), (cx + w, y + 34)], fill=(16, 4, 6)); sc.tube([(cx - w + 20, y), (cx + w - 20, y)], hue(k / 4), 2, 7)
    ty = H - 120 - steps * 34
    th = [(cx - 70, ty), (cx - 70, ty - 120), (cx - 100, ty - 200), (cx - 40, ty - 160), (cx, ty - 230), (cx + 40, ty - 160), (cx + 100, ty - 200), (cx + 70, ty - 120), (cx + 70, ty)]
    sc.d.polygon(th, fill=(10, 2, 4)); sc.tube(th, ORANGE, 3, 10)
    sc.g.ellipse([cx - 10, ty - 196, cx + 10, ty - 176], fill=WHITE)
    s, a, sh = title('SUNTHRONE', 'Tektur%5Bwdth,wght%5D.ttf', 112, 90, 'stripe', spacing=8, variation=[100, 800])
    compose(50, sc.render(), s, a, sh, 'sunthrone', 'SU')

def gameover():
    # A pixel world: stepped hills and blocky clouds, coins in the air, a life bar of hearts, a pixel amp stack and an
    # electric guitar standing on the ground, a treasure chest, a castle far off. The title in a pixel font.
    sc = Scene(); r = random.Random(107); P = 12; hz = 900
    sc.sky(hz, low=(120, 20, 50), high=(20, 2, 14), power=1.2)
    def px(x, y, col, glow=False):
        sc.d.rectangle([x * P, y * P, x * P + P - 1, y * P + P - 1], fill=col)
        if glow: sc.g.rectangle([x * P, y * P, x * P + P - 1, y * P + P - 1], fill=dim(col, 0.6))
    for cx_, cy_ in ((12, 30), (60, 26), (38, 34)):    # clouds
        for dx in range(-6, 7):
            for dy in range(-2, 2):
                if abs(dx) + abs(dy) * 3 < 8: px(cx_ + dx, cy_ + dy, (90, 30, 60))
    for i, col in enumerate((PINK, RED, ORANGE)):      # the stepped hills
        for x in range(0, W // P + 1):
            top = int(66 + i * 3 - (10 - i * 3) * abs(math.sin((x + i * 13) / (9 + i * 3))))
            for y in range(top, hz // P + 1): px(x, y, dim(col, 0.18 + 0.06 * i))
            px(x, top, dim(col, 0.8), True)
    cs = 70                                            # a castle far off
    for x in range(cs, cs + 12):
        for y in range(52, 66): px(x, y, (30, 6, 14))
    for x in range(cs, cs + 12, 3): px(x, 51, (30, 6, 14))
    px(cs + 5, 60, ORANGE, True); px(cs + 6, 60, ORANGE, True)
    for y in range(hz // P, H // P + 1):               # the ground: bricks
        for x in range(0, W // P + 1):
            c = (60, 14, 16) if (x + (y % 2) * 2) % 4 else (36, 8, 10)
            px(x, y, c)
    for x in range(0, W // P + 1): px(x, hz // P, ORANGE, True)
    ax = 14                                            # the amp stack
    for y in range(56, 75):
        for x in range(ax, ax + 16): px(x, y, (20, 4, 8))
    for x in range(ax, ax + 16): px(x, 56, RED, True); px(x, 65, RED, True)
    for y in range(56, 75): px(ax, y, RED, True); px(ax + 15, y, RED, True)
    for x in range(ax + 2, ax + 14, 2): px(x, 58, (255, 120, 60), True)
    for cxx, cyy in ((ax + 4, 69), (ax + 11, 69)):
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if dx * dx + dy * dy <= 5: px(cxx + dx, cyy + dy, (50, 10, 20) if dx * dx + dy * dy > 1 else PINK)
    gx = 66                                            # the guitar standing
    body = ["..XX....", ".XXXX...", "XXXXXX..", "XXXXXXX.", ".XXXXXX.", "XXXXXXXX", "XXXXXXXX", ".XXXXXX.", "..XXXX.."]
    for j, row in enumerate(body):
        for i, ch in enumerate(row):
            if ch == 'X': px(gx + i, 66 + j, PINK, True)
    for y in range(48, 67): px(gx + 3, y, (255, 200, 160)); px(gx + 4, y, (140, 40, 30))
    for y in range(45, 49): px(gx + 3, y, ORANGE, True); px(gx + 4, y, ORANGE, True)
    qx, qy = 43, 50                                    # a treasure chest floating up for grabs
    chest = ["..XXXXX..", ".XoooooX.", "XXXXXXXXX", "XoooLoooX", "XoooooooX", "XXXXXXXXX"]
    for j, row in enumerate(chest):
        for i, ch in enumerate(row):
            if ch == 'X': px(qx + i, qy + j, ORANGE, True)
            elif ch == 'o': px(qx + i, qy + j, (120, 30, 20))
            elif ch == 'L': px(qx + i, qy + j, (255, 230, 200), True)
    for k in range(9):                                 # coins
        cx2, cy2 = 30 + k * 4, 44 - int(4 * math.sin(k / 8 * math.pi))
        for x, y in ((0, 0), (0, 1), (1, 0), (1, 1), (0, -1), (1, -1), (0, 2), (1, 2)): px(cx2 + x, cy2 + y, (255, 170, 60), True)
    heart = [".XX.XX.", "XXXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."]
    for h in range(5):                                 # the life bar
        for j, row in enumerate(heart):
            for i, ch in enumerate(row):
                if ch == 'X': px(30 + h * 9 + i, 22 + j, (255, 40, 70) if h < 3 else (60, 14, 24), h < 3)
    s, a, sh = title('GAME OVER', 'PressStart2P-Regular.ttf', 74, 120, 'terminal', spacing=6)
    compose(51, sc.render(), s, a, sh, 'gameover', 'GO')

def sanctum():
    # A candlelit sanctum: a stone nave of pointed arches going back to a tall stained-glass window, shafts of its
    # light through the incense, rows of hooded figures, candles flickering on their stands. An uncial title.
    sc = Scene(); r = random.Random(108); cx = W // 2; vy = 700
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=mix((20, 4, 8), (6, 1, 3), abs(y - vy) / H))
    wx, wt, wb, ww = cx, 300, 720, 90                  # the window at the end
    win = [(wx - ww, wb), (wx - ww, wt + 90)] + [(wx + ww * math.cos(t), wt + 90 - 90 * math.sin(t) * 1.6) for t in np.linspace(math.pi, 0, 30)] + [(wx + ww, wb)]
    sc.d.polygon(win, fill=(60, 8, 20))
    cells = [(PINK, -1, 0), (RED, 0, 0), (ORANGE, 1, 0), (ORANGE, -1, 1), (PINK, 0, 1), (RED, 1, 1), (RED, -1, 2), (ORANGE, 0, 2), (PINK, 1, 2)]
    for col, i, j in cells:
        x0 = wx - ww + 8 + (i + 1) * (2 * ww - 16) / 3; y0 = wt + 120 + j * 110
        sc.d.rectangle([x0 + 3, y0, x0 + (2 * ww - 16) / 3 - 3, y0 + 100], fill=dim(col, 0.7)); sc.g.rectangle([x0 + 3, y0, x0 + (2 * ww - 16) / 3 - 3, y0 + 100], fill=dim(col, 0.6))
    sc.d.ellipse([wx - 50, wt + 10, wx + 50, wt + 110], fill=(255, 160, 120)); sc.g.ellipse([wx - 50, wt + 10, wx + 50, wt + 110], fill=(200, 80, 60))
    for k in range(6): t = k / 6 * 2 * math.pi; sc.d.line([(wx, wt + 60), (wx + 50 * math.cos(t), wt + 60 + 50 * math.sin(t))], fill=(40, 6, 12), width=3)
    sc.tube(win, ORANGE, 2, 8)
    sc.h.polygon([(wx - ww, wt + 100), (wx + ww, wt + 100), (wx + 420, H), (wx - 300, H)], fill=(120, 50, 50))   # its light through the incense
    for k in range(4):
        x0 = wx - 60 + k * 40; sc.h.polygon([(x0, wt + 120), (x0 + 16, wt + 120), (x0 + 220 + k * 40, H), (x0 + 150 + k * 40, H)], fill=(80, 30, 30))
    for depth in range(6):                             # the arches going back
        t = depth / 6; s_ = 1 - 0.13 * depth
        hw = 520 * s_; base = vy + 400 * s_ * 0.9 - 220 * t; top = 330 + 170 * t
        arch = [(cx - hw, base), (cx - hw, top + 200 * s_)] + [(cx + hw * math.cos(a) * 1.0, top + 200 * s_ - 300 * s_ * math.sin(a) ** 0.6) for a in np.linspace(math.pi, 0, 40)] + [(cx + hw, base)]
        sc.tube(arch, dim(hue(depth / 5), 0.75 - 0.08 * depth), max(1, 3 - depth // 2), 8 - depth)
        for side in (-1, 1): sc.d.rectangle([cx + side * hw - 18 * s_, top + 200 * s_, cx + side * hw + 18 * s_, base], fill=(12, 2, 5))
    for y in range(vy + 30, H, 22): sc.d.line([(cx - 40 - (y - vy) * 0.9, y), (cx + 40 + (y - vy) * 0.9, y)], fill=(30, 8, 10), width=1)
    for row in range(3):                               # rows of hooded figures, backs to us
        for k in range(-3 + row, 4 - row):
            if k == 0: continue
            sz = 1.6 - row * 0.35; x = cx + k * 120 * sz; y = 1240 - row * 120
            hood = [(x - 46 * sz, y), (x - 40 * sz, y - 90 * sz), (x - 26 * sz, y - 140 * sz), (x, y - 160 * sz), (x + 26 * sz, y - 140 * sz), (x + 40 * sz, y - 90 * sz), (x + 46 * sz, y)]
            sc.d.polygon(hood, fill=(3, 1, 2)); sc.tube(hood[1:-1], dim(PINK, 0.4), 1, 3)
    for x, y, hgt in ((150, 980, 220), (950, 980, 220), (260, 900, 150), (840, 900, 150), (330, 850, 110), (770, 850, 110)):   # candles
        sc.d.line([(x, y), (x, y - hgt)], fill=(40, 10, 10), width=4); sc.d.line([(x - 30, y), (x + 30, y)], fill=(40, 10, 10), width=4)
        for dx in (-16, 0, 16):
            cy0 = y - hgt - (8 if dx == 0 else 0)
            sc.d.rectangle([x + dx - 4, cy0 - 30, x + dx + 4, cy0], fill=(230, 200, 180))
            sc.d.ellipse([x + dx - 4, cy0 - 46, x + dx + 4, cy0 - 30], fill=(255, 200, 120)); sc.g.ellipse([x + dx - 9, cy0 - 52, x + dx + 9, cy0 - 26], fill=(255, 120, 40))
        sc.h.ellipse([x - 90, y - hgt - 120, x + 90, y - hgt + 40], fill=(120, 40, 20))
    s, a, sh = title('SANCTUM', 'UncialAntiqua-Regular.ttf', 130, 84, 'carved', spacing=10)
    compose(52, sc.render(), s, a, sh, 'sanctum', 'SN')


def cyberdyne():
    # The war to come, at night: a ruined skyline burning on the horizon, laser fire crossing a smoke-red sky, a gunship
    # sweeping the ground with its searchlight, a tracked war machine with twin guns and red sensors on the left, rubble
    # on the grid, and in front a chrome machine in line art, red eyes lit. All our own shapes (no film's designs). The
    # title in a very wide geometric face, chrome stripes.
    sc = Scene(); r = random.Random(109); hz = 860; cx = W // 2
    sc.sky(hz, low=(110, 14, 22), high=(10, 1, 4), power=1.8)
    for k in range(9):                                 # smoke drifting across the sky
        y = 260 + k * 60 + r.randint(-20, 20)
        sc.h.ellipse([r.randint(-300, 600), y - 40, r.randint(700, 1500), y + 40], fill=(26, 6, 8))
    sc.h.rectangle([0, hz - 160, W, hz + 20], fill=(150, 40, 20))   # the fires along the horizon
    x = -20                                            # the ruined skyline: broken towers, a few windows still burning
    while x < W + 20:
        w = r.randint(36, 90); h = r.randint(70, 260)
        top = [(x, hz - h + r.randint(-20, 30)), (x + w * 0.4, hz - h - r.randint(0, 30)), (x + w * 0.7, hz - h + r.randint(10, 60)), (x + w, hz - h + r.randint(-10, 40))]
        sc.d.polygon([(x, hz)] + top + [(x + w, hz)], fill=(14, 3, 6))
        sc.tube(top, dim(hue(x / W), 0.45), 1, 4)
        for _ in range(r.randint(0, 5)):
            wx_, wy_ = x + r.randint(6, max(7, w - 10)), hz - r.randint(12, max(13, h - 30))
            sc.d.rectangle([wx_, wy_, wx_ + 4, wy_ + 6], fill=(255, 120, 50)); sc.g.rectangle([wx_ - 2, wy_ - 2, wx_ + 6, wy_ + 8], fill=(160, 40, 10))
        x += w + r.randint(-6, 14)
    for (x0, y0, x1, y1, col) in ((1100, 250, 640, 520, PINK), (1100, 330, 700, 560, RED),                                   (60, 300, 520, 470, PINK), (900, 180, 560, 360, RED)):   # laser fire
        sc.tube([(x0, y0), (x1, y1)], col, 2, 7)
        sc.g.ellipse([x1 - 10, y1 - 10, x1 + 10, y1 + 10], fill=mix(col, WHITE, 0.4))
    gx, gy = 790, 430                                  # the gunship: a wedge, two engine pods, a searchlight down
    sc.h.polygon([(gx - 18, gy + 20), (gx + 18, gy + 20), (gx + 170, hz + 120), (gx - 120, hz + 120)], fill=(70, 30, 30))
    body = [(gx - 120, gy), (gx - 40, gy - 26), (gx + 60, gy - 30), (gx + 130, gy - 8), (gx + 60, gy + 18), (gx - 60, gy + 16)]
    sc.d.polygon(body, fill=(10, 2, 5)); sc.tube(body, dim(RED, 0.8), 2, 6, closed=True)
    for px_ in (gx - 70, gx + 70):
        pod = [(px_ - 34, gy - 6), (px_ + 34, gy - 6), (px_ + 30, gy + 26), (px_ - 30, gy + 26)]
        sc.d.polygon(pod, fill=(14, 3, 6)); sc.tube(pod, dim(PINK, 0.8), 2, 6, closed=True)
        sc.g.ellipse([px_ - 24, gy + 20, px_ + 24, gy + 40], fill=(255, 80, 40))
    sc.g.ellipse([gx - 10, gy + 10, gx + 10, gy + 26], fill=WHITE)
    tx, ty = 70, 700                                   # the tracked war machine
    hull = [(tx, ty), (tx + 60, ty - 70), (tx + 330, ty - 80), (tx + 400, ty - 10), (tx + 410, ty + 60), (tx - 10, ty + 60)]
    sc.d.polygon(hull, fill=(12, 2, 5)); sc.tube(hull, dim(ORANGE, 0.85), 2, 7, closed=True)
    for tr in (0, 1):                                  # its treads
        y0 = ty + 60 + tr * 6
        track = [(tx - 30, y0), (tx + 440, y0), (tx + 470, y0 + 50), (tx + 440, y0 + 100), (tx - 30, y0 + 100), (tx - 60, y0 + 50)]
        if tr == 0:
            sc.d.polygon(track, fill=(8, 2, 4)); sc.tube(track, dim(RED, 0.9), 2, 7, closed=True)
            for k in range(8):
                wx_ = tx - 10 + k * 60; sc.d.ellipse([wx_ - 22, y0 + 28, wx_ + 22, y0 + 72], outline=dim(PINK, 0.7), width=2)
    tur = [(tx + 130, ty - 80), (tx + 160, ty - 140), (tx + 290, ty - 140), (tx + 310, ty - 80)]
    sc.d.polygon(tur, fill=(14, 3, 6)); sc.tube(tur, dim(PINK, 0.85), 2, 7)
    for k in (0, 1):                                   # twin guns, firing
        y = ty - 122 + k * 20
        sc.tube([(tx + 300, y), (tx + 390, y - 22)], dim(ORANGE, 0.9), 3, 8)
        sc.g.ellipse([tx + 384, y - 34, tx + 408, y - 10], fill=(255, 200, 120))
    for k in range(3):
        ex = tx + 180 + k * 34; sc.d.ellipse([ex - 6, ty - 116, ex + 6, ty - 104], fill=(255, 40, 40)); sc.g.ellipse([ex - 12, ty - 122, ex + 12, ty - 98], fill=(255, 20, 30))
    sc.h.polygon([(tx + 360, ty - 20), (tx + 380, ty), (tx + 700, hz + 260), (tx + 520, hz + 260)], fill=(60, 26, 26))
    sc.floor(hz, rows=22, spread=120)
    for _ in range(26):                                # rubble on the grid
        x0 = r.randint(-40, W); y0 = r.randint(hz + 30, H); s = r.randint(14, 50) * (0.6 + (y0 - hz) / 400)
        pts = [(x0 + s * math.cos(t) * r.uniform(0.6, 1.2), y0 - abs(s * math.sin(t)) * r.uniform(0.3, 0.8)) for t in np.linspace(0, math.pi, 6)]
        sc.d.polygon(pts, fill=(10, 2, 4)); sc.tube(pts, dim(hue(x0 / W), 0.5), 1, 4)
    # The march: ranks of machines coming on across the grid toward you, dark shapes with a neon rim and red eyes,
    # bigger as they come; a targeting reticle locked on the nearest.
    def bot(x, y, k, stride):
        # a machine standing y (its feet), k its size; stride swings the legs. Each part blots out what's behind it
        # (the glow layers too), then gets its rim.
        def P(pts): return [(x + a * k, y + b * k) for a, b in pts]
        s_ = stride
        parts = [
            P([(-18, -108), (-6, -108), (-7 - s_, -60), (-17 - s_, -60)]),                    # left thigh
            P([(-17 - s_, -56), (-7 - s_, -56), (-6 - 2 * s_, -6), (-18 - 2 * s_, -6)]),      # left shin
            P([(-22 - 2 * s_, -6), (-2 - 2 * s_, -6), (-2 - 2 * s_, 0), (-24 - 2 * s_, 0)]),  # left foot
            P([(6, -108), (18, -108), (17 + s_, -60), (7 + s_, -60)]),
            P([(7 + s_, -56), (17 + s_, -56), (18 + 2 * s_, -6), (6 + 2 * s_, -6)]),
            P([(2 + 2 * s_, -6), (22 + 2 * s_, -6), (24 + 2 * s_, 0), (2 + 2 * s_, 0)]),
            P([(-24, -124), (24, -124), (19, -106), (-19, -106)]),                              # pelvis
            P([(-11, -142), (11, -142), (10, -124), (-10, -124)]),                              # waist
            P([(-44, -198), (44, -198), (38, -166), (24, -142), (-24, -142), (-38, -166)]),     # chest
            P([(-56, -196), (-46, -198), (-50, -152), (-58, -152)]), P([(-58, -148), (-50, -148), (-48, -102), (-56, -102)]),   # left arm
            P([(46, -198), (56, -196), (58, -152), (50, -152)]), P([(50, -148), (58, -148), (56, -102), (48, -102)]),           # right arm
            P([(-5, -206), (5, -206), (5, -198), (-5, -198)]),                                  # neck
            P([(-14, -208), (-17, -226), (-12, -242), (0, -246), (12, -242), (17, -226), (14, -208), (6, -203), (-6, -203)]),   # head
        ]
        rim = dim(hue((x / W) * 0.8 + 0.1), 0.6 + 0.3 * min(1, k))
        w, gw = (1, 3) if k < 0.9 else (2, 5)
        for part in parts:
            sc.d.polygon(part, fill=(5, 1, 3)); sc.g.polygon(part, fill=(0, 0, 0)); sc.h.polygon(part, fill=(0, 0, 0))
        for part in parts:
            sc.tube(part, rim, w, gw, closed=True)
        for row_ in range(3):                          # the chest's ribs
            yy = y - (188 - row_ * 14) * k
            sc.d.line([(x - (30 - row_ * 5) * k, yy), (x + (30 - row_ * 5) * k, yy)], fill=dim(rim, 0.6), width=1)
        ey = y - 226 * k
        sc.d.rectangle([x - 12 * k, ey - 3 * k, x + 12 * k, ey + 3 * k], fill=(40, 0, 6))
        for ex in (-6, 6):
            sc.d.ellipse([x + (ex - 3) * k, ey - 2 * k, x + (ex + 3) * k, ey + 2 * k], fill=(255, 70, 60))
            sc.g.ellipse([x + (ex - 6) * k, ey - 5 * k, x + (ex + 6) * k, ey + 5 * k], fill=(255, 20, 30))
    ranks = [(hz + 30, 0.38, 11), (hz + 95, 0.55, 9), (hz + 195, 0.82, 7), (hz + 350, 1.3, 5)]
    nearest = None
    for row, (y, k, n) in enumerate(ranks):
        span = W * (0.55 + 0.12 * row)
        for i in range(n):
            x = cx - span / 2 + span * (i + 0.5) / n + r.uniform(-8, 8) * k + (row % 2) * 18
            bot(x, y, k, (6 if (i + row) % 2 else -6))
            if row == len(ranks) - 1 and i == n // 2: nearest = (x, y - 228 * k, k)
    if nearest:                                        # the reticle: a ring and four brackets on the nearest one's eyes
        x, y, k = nearest; R = 52 * k
        sc.tube([(x + R * math.cos(t), y + R * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 60)], RED, 2, 6)
        for qx, qy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            c0 = (x + qx * R * 1.4, y + qy * R * 1.4)
            sc.tube([(c0[0], c0[1] - qy * R * 0.35), c0, (c0[0] - qx * R * 0.35, c0[1])], RED, 2, 6)
        sc.tube([(x - R * 1.8, y), (x - R * 0.6, y)], dim(RED, 0.8), 1, 4); sc.tube([(x + R * 0.6, y), (x + R * 1.8, y)], dim(RED, 0.8), 1, 4)
    s, a, sh = title('CYBERDYNE', 'LexendZetta%5Bwght%5D.ttf', 74, 92, 'stripe', spacing=4, variation=[800])
    compose(53, sc.render(), s, a, sh, 'cyberdyne', 'CY')



BATCH5 = [('gunslinger', gunslinger), ('machinesupremacy', machinesupremacy), ('lastday', lastday), ('playground', playground),
          ('finaldivide', finaldivide), ('darkdescent', darkdescent), ('highnoon', highnoon), ('origin', origin)]
BATCH6 = [('offworld', offworld), ('steeltitans', steeltitans), ('wickedgame', wickedgame), ('ronin', ronin),
          ('nightreign', nightreign), ('sunthrone', sunthrone), ('gameover', gameover), ('sanctum', sanctum)]
BATCH7 = [('cyberdyne', cyberdyne)]
for name, fn in BATCH6 + BATCH7 + BATCH5 + BATCH4 + BATCH3 + BATCH2 + [('neonrain', neonrain), ('hellforge', hellforge), ('starcourt', starcourt), ('sandsea', sandsea), ('lightcycle', lightcycle),
                 ('lastlight', lastlight), ('hardwired', hardwired), ('dreamstate', dreamstate)]:
    if only is None or (only is not None and (name in only or ('batch2' in only and (name, fn) in BATCH2)
            or ('batch3' in only and (name, fn) in BATCH3) or ('batch4' in only and (name, fn) in BATCH4) or ('batch5' in only and (name, fn) in BATCH5) or ('batch6' in only and (name, fn) in BATCH6) or ('batch7' in only and (name, fn) in BATCH7))):
        fn(); print('done', name)
