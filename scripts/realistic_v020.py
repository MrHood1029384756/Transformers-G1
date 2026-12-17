import json
import os
import random

from PIL import Image, ImageDraw

BASE = "src/main/resources/assets/transformers_g1"
GEO_DIR = os.path.join(BASE, "geo")
TEX_DIR = os.path.join(BASE, "textures", "entity")
DATA_OUT = "src/main/resources/data/transformers_g1"
TEX = 1024

TRANSFORMERS = ["optimus_prime", "megatron", "soundwave", "ratchet"]
VEHICLES = ["optimus_prime_vehicle", "megatron_vehicle", "soundwave_vehicle", "ratchet_vehicle"]
TARGET_ROBOT = 500
TARGET_VEHICLE = 500


class Guillotine:
    def __init__(self):
        self.free = [(0, 0, TEX, TEX)]

    def carve(self, x, y, w, h):
        x = max(0, x)
        y = max(0, y)
        w = min(w, TEX - x)
        h = min(h, TEX - y)
        result = []
        for fx, fy, fw, fh in self.free:
            if x + w <= fx or fx + fw <= x or y + h <= fy or fy + fh <= y:
                result.append((fx, fy, fw, fh))
                continue
            if fx < x:
                result.append((fx, fy, x - fx, fh))
            if x + w < fx + fw:
                result.append((x + w, fy, fx + fw - x - w, fh))
            mid_x = max(fx, x)
            mid_x2 = min(fx + fw, x + w)
            if mid_x2 > mid_x:
                if fy < y:
                    result.append((mid_x, fy, mid_x2 - mid_x, y - fy))
                if y + h < fy + fh:
                    result.append((mid_x, y + h, mid_x2 - mid_x, fy + fh - y - h))
        self.free = result

    def alloc(self, w, h, occupied=None):
        import math
        w = max(4, math.ceil(w))
        h = max(4, math.ceil(h))
        candidates = []
        for fx, fy, fw, fh in self.free:
            if fw >= w and fh >= h:
                waste = fw * fh - w * h
                candidates.append((waste, fx, fy, fw, fh))
        candidates.sort()
        for _, x, y, fw, fh in candidates:
            if occupied is not None:
                rect = (x, y, w, h)
                if any(self._hit(rect, o) for o in occupied):
                    continue
            self.free.remove((x, y, fw, fh))
            if fw - w > 0:
                self.free.append((x + w, y, fw - w, h))
            if fh - h > 0:
                self.free.append((x, y + h, fw, fh - h))
            return (x, y)
        return None

    @staticmethod
    def _hit(a, b):
        return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


def load_geo(name):
    with open(os.path.join(GEO_DIR, f"{name}.geo.json"), encoding="utf-8") as f:
        return json.load(f)


def save_geo(name, geo):
    with open(os.path.join(GEO_DIR, f"{name}.geo.json"), "w", encoding="utf-8") as f:
        json.dump(geo, f, indent=2)


def all_cubes(geo):
    out = []
    for entry in geo["minecraft:geometry"]:
        for bone in entry["bones"]:
            for cube in bone.get("cubes", []):
                out.append((bone["name"], cube))
    return out


def face_rects(u, v, w, h, d):
    return [
        (u + d, v, w, d),
        (u + d + w, v, w, d),
        (u, v + d, d, h),
        (u + d, v + d, w, h),
        (u + d + w, v + d, d, h),
        (u + 2 * d + w, v + d, w, h),
    ]


def detail_kind(bone, rng):
    if "shin" in bone or "leg" in bone:
        return rng.choice(["plate", "slats", "piston", "greeble", "pipe"])
    if "arm" in bone or "cannon" in bone or "launcher" in bone or "barrel" in bone:
        return rng.choice(["plate", "pipe", "greeble", "piston", "slats"])
    if "head" in bone:
        return rng.choice(["greeble", "plate"])
    return rng.choice(["plate", "slats", "greeble", "pipe", "greeble", "plate"])


def clamp_size(value, lo, hi):
    return max(lo, min(hi, value))


def make_detail(kind, rng, fw, fh):
    if kind == "plate":
        pw = clamp_size(rng.uniform(0.45, 0.9) * fw, 1.5, 14)
        ph = clamp_size(rng.uniform(0.35, 0.8) * fh, 1.5, 14)
        return [(pw, ph, rng.uniform(0.6, 1.4))]
    if kind == "slats":
        n = rng.randint(2, 4)
        sw = clamp_size((fw / (n * 1.8)), 1.0, 4)
        sh = clamp_size(fh * rng.uniform(0.4, 0.8), 1.5, 12)
        return [(sw, sh, 0.6)] * n
    if kind == "pipe":
        n = rng.randint(2, 4)
        return [(clamp_size(rng.uniform(1.2, 2.6), 1, 4),
                 clamp_size(rng.uniform(1.2, 2.6), 1, 4),
                 rng.uniform(1.6, 3.0))] * n
    if kind == "piston":
        return [(clamp_size(fw * 0.35, 1.5, 6), clamp_size(fh * 0.4, 2, 8), 1.8),
                (clamp_size(fw * 0.22, 1, 4), clamp_size(fh * 0.3, 1.5, 6), 1.2)]
    pw = clamp_size(rng.uniform(1.5, 4.5), 1, 6)
    ph = clamp_size(rng.uniform(1.5, 4.5), 1, 6)
    return [(pw, ph, rng.uniform(0.8, 2.0))]


def face_planes(ox, oy, oz, sx, sy, sz):
    return {
        "+y": (oy + sy, "y", 1),
        "-y": (oy, "y", -1),
        "+x": (ox + sx, "x", 1),
        "-x": (ox, "x", -1),
        "+z": (oz + sz, "z", 1),
        "-z": (oz, "z", -1),
    }


def add_detail_cubes(geo, target, seed):
    import math
    rng = random.Random(seed)
    total_before = len(all_cubes(geo))
    alloc = Guillotine()
    for bone_name, cube in all_cubes(geo):
        u, v = cube["uv"]
        w, h, d = [max(1, int(round(x))) for x in cube["size"]]
        rect_w, rect_h = 2 * (w + d), d + h
        alloc.carve(u, v, rect_w, rect_h)

    base = list(all_cubes(geo))
    occupied = []
    for bone_name, cube in base:
        u, v = cube["uv"]
        sx, sy, sz = [max(1.0, abs(float(x))) for x in cube["size"]]
        occupied.append((u, v, 2 * (math.ceil(sx) + math.ceil(sz)), math.ceil(sz) + math.ceil(sy)))
    attempts = 0
    while len(all_cubes(geo)) < target and attempts < 4000:
        attempts += 1
        bone_name, cube = base[rng.randrange(len(base))]
        origin = cube["origin"]
        sx, sy, sz = cube["size"]
        sx, sy, sz = max(1, abs(sx)), max(1, abs(sy)), max(1, abs(sz))
        planes = face_planes(origin[0], origin[1], origin[2], sx, sy, sz)
        face = rng.choice(list(planes.keys()))
        kind = detail_kind(bone_name, rng)
        if face in ("+y", "-y"):
            fw, fh = sx, sz
        elif face in ("+x", "-x"):
            fw, fh = sz, sy
        else:
            fw, fh = sx, sy
        if fw < 4 or fh < 4:
            continue
        for pw, ph, t in make_detail(kind, rng, fw, fh):
            if len(all_cubes(geo)) >= target:
                break
            pw, ph, t = float(pw), float(ph), float(t)
            ux = rng.uniform(0.0, max(0.0, fw - pw))
            uy = rng.uniform(0.0, max(0.0, fh - ph))
            off = rng.uniform(0.35, 0.8)
            if face in ("+y", "-y"):
                foot_w, foot_h = 2 * (pw + ph), ph + t
            elif face in ("+x", "-x"):
                foot_w, foot_h = 2 * (t + pw), pw + ph
            else:
                foot_w, foot_h = 2 * (pw + t), ph + t
            u, v = alloc.alloc(foot_w, foot_h, occupied)
            if u is None:
                continue
            if face == "+y":
                origin_d = (origin[0] + ux, origin[1] + sy + off, origin[2] + uy)
                size_d = (pw, t, ph)
            elif face == "-y":
                origin_d = (origin[0] + ux, origin[1] - off - t, origin[2] + uy)
                size_d = (pw, t, ph)
            elif face == "+x":
                origin_d = (origin[0] + sx + off, origin[1] + uy, origin[2] + ux)
                size_d = (t, ph, pw)
            elif face == "-x":
                origin_d = (origin[0] - off - t, origin[1] + uy, origin[2] + ux)
                size_d = (t, ph, pw)
            elif face == "+z":
                origin_d = (origin[0] + ux, origin[1] + uy, origin[2] + sz + off)
                size_d = (pw, ph, t)
            else:
                origin_d = (origin[0] + ux, origin[1] + uy, origin[2] - off - t)
                size_d = (pw, ph, t)
            new_cube = {"origin": [round(origin_d[0], 2), round(origin_d[1], 2), round(origin_d[2], 2)],
                        "size": [round(size_d[0], 2), round(size_d[1], 2), round(size_d[2], 2)],
                        "uv": [u, v]}
            occupied.append((u, v, foot_w, foot_h))
            for entry in geo["minecraft:geometry"]:
                for bone in entry["bones"]:
                    if bone["name"] == bone_name:
                        bone.setdefault("cubes", []).append(new_cube)
    return total_before, len(all_cubes(geo))


def gradient_face(draw, rx, ry, rw, rh, base, dark, light, rng, weather=True):
    if rw < 1 or rh < 1:
        return
    for y in range(ry, ry + rh):
        t = (y - ry) / max(1, rh - 1)
        k = 1.10 - 0.22 * t
        c = tuple(min(255, max(0, int(ch * k))) for ch in base) + (255,)
        draw.line([(rx, y), (rx + rw - 1, y)], fill=c)
    if rw >= 2 and rh >= 2:
        draw.rectangle([rx, ry, rx + rw - 1, ry + rh - 1], outline=dark + (255,), width=1)
        draw.line([(rx + 1, ry + 1), (rx + rw - 2, ry + 1)], fill=light + (255,))
    if weather and rw > 4 and rh > 4:
        specks = max(1, int(rw * rh / 55))
        for _ in range(specks):
            px = rx + rng.randint(1, rw - 2)
            py = ry + rng.randint(1, rh - 2)
            if rng.random() < 0.5:
                draw.point((px, py), fill=dark + (255,))
            else:
                draw.point((px, py), fill=light + (255,))
        if rw > 12:
            seam = rx + rng.randint(rw // 3, 2 * rw // 3)
            draw.line([(seam, ry + 1), (seam, ry + rh - 2)], fill=dark + (255,))
        if rng.random() < 0.4:
            sx0 = rx + rng.randint(1, max(1, rw - 5))
            sy0 = ry + rng.randint(1, max(1, rh - 3))
            length = rng.randint(3, min(9, rw - 2))
            for i in range(length):
                if sx0 + i < rx + rw:
                    draw.point((sx0 + i, sy0), fill=dark + (255,))


def paint_cube_faces(draw, cube, pal, rng, weather=True):
    u, v = cube["uv"]
    w, h, d = [max(1, int(round(abs(x)))) for x in cube["size"]]
    base, dark, light = pal
    rects = face_rects(u, v, w, h, d)
    kinds = ["top", "bottom", "side", "front", "side", "back"]
    for (rx, ry, rw, rh), kind in zip(rects, kinds):
        rx, ry = max(0, rx), max(0, ry)
        rw, rh = min(rw, TEX - rx), min(rh, TEX - ry)
        col = base
        if kind == "top":
            col = light
        elif kind == "bottom":
            col = dark
        gradient_face(draw, rx, ry, rw, rh, col, dark, light, rng, weather)


def head_front_rect(geo):
    best = None
    for entry in geo["minecraft:geometry"]:
        for bone in entry["bones"]:
            if bone["name"] != "head":
                continue
            for cube in bone.get("cubes", []):
                vol = abs(cube["size"][0] * cube["size"][1] * cube["size"][2])
                if best is None or vol > best[0]:
                    best = (vol, cube)
    if best is None:
        return None
    cube = best[1]
    u, v = cube["uv"]
    w, h, d = [max(1, int(round(abs(x)))) for x in cube["size"]]
    rx, ry, rw, rh = u + d, v + d, w, h
    return (rx, ry, rw, rh)


def paint_optimus_face(draw, rect, rng):
    x, y, w, h = rect
    helmet = (24, 52, 148)
    dark = (14, 30, 88)
    silver = (208, 214, 224)
    grey = (150, 158, 170)
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=helmet + (255,))
    for i in range(0, w, 7):
        draw.line([(x + i, y), (x + i, y + h - 1)], fill=dark + (255,))
    fy = y + int(h * 0.34)
    fh = h - int(h * 0.34)
    draw.rectangle([x + 1, fy, x + w - 2, y + h - 2], fill=grey + (255,))
    draw.rectangle([x + 2, fy + int(fh * 0.42), x + w - 3, y + h - 2], fill=silver + (255,))
    for mx in (x + w // 3, x + 2 * w // 3):
        draw.line([(mx, y + h - int(fh * 0.30)), (mx, y + h - 3)], fill=(60, 64, 72, 255))
    eye_y = fy + int(fh * 0.14)
    eye_w = max(2, w // 6)
    for ex in (x + int(w * 0.18), x + int(w * 0.66)):
        draw.rectangle([ex, eye_y, ex + eye_w, eye_y + max(1, h // 14)], fill=(110, 240, 255, 255))
        draw.rectangle([ex, eye_y, ex + eye_w // 2, eye_y + max(1, h // 14)], fill=(220, 255, 255, 255))
    return [(ex, eye_y, eye_w, max(1, h // 14))
            for ex in (x + int(w * 0.18), x + int(w * 0.66))]


def paint_megatron_face(draw, rect, rng):
    x, y, w, h = rect
    helmet = (96, 102, 112)
    dark = (52, 56, 64)
    face = (142, 148, 158)
    silver = (214, 220, 230)
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=helmet + (255,))
    draw.line([(x + w // 2, y), (x + w // 2, y + int(h * 0.30))], fill=dark + (255,), width=2)
    fy = y + int(h * 0.30)
    draw.rectangle([x + 1, fy, x + w - 2, y + h - 2], fill=face + (255,))
    draw.rectangle([x + 2, fy + int(h * 0.52), x + w - 3, y + h - 2], fill=silver + (255,))
    for mx in (x + w // 2 - 1, x + w // 2 + 1):
        draw.line([(mx, y + h - int(h * 0.24)), (mx, y + h - 3)], fill=(70, 74, 82, 255))
    eye_y = fy + int(h * 0.10)
    eye_h = max(1, h // 12)
    draw.rectangle([x + int(w * 0.20), eye_y, x + int(w * 0.44), eye_y + eye_h], fill=(255, 40, 40, 255))
    draw.rectangle([x + int(w * 0.56), eye_y, x + int(w * 0.80), eye_y + eye_h], fill=(255, 90, 90, 255))
    return [(x + int(w * 0.20), eye_y, int(w * 0.24), eye_h),
            (x + int(w * 0.56), eye_y, int(w * 0.24), eye_h)]


def paint_soundwave_face(draw, rect, rng):
    x, y, w, h = rect
    helmet = (26, 44, 110)
    dark = (12, 22, 62)
    mask = (196, 204, 218)
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=helmet + (255,))
    draw.rectangle([x + w // 2 - 1, y, x + w // 2, y + h - 1], fill=dark + (255,))
    vis_y = y + int(h * 0.26)
    vis_h = max(2, h // 6)
    draw.rectangle([x + 1, vis_y, x + w - 2, vis_y + vis_h], fill=(20, 20, 24, 255))
    draw.rectangle([x + 2, vis_y + 1, x + w - 3, vis_y + vis_h - 1], fill=(242, 36, 48, 255))
    draw.line([(x + 2, vis_y + 1), (x + w - 3, vis_y + 1)], fill=(255, 160, 170, 255))
    mask_y = vis_y + vis_h + 1
    draw.rectangle([x + 2, mask_y, x + w - 3, y + h - 2], fill=mask + (255,))
    for mx in (x + w // 3, x + 2 * w // 3):
        draw.line([(mx, mask_y + 1), (mx, y + h - 3)], fill=(120, 128, 142, 255))
    return [(x + 2, vis_y + 1, w - 4, vis_h - 1)]


def paint_ratchet_face(draw, rect, rng):
    x, y, w, h = rect
    helmet = (226, 232, 240)
    dark = (150, 156, 168)
    red = (200, 30, 34)
    silver = (210, 216, 226)
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=helmet + (255,))
    draw.rectangle([x, y, x + w - 1, y + int(h * 0.18)], fill=red + (255,))
    fy = y + int(h * 0.34)
    draw.rectangle([x + 1, fy, x + w - 2, y + h - 2], fill=silver + (255,))
    for mx in (x + w // 3, x + 2 * w // 3):
        draw.line([(mx, y + h - int(h * 0.26)), (mx, y + h - 3)], fill=(96, 102, 112, 255))
    eye_y = fy + int(h * 0.12)
    eye_w = max(2, w // 6)
    for ex in (x + int(w * 0.16), x + int(w * 0.64)):
        draw.rectangle([ex, eye_y, ex + eye_w, eye_y + max(1, h // 14)], fill=(90, 200, 255, 255))
        draw.point((ex, eye_y), fill=(220, 250, 255, 255))
    return [(ex, eye_y, eye_w, max(1, h // 14))
            for ex in (x + int(w * 0.16), x + int(w * 0.64))]


FACE_PAINTERS = {
    "optimus_prime": paint_optimus_face,
    "megatron": paint_megatron_face,
    "soundwave": paint_soundwave_face,
    "ratchet": paint_ratchet_face,
}

ROBOT_PALETTES = {
    "optimus_prime": {
        "default": ((180, 34, 32), (98, 16, 16), (232, 84, 70)),
        "leg": ((30, 62, 160), (14, 32, 92), (74, 116, 224)),
        "pelvis": ((30, 62, 160), (14, 32, 92), (74, 116, 224)),
        "head": ((24, 52, 148), (12, 28, 84), (70, 110, 210)),
        "window": ((150, 200, 255), (70, 110, 180), (225, 245, 255)),
    },
    "megatron": {
        "default": ((116, 122, 134), (58, 62, 72), (186, 192, 204)),
        "head": ((140, 146, 158), (70, 74, 84), (214, 220, 232)),
        "cannon": ((70, 74, 86), (34, 36, 44), (120, 126, 140)),
        "silver": ((198, 204, 216), (120, 126, 138), (240, 244, 252)),
    },
    "soundwave": {
        "default": ((30, 52, 128), (14, 26, 70), (66, 106, 200)),
        "head": ((26, 44, 110), (10, 20, 58), (60, 98, 190)),
        "silver": ((196, 204, 218), (120, 128, 142), (238, 244, 252)),
        "cassette": ((224, 178, 40), (150, 112, 16), (255, 224, 96)),
    },
    "ratchet": {
        "default": ((226, 232, 240), (140, 146, 158), (248, 250, 255)),
        "head": ((226, 232, 240), (140, 146, 158), (248, 250, 255)),
        "red": ((202, 30, 34), (120, 14, 16), (240, 90, 92)),
    },
}

VEHICLE_PALETTES = {
    "optimus_prime_vehicle": {"default": ((180, 34, 32), (98, 16, 16), (232, 84, 70)),
                              "cab": ((180, 34, 32), (98, 16, 16), (232, 84, 70)),
                              "tread": ((52, 54, 60), (24, 24, 28), (96, 100, 110)),
                              "wheel": ((40, 40, 44), (18, 18, 20), (78, 80, 88))},
    "megatron_vehicle": {"default": ((116, 122, 134), (58, 62, 72), (186, 192, 204)),
                         "turret": ((100, 106, 118), (50, 54, 62), (170, 178, 190)),
                         "tread": ((52, 54, 60), (24, 24, 28), (96, 100, 110))},
    "soundwave_vehicle": {"default": ((30, 52, 128), (14, 26, 70), (66, 106, 200)),
                          "silver": ((196, 204, 218), (120, 128, 142), (238, 244, 252)),
                          "cassette": ((224, 178, 40), (150, 112, 16), (255, 224, 96))},
    "ratchet_vehicle": {"default": ((232, 236, 242), (150, 156, 168), (252, 254, 255)),
                        "red": ((202, 30, 34), (120, 14, 16), (240, 90, 92)),
                        "wheel": ((40, 40, 44), (18, 18, 20), (78, 80, 88))},
}


def palette_for(palette_map, bone):
    low = bone.lower()
    for key in ("head", "cab", "turret", "cassette", "silver", "red", "tread", "wheel", "leg", "pelvis",
                "cannon", "window"):
        if key in low and key in palette_map:
            return palette_map[key]
    return palette_map["default"]


def paint_model(name, geo, seed, is_vehicle=False):
    rng = random.Random(seed)
    img = Image.new("RGBA", (TEX, TEX), (120, 124, 132, 255))
    draw = ImageDraw.Draw(img)
    emissive = Image.new("RGBA", (TEX, TEX), (0, 0, 0, 0))
    edraw = ImageDraw.Draw(emissive)
    palette_map = VEHICLE_PALETTES.get(name, ROBOT_PALETTES.get(name))
    eye_rects = []
    for bone_name, cube in all_cubes(geo):
        pal = palette_for(palette_map, bone_name)
        paint_cube_faces(draw, cube, pal, rng)
        if not is_vehicle and bone_name == "head":
            rect = head_front_rect({"minecraft:geometry": [{"bones": [{"name": bone_name, "cubes": [cube]}]}]})
            if rect and all_cubes(geo).index((bone_name, cube)) >= 0:
                big_head = max((c for b, c in all_cubes(geo) if b == "head"),
                               key=lambda c: abs(c["size"][0] * c["size"][1] * c["size"][2]))
                if cube is big_head:
                    u, v = cube["uv"]
                    w, h, d = [max(1, int(round(abs(x)))) for x in cube["size"]]
                    rect = (u + d, v + d, w, h)
                    eye_rects = FACE_PAINTERS[name](draw, rect, rng)
    for ex, ey, ew, eh in eye_rects:
        edraw.rectangle([ex, ey, ex + ew, ey + eh], fill=(255, 255, 255, 255))
    weather_all(img, rng)
    img.save(os.path.join(TEX_DIR, f"{name}.png"))
    emissive.save(os.path.join(TEX_DIR, f"{name}_emissive.png"))
    return len(eye_rects)


def weather_all(img, rng):
    draw = ImageDraw.Draw(img)
    for _ in range(900):
        x = rng.randrange(TEX)
        y = rng.randrange(TEX)
        r, g, b, a = img.getpixel((x, y))
        if a < 200:
            continue
        if rng.random() < 0.5:
            k = rng.uniform(0.82, 0.93)
        else:
            k = rng.uniform(1.04, 1.12)
        draw.point((x, y), fill=(min(255, int(r * k)), min(255, int(g * k)), min(255, int(b * k)), 255))


def process(name, target, seed, is_vehicle=False):
    geo = load_geo(name)
    before, after = add_detail_cubes(geo, target, seed)
    description = geo["minecraft:geometry"][0]["description"]
    description["texture_width"] = TEX
    description["texture_height"] = TEX
    save_geo(name, geo)
    eyes = paint_model(name, geo, seed + 1, is_vehicle)
    print(f"{name}: {before} -> {after} cubes, eyes painted: {eyes}")


def main():
    for i, name in enumerate(TRANSFORMERS):
        process(name, TARGET_ROBOT, seed=1000 + i * 77)
    for i, name in enumerate(VEHICLES):
        process(name, TARGET_VEHICLE, seed=5000 + i * 77, is_vehicle=True)
    print("ГОТОВО")


if __name__ == "__main__":
    main()
