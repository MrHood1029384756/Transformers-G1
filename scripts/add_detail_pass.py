import json, math, random
from PIL import Image, ImageDraw

BASE = "src/main/resources/assets/transformers_g1"

def ceil(v):
    return int(math.ceil(v))

def occupied_rects(geo):
    rects = []
    for b in geo["minecraft:geometry"][0]["bones"]:
        for c in b.get("cubes", []):
            u, v = c["uv"]
            sx, sy, sz = c["size"]
            rects.append((u, v, u + 2 * (sx + sz), v + sz + sy))
    return rects

def overlaps(r, rects, pad=4):
    x0, y0, x1, y1 = r
    for a, b, c, d in rects:
        if x0 < c + pad and a - pad < x1 and y0 < d + pad and b - pad < y1:
            return True
    return False

def alloc(rects, w, h, tw=1024, th=1024):
    y = 0
    while y + h <= th:
        x = 0
        while x + w <= tw:
            if not overlaps((x, y, x + w, y + h), rects):
                rects.append((x, y, x + w, y + h))
                return x, y
            x += 4
        y += 4
    raise RuntimeError("no space")

def paint_box(draw, u, v, sx, sy, sz, pal, accent=None):
    base, dark, light = pal
    regions = [
        (u + sz, v, sx, sz, light),
        (u + sz + sx, v, sx, sz, dark),
        (u, v + sz, sz, sy, dark),
        (u + sz, v + sz, sx, sy, base),
        (u + sz + sx, v + sz, sz, sy, base),
        (u + 2 * sz + sx, v + sz, sx, sy, dark),
    ]
    rnd = random.Random(u * 31 + v * 17 + sx)
    for rx, ry, rw, rh, col in regions:
        for yy in range(ry, ry + rh):
            t = (yy - ry) / max(1, rh - 1)
            c = tuple(min(255, int(ch * (1.07 - 0.15 * t))) for ch in col) + (255,)
            draw.line([(rx, yy), (rx + rw - 1, yy)], fill=c)
        draw.rectangle([rx, ry, rx + rw - 1, ry + rh - 1], outline=(18, 26, 52, 255), width=1)
        for _ in range(max(1, (rw * rh) // 60)):
            px, py = rx + rnd.randrange(max(1, rw)), ry + rnd.randrange(max(1, rh))
            if rw > 3 and rh > 3:
                shade = rnd.choice([(250, 250, 250), (15, 15, 15)])
                draw.point((px, py), fill=shade + (rnd.randint(30, 60),))
    if accent == "vent":
        fx, fy = u + sz, v + sz
        for sx_i in range(fx + 2, fx + sx - 2, 3):
            draw.line([(sx_i, fy + 2), (sx_i, fy + sy - 3)], fill=(15, 20, 34, 255), width=1)

WHITE  = ((232, 236, 242), (176, 182, 194), (250, 252, 255))
RED    = ((200, 40, 44),   (140, 22, 26),   (244, 96, 100))
BLUE   = ((32, 60, 140),   (18, 34, 88),    (72, 110, 205))
SBLUE  = ((28, 52, 132),   (16, 30, 82),    (62, 102, 205))
GRAY   = ((140, 148, 158), (92, 98, 108),   (196, 204, 216))
DARK   = ((52, 58, 68),    (30, 34, 42),    (92, 100, 116))
SILVER = ((192, 200, 214), (132, 140, 154), (236, 242, 252))
GOLD   = ((238, 190, 42),  (172, 130, 20),  (255, 228, 105))

SPECS = {
    "ratchet": [
        ("torso",         (-8, 77.8, -9.8),   (4, 1.6, 2),  RED, None),
        ("torso",         (4, 77.8, -9.8),    (4, 1.6, 2),  RED, None),
        ("torso",         (-6, 62, 10.5),     (12, 14, 1.2), WHITE, None),
        ("right_arm",     (-26, 78.6, -3),    (8, 1.6, 6),  RED, None),
        ("left_arm",      (18, 78.6, -3),     (8, 1.6, 6),  RED, None),
        ("right_forearm", (-25.5, 55, -5),    (11, 2, 10),  WHITE, None),
        ("left_forearm",  (14.5, 55, -5),     (11, 2, 10),  WHITE, None),
        ("right_leg",     (-11.5, 22, -7.3),  (10, 5, 1.5), WHITE, None),
        ("left_leg",      (1.5, 22, -7.3),    (10, 5, 1.5), WHITE, None),
        ("right_shin",    (-12, 8, -12.3),    (9, 6, 0.8),  DARK, "vent"),
        ("left_shin",     (3, 8, -12.3),      (9, 6, 0.8),  DARK, "vent"),
        ("pelvis",        (-14, 44, -4),      (1.5, 5, 8),  RED, None),
        ("pelvis",        (12.5, 44, -4),     (1.5, 5, 8),  RED, None),
        ("head",          (-4, 82, -8),       (8, 3, 0.8),  SILVER, None),
    ],
    "optimus_prime": [
        ("torso",         (-12, 86.2, -13.8), (24, 3, 0.8), BLUE, None),
        ("torso",         (-8, 88, 14.5),     (16, 20, 1.2), RED, None),
        ("abdomen",       (-8, 72, -10.6),    (16, 8, 0.8), SILVER, "vent"),
        ("right_arm",     (-34, 108, -6.5),   (14, 2, 13),  BLUE, None),
        ("left_arm",      (20, 108, -6.5),    (14, 2, 13),  BLUE, None),
        ("right_forearm", (-34, 62, -7),      (14, 2.5, 14), SILVER, None),
        ("left_forearm",  (20, 62, -7),       (14, 2.5, 14), SILVER, None),
        ("right_shin",    (-15, 6, -16.8),    (12, 10, 0.8), BLUE, "vent"),
        ("left_shin",     (3, 6, -16.8),      (12, 10, 0.8), BLUE, "vent"),
        ("pelvis",        (-18, 57, -6),      (1.5, 8, 12), BLUE, None),
        ("pelvis",        (16.5, 57, -6),     (1.5, 8, 12), BLUE, None),
        ("head",          (-6, 126, -10.3),   (12, 1.5, 0.8), SILVER, None),
    ],
    "megatron": [
        ("torso",         (-11, 88.6, -10.6), (22, 2.5, 0.8), DARK, None),
        ("abdomen",       (-8, 76, -8),       (16, 8, 0.8),  GRAY, "vent"),
        ("head",          (-2, 136, -3),      (4, 3, 6),     GRAY, None),
        ("right_arm",     (-20.5, 119.5, -6.5), (9.5, 2, 13), GRAY, None),
        ("left_arm",      (11, 119.5, -6.5),  (9.5, 2, 13),  GRAY, None),
        ("right_forearm", (-18.5, 78, -4),    (6.5, 2, 8),   DARK, None),
        ("left_forearm",  (12, 78, -4),       (6.5, 2, 8),   DARK, None),
        ("right_shin",    (-13, 10, -8.3),    (10, 12, 0.8), DARK, "vent"),
        ("left_shin",     (3, 10, -8.3),      (10, 12, 0.8), DARK, "vent"),
        ("pelvis",        (-4, 62, -8.8),     (8, 6, 0.8),   DARK, None),
        ("fusion_cannon", (-31.75, 58, -4.75), (8, 2, 9.5),  DARK, None),
        ("fusion_cannon", (-31.25, 50, -4.25), (7, 1.5, 8.5), DARK, None),
    ],
    "soundwave": [
        ("torso",         (-13.5, 98.7, -12.1), (27, 1.8, 0.9), GOLD, None),
        ("abdomen",       (-8, 66, -9.6),     (16, 6, 0.8),  DARK, "vent"),
        ("head",          (-10.3, 106, -3),   (0.8, 6, 6),   SILVER, None),
        ("head",          (9.5, 106, -3),     (0.8, 6, 6),   SILVER, None),
        ("head",          (-4, 101.2, -9.6),  (8, 1.5, 0.8), DARK, None),
        ("right_forearm", (-31, 66, -6),      (12.5, 2, 12), SILVER, None),
        ("left_forearm",  (18.5, 66, -6),     (12.5, 2, 12), SILVER, None),
        ("right_shin",    (-14, 8, -12.3),    (11, 10, 0.8), SILVER, "vent"),
        ("left_shin",     (3, 8, -12.3),      (11, 10, 0.8), SILVER, "vent"),
        ("pelvis",        (-17, 52, -5),      (1.5, 7, 10),  SBLUE, None),
        ("pelvis",        (15.5, 52, -5),     (1.5, 7, 10),  SBLUE, None),
        ("shoulder_launcher", (-17, 106.5, -15.5), (8, 5.5, 1.5), DARK, None),
        ("shoulder_launcher", (-17, 103, -9), (8, 1.5, 8),   GOLD, None),
    ],
}

for name, specs in SPECS.items():
    geo_path = f"{BASE}/geo/{name}.geo.json"
    tex_path = f"{BASE}/textures/entity/{name}.png"
    g = json.load(open(geo_path))
    geo = g["minecraft:geometry"][0]
    bones = {b["name"]: b for b in geo["bones"]}
    rects = occupied_rects(g)
    img = Image.open(tex_path).convert("RGBA")
    draw = ImageDraw.Draw(img)
    added = 0
    for bone_name, origin, size, pal, accent in specs:
        sx, sy, sz = size
        w = 2 * (ceil(sx) + ceil(sz)) + 2
        h = ceil(sz) + ceil(sy) + 2
        u, v = alloc(rects, w, h)
        cube = {"origin": list(origin), "size": list(size), "uv": [u, v]}
        bones[bone_name].setdefault("cubes", []).append(cube)
        paint_box(draw, u, v, ceil(sx), ceil(sy), ceil(sz), pal, accent)
        added += 1
    json.dump(g, open(geo_path, "w"), indent=2)
    img.save(tex_path)
    print(f"{name}: +{added} cubes")

print("DONE")
