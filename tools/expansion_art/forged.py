# A forged-metal title: chunky letters fanned out in perspective (wider at the top), extruded downward in dark iron,
# a hot metal face (white-orange at the top to deep red), a bevel lit from above, a red glow behind.
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

def forged(text, fontPath, size, W, H, y, variation=None, spacing=0, fan=0.16, depth=16, scaleY=1.0):
    font = ImageFont.truetype(fontPath, size)
    if variation is not None:
        try: font.set_variation_by_axes(variation)
        except Exception: pass
    adv = [font.getlength(c) for c in text]; total = sum(adv) + spacing * (len(text) - 1)
    pad = 60; cw = int(total + pad * 2); ch = int(size * 1.6)
    m = Image.new('L', (cw, ch)); d = ImageDraw.Draw(m); x = pad
    for i, c in enumerate(text):
        d.text((x, size * 0.15), c, font=font, fill=255); x += adv[i] + spacing
    bb = m.getbbox(); m = m.crop((bb[0] - 20, bb[1] - 20, bb[2] + 20, bb[3] + 20)); cw, ch = m.size
    if scaleY != 1.0: m = m.resize((cw, int(ch * scaleY))); cw, ch = m.size
    # fan: the top edge wider than the bottom (QUAD maps the output's corners to the source's)
    k = fan * cw * 0.5
    m = m.transform((cw, ch), Image.QUAD, (0, 0, -k, ch, cw + k, ch, cw, 0), Image.BICUBIC)
    cw, ch = m.size
    M = np.asarray(m, np.float32) / 255
    out = np.zeros((ch + depth + 40, cw + 40, 3), np.float32); A = np.zeros(out.shape[:2], np.float32)
    ox, oy = 20, 10
    # extrusion: copies stepping down, darker as they go
    for s in range(depth, 0, -1):
        t = s / depth; col = np.array([90 - 60 * t, 14 - 10 * t, 8 - 6 * t], np.float32)
        sl = (slice(oy + s, oy + s + ch), slice(ox, ox + cw))
        out[sl] = out[sl] * (1 - M[..., None]) + col * M[..., None]; A[sl] = np.maximum(A[sl], M)
    # the face: hot at the top, deep red at the bottom, a bright band a third of the way down
    rows = np.linspace(0, 1, ch)[:, None]
    face = np.stack([np.full_like(rows, 255), 210 - 175 * rows, 120 - 105 * rows ** 0.6], -1) * np.ones((1, cw, 1))
    band = np.exp(-((rows - 0.3) / 0.07) ** 2)
    face = face + (np.array([0, 40, 40])[None, None, :] * band[..., None])
    # bevel: light from above-left, shadow below-right
    emb = np.asarray(m.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
    gy, gx = np.gradient(emb)
    light = np.clip(-(gy * 0.8 + gx * 0.3) * 12, -1, 1)
    face = face * (1 + 0.45 * np.minimum(light, 0))[..., None] + 120 * np.maximum(light, 0)[..., None]
    edge = np.asarray(m.filter(ImageFilter.MinFilter(3)), np.float32) / 255
    rim = np.clip(M - edge, 0, 1)                      # a dark line round each letter
    face = face * (1 - 0.7 * rim[..., None])
    sl = (slice(oy, oy + ch), slice(ox, ox + cw))
    out[sl] = out[sl] * (1 - M[..., None]) + np.clip(face, 0, 255) * M[..., None]; A[sl] = np.maximum(A[sl], M)
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); alpha = Image.fromarray((A * 255).astype(np.uint8))
    # place it centred in a W x H layer, plus a red glow
    layer = Image.new('RGB', (W, H)); al = Image.new('L', (W, H))
    px = (W - img.size[0]) // 2; layer.paste(img, (px, y)); al.paste(alpha, (px, y))
    glowA = al.filter(ImageFilter.GaussianBlur(28))
    glow = Image.merge('RGB', (glowA, glowA.point(lambda v: v * 0.12), glowA.point(lambda v: v * 0.05)))
    return layer, al, glow
