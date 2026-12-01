# Traces a photo of a person into DUSTFALL's hologram layer (the owner's ask: "trace her outlines"): the person cut
# from the photo (a mask made by rembg's u2net_human_seg), the photo's edges inside the mask as neon lines in the
# family's pink -> red -> orange, the mask's own outline brighter, a faint fill of the photo's light so the face
# reads, everything fading out towards the bottom. Writes an RGBA png; the photo is a free Pexels photo (the Pexels
# licence allows changing it and using it in a product).
#
#   python3 -I tools/expansion_art/trace.py photo.jpg mask.png out.png [flip]
import sys
import numpy as np
from PIL import Image, ImageFilter

photo, maskFile, out = sys.argv[1:4]
flip = len(sys.argv) > 4 and sys.argv[4] == 'flip'
im = Image.open(photo).convert('L'); m = Image.open(maskFile).convert('L').resize(im.size)
box = m.point(lambda v: 255 if v > 40 else 0).getbbox()
im, m = im.crop(box), m.crop(box)
if flip: im, m = im.transpose(Image.FLIP_LEFT_RIGHT), m.transpose(Image.FLIP_LEFT_RIGHT)
W, H = im.size
a = np.asarray(im.filter(ImageFilter.GaussianBlur(W / 520)), np.float32)
gx = np.zeros_like(a); gy = np.zeros_like(a)
gx[:, 1:-1] = a[:, 2:] - a[:, :-2]; gy[1:-1, :] = a[2:, :] - a[:-2, :]
mag = np.hypot(gx, gy)
M = np.asarray(m, np.float32) / 255
inside = np.asarray(m.filter(ImageFilter.MinFilter(9)), np.float32) / 255
mag *= inside; mag /= max(1e-6, np.percentile(mag[inside > 0.5], 99))
edges = np.clip((mag - 0.18) / 0.5, 0, 1) ** 0.8
outline = np.asarray(m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3)), np.float32) / 255
lum = a / 255 * M
fade = np.clip((1.0 - np.arange(H) / H) / 0.35, 0, 1)[:, None]          # dissolving towards the bottom
xs = np.linspace(0, 1, W)[None, :]
pink, red, orange = np.array([255, 45, 110]), np.array([255, 42, 46]), np.array([255, 106, 36])
col = np.where(xs[..., None] < 0.5, pink + (red - pink) * (xs[..., None] * 2), red + (orange - red) * ((xs[..., None] - 0.5) * 2))
white = np.array([255, 236, 228])
strength = np.clip(edges * 0.95 + outline * 1.0, 0, 1)
rgb = col * strength[..., None] + col * (lum ** 1.4 * 0.42)[..., None]
rgb = rgb + (white - col) * (np.clip(strength - 0.75, 0, 1) * 2)[..., None]        # white-hot where the lines are strongest
alpha = np.clip(np.maximum(strength, lum * 0.6) * fade, 0, 1)
rgb = np.clip(rgb * fade[..., None], 0, 255)
Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), 'RGBA').save(out)
print(out, W, H)
