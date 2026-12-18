import os, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

TEX_DIR = "src/main/resources/assets/transformers_g1/textures/entity"

def weather(path, seed):
    rnd = random.Random(seed)
    img = Image.open(path).convert("RGBA")
    w, h = img.size
    if w < 64:
        return
    base = img.copy()
    gray = base.convert("L")

    # Mask of painted pixels (alpha > 0): wear only on the art, never on fill
    painted = base.getchannel("A").point(lambda a: 255 if a > 8 else 0)

    # Near-outline mask: panel lines, seams and contours of the art
    edges = gray.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 28 else 0)
    near = edges.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.6))

    out = img.copy()

    def tint_layer(color, mask, max_alpha, noise_scale):
        # Per-pixel alpha: mask * noise * painted (no PIL point LUT randomness)
        noise = Image.effect_noise((w, h), 60).point(lambda v: min(max_alpha, v * max_alpha // noise_scale))
        alpha = ImageChops.multiply(mask, noise)
        alpha = ImageChops.multiply(alpha, painted)
        layer = Image.new("RGBA", (w, h), color + (255,))
        layer.putalpha(alpha)
        return layer

    # 1. Scratches: thin light/dark streaks on painted areas
    scratch = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scratch)
    for _ in range(16 * max(1, w // 256)):
        x, y = rnd.randrange(w), rnd.randrange(h)
        if base.getpixel((x, y))[3] == 0:
            continue
        ang = rnd.choice([-1, 0, 1])
        length = rnd.randint(4, 20)
        shade = rnd.choice([(250, 250, 250), (15, 15, 15)])
        a = rnd.randint(26, 62)
        for i in range(length):
            px, py = x + i, y + i * ang
            if 0 <= px < w and 0 <= py < h and base.getpixel((px, py))[3] > 0:
                sd.point((px, py), fill=shade + (a,))
    out = Image.alpha_composite(out, scratch)

    # 2. Paint scuffs: small desaturated blotches on painted areas
    scuff = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cd = ImageDraw.Draw(scuff)
    for _ in range(9 * max(1, w // 256)):
        cx, cy = rnd.randrange(w), rnd.randrange(h)
        if base.getpixel((cx, cy))[3] == 0:
            continue
        r = rnd.randint(3, 7)
        p0 = base.getpixel((cx, cy))
        g = int(0.299 * p0[0] + 0.587 * p0[1] + 0.114 * p0[2])
        col = tuple((p0[i] + g) // 2 for i in range(3))
        for _ in range(r * 4):
            px = cx + rnd.randint(-r, r)
            py = cy + rnd.randint(-r // 2, r // 2)
            if 0 <= px < w and 0 <= py < h and base.getpixel((px, py))[3] > 0:
                cd.point((px, py), fill=col + (rnd.randint(30, 60),))
    out = Image.alpha_composite(out, scuff)

    # 3. Edge wear: sparse light chips along panel lines and contours
    chip_mask = ImageChops.multiply(near, Image.effect_noise((w, h), 70).point(lambda v: 255 if v > 128 else 0))
    out = Image.alpha_composite(out, tint_layer((235, 238, 242), chip_mask, 75, 128))

    # 4. Grime: subtle darkening in crevices along outlines
    out = Image.alpha_composite(out, tint_layer((20, 22, 28), near, 50, 128))

    out.save(path)
    print("weathered", os.path.basename(path))

for i, name in enumerate(sorted(os.listdir(TEX_DIR))):
    if name.endswith(".png"):
        weather(os.path.join(TEX_DIR, name), seed=1000 + i)
print("DONE")
