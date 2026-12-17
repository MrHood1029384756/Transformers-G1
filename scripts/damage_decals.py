import json
import os
import random

from PIL import Image, ImageDraw

BASE = "src/main/resources/assets/transformers_g1"
GEO_DIR = os.path.join(BASE, "geo")
TEX_OUT = os.path.join(BASE, "textures", "entity", "damage")
ITEM_DIR = os.path.join(BASE, "textures", "item")
os.makedirs(TEX_OUT, exist_ok=True)

TRANSFORMERS = ["optimus_prime", "megatron", "soundwave", "ratchet"]


def face_rects(u, v, w, h, d):
    return [
        (u + d, v, w, d),          # top
        (u + d + w, v, w, d),      # bottom
        (u, v + d, d, h),          # side
        (u + d, v + d, w, h),      # front
        (u + d + w, v + d, d, h),  # side
        (u + 2 * d + w, v + d, w, h),  # back
    ]


def cube_faces(geo_path):
    with open(geo_path, encoding="utf-8") as f:
        geo = json.load(f)
    faces = []
    for entry in geo["minecraft:geometry"]:
        for bone in entry["bones"]:
            for cube in bone.get("cubes", []):
                u, v = cube["uv"]
                w, h, d = cube["size"]
                w, h, d = int(round(w)), int(round(h)), int(round(d))
                for rx, ry, rw, rh in face_rects(u, v, max(w, 1), max(h, 1), max(d, 1)):
                    x0, y0 = max(0, rx), max(0, ry)
                    x1, y1 = min(1024, rx + rw), min(1024, ry + rh)
                    if x1 > x0 and y1 > y0:
                        faces.append((x0, y0, x1, y1))
    return faces


def blotch(draw, cx, cy, r, colors):
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r and random.random() < 0.75:
                px, py = cx + dx, cy + dy
                if 0 <= px < 1024 and 0 <= py < 1024:
                    draw.point((px, py), fill=random.choice(colors))


def scratch(draw, x, y, length, colors):
    dx = random.choice([-1, 0, 1])
    dy = random.choice([-1, 0, 1])
    for i in range(length):
        px, py = x + dx * i, y + dy * i
        if 0 <= px < 1024 and 0 <= py < 1024:
            draw.point((px, py), fill=colors[i % len(colors)])


DENT_COLORS = [(22, 24, 28), (34, 37, 44), (48, 52, 60), (60, 64, 72)]
DENT_EDGE = [(90, 96, 108), (110, 118, 130)]
BURN_CORE = [(18, 14, 12), (28, 20, 16), (40, 28, 20)]
BURN_RUST = [(96, 52, 28), (132, 70, 30), (160, 88, 34)]
BURN_GLOW = [(224, 120, 40), (250, 170, 70), (255, 220, 130)]

LEVEL_DENSITY = {1: 1.0, 2: 1.9, 3: 2.9}


def make_decal(out_path, faces, kind, level, seed):
    random.seed(seed)
    img = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    density = LEVEL_DENSITY[level]
    for x0, y0, x1, y1 in faces:
        area = (x1 - x0) * (y1 - y0)
        count = max(1, int(area / 260.0 * density))
        for _ in range(count):
            x = random.randint(x0, x1 - 1)
            y = random.randint(y0, y1 - 1)
            if kind == "dents":
                r = random.choice([1, 1, 2, 2, 3])
                blotch(draw, x, y, r, DENT_COLORS)
                draw.point((x - r, y - r), fill=random.choice(DENT_EDGE))
            else:
                r = random.choice([1, 2, 2, 3])
                blotch(draw, x, y, r, BURN_CORE)
                if level >= 2:
                    for _ in range(3 + level * 2):
                        ox = random.randint(-r - 1, r + 1)
                        oy = random.randint(-r - 1, r + 1)
                        if 0 <= x + ox < 1024 and 0 <= y + oy < 1024:
                            draw.point((x + ox, y + oy), fill=random.choice(BURN_RUST))
                if level >= 3 and random.random() < 0.5:
                    draw.point((x, y), fill=random.choice(BURN_GLOW))
            if random.random() < 0.35:
                scratch(draw, x, y, random.randint(3, 8), DENT_COLORS if kind == "dents" else BURN_CORE)
    img.save(out_path)


def make_iron_icon(path):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.line([(3, 12), (9, 6)], fill=(58, 62, 72, 255), width=3)
    d.line([(4, 12), (8, 8)], fill=(96, 102, 114, 255), width=1)
    d.line([(9, 6), (12, 3)], fill=(210, 214, 224, 255), width=2)
    d.point((12, 3), fill=(255, 240, 140, 255))
    d.point((13, 2), fill=(255, 220, 90, 255))
    d.point((13, 4), fill=(250, 180, 60, 255))
    img.save(path)


def main():
    for name in TRANSFORMERS:
        faces = cube_faces(os.path.join(GEO_DIR, f"{name}.geo.json"))
        print(f"{name}: {len(faces)} faces")
        for kind in ("dents", "burns"):
            for level in (1, 2, 3):
                make_decal(
                    os.path.join(TEX_OUT, f"{name}_{kind}_{level}.png"),
                    faces, kind, level, seed=hash((name, kind, level)) % 10**9)
    make_iron_icon(os.path.join(ITEM_DIR, "energon_soldering_iron.png"))
    print("ГОТОВО: декали повреждений и иконка паяльника созданы")


if __name__ == "__main__":
    main()
