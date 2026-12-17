import json, math, random, subprocess
from PIL import Image, ImageDraw, ImageFilter

BASE = "src/main/resources/assets/transformers_g1"

def ceil(v):
    return int(math.ceil(v))

def occupied(geo):
    out = []
    for b in geo["minecraft:geometry"][0]["bones"]:
        for c in b.get("cubes", []):
            u, v = c["uv"]
            sx, sy, sz = c["size"]
            out.append((u, v, u + 2 * (sx + sz), v + sz + sy))
    return out

def alloc(rects, w, h, tw, th):
    y = 0
    while y + h <= th:
        x = 0
        while x + w <= tw:
            ok = True
            for a, b, c, d in rects:
                if x < c + 4 and a - 4 < x + w and y < d + 4 and b - 4 < y + h:
                    ok = False
                    break
            if ok:
                rects.append((x, y, x + w, y + h))
                return x, y
            x += 4
        y += 4
    return None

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
    rnd = random.Random(u * 7 + v * 13 + sx)
    for rx, ry, rw, rh, col in regions:
        for yy in range(ry, ry + rh):
            t = (yy - ry) / max(1, rh - 1)
            c = tuple(min(255, int(ch * (1.07 - 0.15 * t))) for ch in col) + (255,)
            draw.line([(rx, yy), (rx + rw - 1, yy)], fill=c)
        draw.rectangle([rx, ry, rx + rw - 1, ry + rh - 1], outline=(14, 18, 30, 255), width=1)
        for _ in range(max(1, (rw * rh) // 90)):
            px, py = rx + rnd.randrange(max(1, rw)), ry + rnd.randrange(max(1, rh))
            if rw > 3 and rh > 3:
                shade = rnd.choice([(250, 250, 250), (12, 12, 12)])
                draw.point((px, py), fill=shade + (rnd.randint(28, 55),))
    fx, fy = u + sz, v + sz
    if sx < 4 or sy < 4:
        accent = None
    if accent == "eyes" or accent == "visor":
        draw.rectangle([fx, fy, fx + sx - 1, fy + sy - 1], fill=(242, 36, 48, 255))
        draw.line([(fx, fy), (fx + sx - 1, fy)], fill=(255, 165, 175, 255))
    elif accent == "emblem":
        cx, cy = fx + sx // 2, fy + sy // 2
        draw.polygon([(cx, cy - 6), (cx + 6, cy), (cx, cy + 6), (cx - 6, cy)], fill=(150, 62, 205, 255))
        draw.polygon([(cx, cy - 3), (cx + 3, cy), (cx, cy + 3), (cx - 3, cy)], fill=(70, 20, 110, 255))
    elif accent == "cassette":
        draw.rectangle([fx + 1, fy + 1, fx + sx - 2, fy + sy - 2], fill=(228, 230, 238, 255))
        draw.rectangle([fx + 3, fy + 3, fx + sx - 4, fy + sy - 4], outline=(238, 190, 42, 255), width=2)
        draw.rectangle([fx + sx // 2 - 8, fy + 6, fx + sx // 2 + 8, fy + sy - 6], fill=(25, 30, 40, 255))
        draw.rectangle([fx + sx // 2 - 5, fy + 9, fx + sx // 2 + 5, fy + sy - 9], outline=(90, 96, 108, 255))
    elif accent == "speaker":
        draw.rectangle([fx + 1, fy + 1, fx + sx - 2, fy + sy - 2], fill=(226, 230, 238, 255))
        for gx in range(fx + 2, fx + sx - 2, 3):
            draw.line([(gx, fy + 2), (gx, fy + sy - 3)], fill=(40, 48, 62, 255))
    elif accent == "glass":
        draw.rectangle([fx, fy, fx + sx - 1, fy + sy - 1], fill=(120, 190, 230, 255))
        draw.line([(fx + 1, fy + sy - 2), (fx + sx - 2, fy + 1)], fill=(220, 245, 255, 255))
    elif accent == "cross":
        draw.rectangle([fx, fy, fx + sx - 1, fy + sy - 1], fill=(232, 236, 242, 255))
        mx, my = fx + sx // 2, fy + sy // 2
        draw.rectangle([mx - 2, fy + 2, mx + 1, fy + sy - 3], fill=(200, 40, 44, 255))
        draw.rectangle([fx + 2, my - 2, fx + sx - 3, my + 1], fill=(200, 40, 44, 255))
    elif accent == "light":
        draw.rectangle([fx, fy, fx + sx - 1, fy + sy - 1], fill=(255, 222, 98, 255))
        draw.line([(fx, fy), (fx + sx - 1, fy)], fill=(255, 250, 220, 255))
    elif accent == "red":
        draw.rectangle([fx, fy, fx + sx - 1, fy + sy - 1], fill=(200, 40, 44, 255))
        draw.line([(fx, fy), (fx + sx - 1, fy)], fill=(244, 96, 100, 255))
    elif accent == "blue":
        draw.rectangle([fx, fy, fx + sx - 1, fy + sy - 1], fill=(30, 80, 200, 255))
        draw.line([(fx, fy), (fx + sx - 1, fy)], fill=(120, 170, 250, 255))

def add_cubes(geo, tex_img, draw, specs, rects, tw, th):
    bones = {b["name"]: b for b in geo["minecraft:geometry"][0]["bones"]}
    added = []
    for bone_name, origin, size, pal, accent in specs:
        sx, sy, sz = size
        w = 2 * (ceil(sx) + ceil(sz)) + 2
        h = ceil(sz) + ceil(sy) + 2
        pos = alloc(rects, w, h, tw, th)
        if pos is None:
            raise RuntimeError(f"no UV space for {bone_name} {origin}")
        u, v = pos
        cube = {"origin": list(origin), "size": list(size), "uv": [u, v]}
        bones[bone_name].setdefault("cubes", []).append(cube)
        paint_box(draw, u, v, ceil(sx), ceil(sy), ceil(sz), pal, accent)
        added.append(cube)
    return added

def weather(path, seed):
    rnd = random.Random(seed)
    img = Image.open(path).convert("RGBA")
    w, h = img.size
    base = img.copy()
    gray = base.convert("L")
    painted = base.getchannel("A").point(lambda a: 255 if a > 8 else 0)
    edges = gray.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 28 else 0)
    near = edges.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.6))
    out = img.copy()
    scratch = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scratch)
    for _ in range(16 * max(1, w // 256)):
        x, y = rnd.randrange(w), rnd.randrange(h)
        if base.getpixel((x, y))[3] == 0:
            continue
        ang = rnd.choice([-1, 0, 1])
        for i in range(rnd.randint(4, 20)):
            px, py = x + i, y + i * ang
            if 0 <= px < w and 0 <= py < h and base.getpixel((px, py))[3] > 0:
                sd.point((px, py), fill=rnd.choice([(250, 250, 250), (15, 15, 15)]) + (rnd.randint(26, 60),))
    out = Image.alpha_composite(out, scratch)
    noise = Image.effect_noise((w, h), 60)
    from PIL import ImageChops
    chip = ImageChops.multiply(near, noise.point(lambda v: 255 if v > 128 else 0))
    layer = Image.new("RGBA", (w, h), (235, 238, 242, 255))
    layer.putalpha(ImageChops.multiply(ImageChops.multiply(chip, painted),
                                       noise.point(lambda v: min(75, v * 75 // 128))))
    out = Image.alpha_composite(out, layer)
    layer2 = Image.new("RGBA", (w, h), (20, 22, 28, 255))
    layer2.putalpha(ImageChops.multiply(ImageChops.multiply(near, noise), painted))
    out = Image.alpha_composite(out, layer2)
    out.save(path)

def vehicle_texture_realism(path, geo, seed):
    rnd = random.Random(seed)
    img = Image.open(path).convert("RGBA")
    draw = ImageDraw.Draw(img, "RGBA")
    for b in geo["minecraft:geometry"][0]["bones"]:
        for c in b.get("cubes", []):
            u, v = c["uv"]
            sx, sy, sz = c["size"]
            sx, sy, sz = ceil(sx), ceil(sy), ceil(sz)
            regions = [
                (u + sz, v, sx, sz, True),
                (u + sz + sx, v, sx, sz, True),
                (u, v + sz, sz, sy, True),
                (u + sz, v + sz, sx, sy, False),
                (u + sz + sx, v + sz, sz, sy, False),
                (u + 2 * sz + sx, v + sz, sx, sy, False),
            ]
            for rx, ry, rw, rh, is_side in regions:
                if rw < 3 or rh < 3:
                    continue
                grime_h = max(2, int(rh) // 3)
                for yy in range(ry + rh - grime_h, ry + rh):
                    t = (yy - (ry + rh - grime_h)) / max(1, grime_h - 1)
                    draw.line([(rx, yy), (rx + rw - 1, yy)], fill=(25, 22, 20, int(30 + 45 * t)))
                for gx in range(rx + 4, rx + int(rw) - 3, 9):
                    draw.line([(gx, ry + 1), (gx, ry + rh - 1)], fill=(15, 18, 26, 40))
                for _ in range(max(1, (rw * rh) // 120)):
                    px, py = rx + rnd.randrange(rw), ry + rnd.randrange(rh)
                    draw.point((px, py), fill=(235, 238, 240, rnd.randint(30, 65)))
                for _ in range(max(1, (rw * rh) // 150)):
                    px, py = rx + rnd.randrange(rw), ry + rnd.randrange(rh)
                    draw.point((px, py), fill=(12, 12, 14, rnd.randint(30, 60)))
    img.save(path)

# ============ palettes ============
GUNMETAL = ((118, 126, 138), (66, 72, 82), (188, 196, 210))
STEEL_D  = ((52, 58, 68), (30, 34, 42), (96, 104, 120))
SILVER   = ((192, 200, 214), (132, 140, 154), (238, 242, 252))
SBLACK   = ((30, 34, 40), (18, 20, 26), (58, 64, 76))
RED      = ((200, 40, 44), (140, 22, 26), (244, 96, 100))
NAVY     = ((28, 44, 110), (16, 26, 66), (58, 92, 178))
SBLUE    = ((30, 52, 128), (16, 30, 78), (62, 102, 205))
WHITE    = ((232, 236, 242), (176, 182, 194), (250, 252, 255))
GOLD     = ((238, 190, 42), (172, 130, 20), (255, 228, 105))
DARKGL   = ((40, 44, 54), (24, 26, 34), (74, 80, 94))

def mirror(specs):
    out = []
    for bone, origin, size, pal, accent in specs:
        if bone.startswith("left"):
            continue
        out.append((bone, origin, size, pal, accent))
    for bone, origin, size, pal, accent in specs:
        if bone.startswith("right"):
            lb = "left" + bone[5:]
            out.append((lb, [-origin[0] - size[0], origin[1], origin[2]], size, pal, accent))
    return out

# ============ 1. MEGATRON robot rebuild ============
meg_specs = [
    ("pelvis", (-15, 66, -9), (30, 10, 18), GUNMETAL, None),
    ("pelvis", (-5, 66, -9.8), (10, 7, 2), STEEL_D, None),
    ("waist_belt", (-16, 74, -10), (32, 5, 20), STEEL_D, None),
    ("waist_belt", (-3, 74.5, -10.8), (6, 4, 2), RED, None),
    ("abdomen", (-13, 79, -8.5), (26, 15, 17), GUNMETAL, None),
    ("abdomen", (-9, 81, -10.2), (18, 10, 2), STEEL_D, None),
    ("abdomen", (-14.8, 81, -5), (1.8, 11, 11), STEEL_D, "speaker"),
    ("torso", (-20, 94, -11), (40, 26, 22), GUNMETAL, None),
    ("torso", (-16, 120, -8), (32, 3, 16), STEEL_D, None),
    ("torso", (-15, 96, 11), (30, 21, 3), STEEL_D, None),
    ("chest_plate", (-12, 97, -13.4), (24, 17, 2.5), SILVER, "emblem"),
    ("head", (-7.5, 124, -7.5), (15, 15, 15), GUNMETAL, None),
    ("head", (-9, 138.5, -9), (18, 3.5, 18), STEEL_D, None),
    ("head", (-10.2, 126, -4), (2.7, 11, 8), STEEL_D, None),
    ("head", (-5, 126, -8.8), (10, 6.5, 1.5), SILVER, None),
    ("head", (-5, 132.5, -8.8), (10, 2.5, 1.5), RED, "eyes"),
    ("right_arm", (-30, 122, -8), (15, 5, 16), STEEL_D, None),
    ("right_arm", (-29, 103, -7.5), (14, 19, 15), GUNMETAL, None),
    ("right_forearm", (-33, 83, -7), (14, 20, 14), GUNMETAL, None),
    ("right_forearm", (-31, 79, -5.5), (10, 4, 11), STEEL_D, None),
    ("right_forearm", (-32, 71, -6), (12, 8, 12), STEEL_D, None),
    ("fusion_cannon", (-33.5, 91, -4), (7, 8, 8), STEEL_D, None),
    ("fusion_cannon", (-31.5, 61, -5), (7, 30, 10), SBLACK, None),
    ("fusion_cannon", (-32.5, 83, -5.5), (9, 3, 11), GUNMETAL, None),
    ("fusion_cannon", (-32.3, 67, -5.3), (8.6, 2.5, 10.6), GUNMETAL, None),
    ("fusion_cannon", (-31, 55, -4.5), (6, 6, 9), STEEL_D, None),
    ("fusion_cannon", (-30, 93, -6), (5, 5, 7), SBLACK, None),
    ("right_leg", (-16, 55, -7), (14, 24, 14), GUNMETAL, None),
    ("right_shin", (-17, 8, -8.5), (16, 32, 17), GUNMETAL, None),
    ("right_shin", (-15.5, 36, -9.8), (13, 5, 3), STEEL_D, None),
    ("right_shin", (-18, 0, -13), (18, 8, 26), STEEL_D, None),
    ("right_shin", (-17, 0, 13), (16, 4, 4.5), STEEL_D, None),
]
meg_specs = mirror(meg_specs)
meg_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": "geometry.megatron",
            "texture_width": 1024, "texture_height": 1024,
            "visible_bounds_width": 7.0, "visible_bounds_height": 10.5,
            "visible_bounds_offset": [0, 4.8, 0]
        },
        "bones": [{"name": "root", "pivot": [0, 0, 0]},
                  {"name": "body", "parent": "root", "pivot": [0, 60, 0]},
                  {"name": "pelvis", "parent": "body", "pivot": [0, 71, 0]},
                  {"name": "waist_belt", "parent": "pelvis", "pivot": [0, 76, 0]},
                  {"name": "abdomen", "parent": "pelvis", "pivot": [0, 79, 0]},
                  {"name": "torso", "parent": "abdomen", "pivot": [0, 94, 0]},
                  {"name": "chest_plate", "parent": "torso", "pivot": [0, 105, -11]},
                  {"name": "back_barrel", "parent": "torso", "pivot": [11, 118, 12]},
                  {"name": "head", "parent": "torso", "pivot": [0, 124, 0]},
                  {"name": "right_arm", "parent": "torso", "pivot": [-22, 122, 0]},
                  {"name": "right_forearm", "parent": "right_arm", "pivot": [-26, 103, 0]},
                  {"name": "fusion_cannon", "parent": "right_forearm", "pivot": [-30, 95, 0]},
                  {"name": "left_arm", "parent": "torso", "pivot": [22, 122, 0]},
                  {"name": "left_forearm", "parent": "left_arm", "pivot": [26, 103, 0]},
                  {"name": "right_leg", "parent": "body", "pivot": [-9, 55, 0]},
                  {"name": "right_shin", "parent": "right_leg", "pivot": [-9, 40, 0]},
                  {"name": "left_leg", "parent": "body", "pivot": [9, 55, 0]},
                  {"name": "left_shin", "parent": "left_leg", "pivot": [9, 40, 0]}]
    }]
}
back_barrel = [
    ("back_barrel", (8.5, 98, 11.5), (5, 42, 5), GUNMETAL, None),
    ("back_barrel", (8, 140, 11), (6, 8, 6), STEEL_D, None),
]
meg_cubes = meg_specs + back_barrel
for b in meg_geo["minecraft:geometry"][0]["bones"]:
    if b["name"] == "back_barrel":
        b["rotation"] = [-14, 0, -16]
rects = []
img = Image.new("RGBA", (1024, 1024), (118, 126, 138, 255))
draw = ImageDraw.Draw(img)
add_cubes(meg_geo, img, draw, meg_cubes, rects, 1024, 1024)
for b in meg_geo["minecraft:geometry"][0]["bones"]:
    for c in b.get("cubes", []):
        if "rotation" in c:
            o, s = c["origin"], c["size"]
            c["pivot"] = [o[0] + s[0] / 2, o[1] + s[1] / 2, o[2] + s[2] / 2]
json.dump(meg_geo, open(f"{BASE}/geo/megatron.geo.json", "w"), indent=2)
img.save(f"{BASE}/textures/entity/megatron.png")
weather(f"{BASE}/textures/entity/megatron.png", 77)
print("megatron robot rebuilt")

# ============ 2. SOUNDWAVE robot rebuild ============
snd_specs = [
    ("pelvis", (-14, 54, -8), (28, 10, 16), NAVY, None),
    ("pelvis", (-4.5, 54, -8.8), (9, 6, 2), STEEL_D, None),
    ("waist_belt", (-15, 62, -9), (30, 4.5, 18), SBLUE, None),
    ("waist_belt", (-3, 62.5, -9.8), (6, 3, 2), GOLD, None),
    ("abdomen", (-12, 67, -7.5), (24, 13, 15), NAVY, None),
    ("abdomen", (-8, 69, -9.2), (16, 8, 2), SBLUE, "speaker"),
    ("abdomen", (-13.8, 69, -5), (1.8, 10, 11), SBLUE, None),
    ("torso", (-18, 80, -10), (36, 23, 20), NAVY, None),
    ("torso", (-14, 102.5, -7), (28, 2.5, 14), STEEL_D, None),
    ("torso", (-13, 82, 9.5), (26, 18, 2.5), NAVY, None),
    ("cassette_door", (-13, 82, -12.4), (26, 19, 2.5), WHITE, "cassette"),
    ("cassette_door", (-11, 84.5, -13.2), (22, 14, 0.9), SILVER, "speaker"),
    ("head", (-7, 105.5, -7), (14, 14, 14), NAVY, None),
    ("head", (-8.5, 119, -8.5), (17, 3, 17), SBLUE, None),
    ("head", (-2, 121.5, -8.6), (4, 3.5, 15), SILVER, None),
    ("head", (-5, 107.5, -8.4), (10, 6.5, 1.5), SILVER, None),
    ("head", (-5, 114, -8.4), (10, 2.5, 1.5), RED, "visor"),
    ("right_arm", (-27.5, 101, -7), (12, 4, 14), SBLUE, None),
    ("right_arm", (-27, 82, -6.5), (12, 19, 13), NAVY, None),
    ("right_forearm", (-29, 64, -6), (11, 18, 12), NAVY, None),
    ("right_forearm", (-27.5, 60, -4.5), (8, 4, 9), SILVER, None),
    ("right_forearm", (-28.5, 52, -5.5), (10, 8, 11), STEEL_D, None),
    ("shoulder_launcher", (-15.5, 105, -3.5), (5, 6, 7), STEEL_D, None),
    ("shoulder_launcher", (-16.5, 110, -14), (7, 7, 24), SBLUE, None),
    ("shoulder_launcher", (-15.5, 111, -20), (5, 5, 6), SBLACK, None),
    ("shoulder_launcher", (-16.8, 104, -8), (8, 1.5, 10), STEEL_D, None),
    ("right_leg", (-14, 34, -6), (11, 20, 12), NAVY, None),
    ("right_shin", (-15.5, 7, -7.5), (14, 27, 15), SBLUE, None),
    ("right_shin", (-14, 30, -9.3), (11, 4, 2.8), GOLD, None),
    ("right_shin", (-16.5, 0, -11), (16, 7, 22), STEEL_D, None),
]
snd_specs = mirror(snd_specs)
snd_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": "geometry.soundwave",
            "texture_width": 1024, "texture_height": 1024,
            "visible_bounds_width": 6.0, "visible_bounds_height": 9.0,
            "visible_bounds_offset": [0, 4.0, 0]
        },
        "bones": [{"name": "root", "pivot": [0, 0, 0]},
                  {"name": "body", "parent": "root", "pivot": [0, 50, 0]},
                  {"name": "pelvis", "parent": "body", "pivot": [0, 59, 0]},
                  {"name": "waist_belt", "parent": "pelvis", "pivot": [0, 64, 0]},
                  {"name": "abdomen", "parent": "pelvis", "pivot": [0, 67, 0]},
                  {"name": "torso", "parent": "abdomen", "pivot": [0, 80, 0]},
                  {"name": "cassette_door", "parent": "torso", "pivot": [0, 91, -10]},
                  {"name": "head", "parent": "torso", "pivot": [0, 105, 0]},
                  {"name": "shoulder_launcher", "parent": "torso", "pivot": [-13, 108, 0]},
                  {"name": "right_arm", "parent": "torso", "pivot": [-19, 100, 0]},
                  {"name": "right_forearm", "parent": "right_arm", "pivot": [-23, 82, 0]},
                  {"name": "left_arm", "parent": "torso", "pivot": [19, 100, 0]},
                  {"name": "left_forearm", "parent": "left_arm", "pivot": [23, 82, 0]},
                  {"name": "right_leg", "parent": "body", "pivot": [-8.5, 54, 0]},
                  {"name": "right_shin", "parent": "right_leg", "pivot": [-8.5, 34, 0]},
                  {"name": "left_leg", "parent": "body", "pivot": [8.5, 54, 0]},
                  {"name": "left_shin", "parent": "left_leg", "pivot": [8.5, 34, 0]}]
    }]
}
rects = []
img = Image.new("RGBA", (1024, 1024), (28, 44, 110, 255))
draw = ImageDraw.Draw(img)
add_cubes(snd_geo, img, draw, snd_specs, rects, 1024, 1024)
json.dump(snd_geo, open(f"{BASE}/geo/soundwave.geo.json", "w"), indent=2)
img.save(f"{BASE}/textures/entity/soundwave.png")
weather(f"{BASE}/textures/entity/soundwave.png", 78)
print("soundwave robot rebuilt")

# ============ 3. fp arms regen for megatron & soundwave ============
for name in ["megatron", "soundwave"]:
    g = json.load(open(f"{BASE}/geo/{name}.geo.json"))
    geo = g["minecraft:geometry"][0]
    bones = {b["name"]: b for b in geo["bones"]}
    out_bones = [{"name": "root", "pivot": [0, 0, 0]}]
    for side in ["right", "left"]:
        fb = bones[f"{side}_forearm"]
        px, py, pz = fb["pivot"]
        cubes = []
        for c in fb.get("cubes", []):
            o = list(c["origin"])
            o[0] -= px; o[1] -= py; o[2] -= pz
            cubes.append({"origin": [round(x, 2) for x in o], "size": list(c["size"]), "uv": list(c["uv"])})
        out_bones.append({"name": f"{side}_arm", "parent": "root", "pivot": [0, 0, 0], "cubes": cubes})
    out = {"format_version": "1.12.0", "minecraft:geometry": [{
        "description": {"identifier": f"geometry.fp_arms_{name}",
                        "texture_width": geo["description"]["texture_width"],
                        "texture_height": geo["description"]["texture_height"],
                        "visible_bounds_width": 2.0, "visible_bounds_height": 2.0,
                        "visible_bounds_offset": [0, 0, 0]},
        "bones": out_bones}]}
    json.dump(out, open(f"{BASE}/geo/fp_arms_{name}.geo.json", "w"), indent=2)
print("fp arms regenerated")

# ============ 4. Optimus shoulder z-fight fix + ratchet/optimus detail inset ============
for name in ["optimus_prime", "ratchet"]:
    p = f"{BASE}/geo/{name}.geo.json"
    g = json.load(open(p))
    for b in g["minecraft:geometry"][0]["bones"]:
        for c in b.get("cubes", []):
            o, s = c["origin"], c["size"]
            if name == "optimus_prime" and b["name"] in ("right_arm", "left_arm") and s[1] == 2:
                o[1] += 0.1
                c["size"] = [s[0], 2.2, s[2]]
            if b["name"].endswith("_forearm") and s[1] == 2 and s[0] > 6:
                c["origin"] = [o[0] + 0.15, o[1], o[2] + 0.15]
                c["size"] = [s[0] - 0.3, s[1], s[2] - 0.3]
            if b["name"].endswith("_shin") and s[2] <= 1.0:
                c["size"] = [s[0], s[1], s[2] + 0.15]
                c["origin"] = [o[0], o[1], o[2]]
    json.dump(g, open(p, "w"), indent=2)
print("optimus shoulders + z-fight fixed")

# ============ 5. Ratchet vehicle full rebuild ============
rv_specs = [
    ("ambulance_body", (-18, 8, -30), (36, 24, 56), WHITE, None),
    ("ambulance_body", (-16, 8, -44), (32, 16, 14), WHITE, None),
    ("ambulance_body", (-16, 24, -40), (32, 5, 10), WHITE, None),
    ("ambulance_body", (-14, 26, -44.6), (28, 9, 1.6), WHITE, "glass"),
    ("ambulance_body", (-19, 32, -30), (38, 3, 58), WHITE, None),
    ("ambulance_body", (-19, 2, -46), (38, 5, 4), STEEL_D, None),
    ("ambulance_body", (-19, 2, 26), (38, 5, 4), STEEL_D, None),
    ("ambulance_body", (-14, 12, -44.8), (6, 4, 1.6), WHITE, "light"),
    ("ambulance_body", (8, 12, -44.8), (6, 4, 1.6), WHITE, "light"),
    ("ambulance_body", (-8, 35, -8), (16, 4, 10), WHITE, "red"),
    ("ambulance_body", (-8, 35, 6), (16, 2.5, 8), SILVER, None),
    ("ambulance_body", (-18.6, 16, -12), (1.2, 14, 18), WHITE, "cross"),
    ("ambulance_body", (17.4, 16, -12), (1.2, 14, 18), WHITE, "cross"),
    ("ambulance_body", (-18.4, 11, -28), (0.8, 4, 52), WHITE, "red"),
    ("ambulance_body", (-14, 10, 26.2), (28, 20, 2), WHITE, None),
    ("ambulance_body", (-12, 35, 10), (24, 2, 12), SILVER, None),
    ("ambulance_body", (-16, 8, -22), (3, 10, 14), DARKGL, "speaker"),
    ("wheel_front_right", (-20, 0, -26), (5, 12, 12), SBLACK, "speaker"),
    ("wheel_rear_right", (-20, 0, 14), (5, 12, 12), SBLACK, "speaker"),
]
rv_specs = mirror(rv_specs)
rv_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": "geometry.ratchet_vehicle",
            "texture_width": 1024, "texture_height": 1024,
            "visible_bounds_width": 6.5, "visible_bounds_height": 3.5,
            "visible_bounds_offset": [0, 1.5, 0]
        },
        "bones": [{"name": "root", "pivot": [0, 0, 0]},
                  {"name": "ambulance_body", "parent": "root", "pivot": [0, 12, 0]},
                  {"name": "wheel_front_right", "parent": "root", "pivot": [-17.5, 6, -20]},
                  {"name": "wheel_front_left", "parent": "root", "pivot": [17.5, 6, -20]},
                  {"name": "wheel_rear_right", "parent": "root", "pivot": [-17.5, 6, 20]},
                  {"name": "wheel_rear_left", "parent": "root", "pivot": [17.5, 6, 20]}]
    }]
}
rects = []
img = Image.new("RGBA", (1024, 1024), (232, 236, 242, 255))
draw = ImageDraw.Draw(img)
add_cubes(rv_geo, img, draw, rv_specs, rects, 1024, 1024)
json.dump(rv_geo, open(f"{BASE}/geo/ratchet_vehicle.geo.json", "w"), indent=2)
img.save(f"{BASE}/textures/entity/ratchet_vehicle.png")
print("ratchet vehicle rebuilt")

# ============ 6. Optimus truck: raise smokestacks + extra cubes ============
op_path = f"{BASE}/geo/optimus_prime_vehicle.geo.json"
op_geo = json.load(open(op_path))
for b in op_geo["minecraft:geometry"][0]["bones"]:
    if b["name"] == "truck_smokestack_right":
        b["cubes"][0]["size"] = [3.5, 54, 3.5]
        b["cubes"][0]["origin"] = [-23.5, 10, -14]
        b["cubes"][1]["size"] = [4.5, 52, 4.5]
        b["cubes"][1]["origin"] = [-24.2, 16, -14.5]
    if b["name"] == "truck_smokestack_left":
        b["cubes"][0]["size"] = [3.5, 54, 3.5]
        b["cubes"][0]["origin"] = [20, 10, -14]
        b["cubes"][1]["size"] = [4.5, 52, 4.5]
        b["cubes"][1]["origin"] = [19.7, 16, -14.5]
rects = occupied(op_geo)
img = Image.open(f"{BASE}/textures/entity/optimus_prime_vehicle.png").convert("RGBA")
draw = ImageDraw.Draw(img)
add_cubes(op_geo, img, draw, [
    ("truck_cab", (-21, 44, -46), (42, 2.5, 6), RED, None),
    ("truck_chassis", (-8, 19, 20), (16, 2, 14), SILVER, None),
    ("truck_smokestack_right", (-24.3, 60, -15), (5.6, 3, 5.6), STEEL_D, None),
    ("truck_smokestack_left", (18.7, 60, -15), (5.6, 3, 5.6), STEEL_D, None),
], rects, 1024, 1024)
for b in op_geo["minecraft:geometry"][0]["bones"]:
    for c in b.get("cubes", []):
        if "rotation" in c and "pivot" not in c:
            o, s = c["origin"], c["size"]
            c["pivot"] = [o[0] + s[0] / 2, o[1] + s[1] / 2, o[2] + s[2] / 2]
json.dump(op_geo, open(op_path, "w"), indent=2)
img.save(f"{BASE}/textures/entity/optimus_prime_vehicle.png")
print("optimus truck updated")

# ============ 7. Megatron tank + Soundwave boombox extra cubes ============
mv_path = f"{BASE}/geo/megatron_vehicle.geo.json"
mv_geo = json.load(open(mv_path))
rects = occupied(mv_geo)
img = Image.open(f"{BASE}/textures/entity/megatron_vehicle.png").convert("RGBA")
draw = ImageDraw.Draw(img)
add_cubes(mv_geo, img, draw, [
    ("turret", (-5, 34, -6), (10, 3, 10), GUNMETAL, None),
    ("turret", (4, 35, 8), (1.2, 10, 1.2), STEEL_D, None),
    ("hull", (-25, 14, -50), (7, 3, 7), STEEL_D, None),
    ("hull", (18, 14, -50), (7, 3, 7), STEEL_D, None),
    ("turret_barrel", (-4.5, 25.5, -72), (9, 8, 3), STEEL_D, None),
], rects, 1024, 1024)
json.dump(mv_geo, open(mv_path, "w"), indent=2)
img.save(f"{BASE}/textures/entity/megatron_vehicle.png")

sv_path = f"{BASE}/geo/soundwave_vehicle.geo.json"
sv_geo = json.load(open(sv_path))
rects = occupied(sv_geo)
img = Image.open(f"{BASE}/textures/entity/soundwave_vehicle.png").convert("RGBA")
draw = ImageDraw.Draw(img)
add_cubes(sv_geo, img, draw, [
    ("recorder_body", (-1, 8.3, -1.6), (2, 2.5, 0.8), STEEL_D, None),
    ("recorder_body", (-4.3, 0, -2.5), (0.6, 5.5, 4.6), SBLUE, None),
    ("recorder_body", (3.7, 0, -2.5), (0.6, 5.5, 4.6), SBLUE, None),
], rects, 1024, 1024)
json.dump(sv_geo, open(sv_path, "w"), indent=2)
img.save(f"{BASE}/textures/entity/soundwave_vehicle.png")
print("vehicle extra cubes added")

# ============ 8. Vehicle texture realism pass (all 4) ============
for v, seed in [("megatron_vehicle", 11), ("optimus_prime_vehicle", 12),
                ("ratchet_vehicle", 13), ("soundwave_vehicle", 14)]:
    g = json.load(open(f"{BASE}/geo/{v}.geo.json"))
    vehicle_texture_realism(f"{BASE}/textures/entity/{v}.png", g, seed)
print("vehicle realism pass done")

# ============ 9. Blaster bulk-up ============
def bulk(name, specs):
    p = f"{BASE}/geo/{name}.geo.json"
    g = json.load(open(p))
    geo = g["minecraft:geometry"][0]
    desc = geo["description"]
    tw, th = desc["texture_width"], desc["texture_height"]
    tp = f"{BASE}/textures/item/{name}.png"
    img0 = Image.open(tp).convert("RGBA")
    if tw != img0.size[0]:
        newimg = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        newimg.paste(img0, (0, 0))
        img0 = newimg
    rects = occupied(g)
    img = img0.copy()
    draw = ImageDraw.Draw(img)
    bones = {b["name"]: b for b in geo["bones"]}
    main_bone = next(iter(bones))
    for origin, size, pal, accent in specs:
        if not isinstance(pal[0], (tuple, list)):
            pal = (pal, tuple(max(0, c - 60) for c in pal), tuple(min(255, c + 40) for c in pal))
        sx, sy, sz = size
        w = 2 * (ceil(sx) + ceil(sz)) + 2
        h = ceil(sz) + ceil(sy) + 2
        pos = alloc(rects, w, h, tw, th)
        if pos is None:
            print(f"  {name}: no space, skip {origin}")
            continue
        u, v = pos
        bones[main_bone].setdefault("cubes", []).append(
            {"origin": list(origin), "size": list(size), "uv": [u, v]})
        paint_box(draw, u, v, ceil(sx), ceil(sy), ceil(sz), pal, accent)
    json.dump(g, open(p, "w"), indent=2)
    img.save(tp)
    print(f"{name}: bulked up")

bulk("ion_blaster", [
    ((-2, 15.5, -10), (4, 4, 12), DARKGL, None),
    ((-1.2, 15.2, -11), (2.4, 2.5, 1), (30, 80, 200), "blue"),
    ((-2.5, 0, 8), (5, 7, 6), SILVER, None),
    ((-3.4, 2, -4), (1.6, 8, 6), (30, 80, 200), "blue"),
    ((-2.5, 6, -17.6), (5, 6, 3), DARKGL, None),
    ((-2.8, 12, 2), (5.6, 2, 4), STEEL_D, None),
])
bulk("ratchet_blaster", [
    ((-2, 15.5, -9), (4, 3.5, 10), DARKGL, None),
    ((-3.4, 3, -3), (1.6, 7, 5), WHITE, "red"),
    ((-2.5, 5, -16.8), (5, 5, 2.5), STEEL_D, None),
])
bulk("soundwave_blaster", [
    ((-3.4, -2, -8), (1.6, 9, 7), (30, 80, 200), "blue"),
    ((-1, 10.4, -20), (2, 3, 10), DARKGL, None),
    ((-2.8, 0.5, -31.4), (5.6, 6, 1.5), STEEL_D, None),
    ((-3.2, 4, 6), (6.4, 4, 8), DARKGL, None),
])
print("DONE")
