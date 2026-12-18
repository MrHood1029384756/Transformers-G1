import json
import os

from PIL import Image, ImageDraw

BASE = os.path.join("src", "main", "resources", "assets", "transformers_g1")
GEO_DIR = os.path.join(BASE, "geo")
ANIM_DIR = os.path.join(BASE, "animations")
TEX_DIR = os.path.join(BASE, "textures", "entity")

os.makedirs(GEO_DIR, exist_ok=True)
os.makedirs(ANIM_DIR, exist_ok=True)
os.makedirs(TEX_DIR, exist_ok=True)


def cube(origin, size, uv, rotation=None, mirror=False):
    c = {"origin": list(origin), "size": list(size), "uv": list(uv)}
    if rotation is not None:
        c["rotation"] = list(rotation)
    if mirror:
        c["mirror"] = True
    return c


def bone(name, parent, pivot, cubes=None):
    b = {"name": name, "parent": parent, "pivot": list(pivot)}
    if cubes:
        b["cubes"] = cubes
    return b


# Геометрия брони Рэтчета в пропорциях игрока (кости head/body/rightArm/leftArm/rightLeg/leftLeg)
ratchet_armor_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [
        {
            "description": {
                "identifier": "geometry.ratchet_armor",
                "texture_width": 128,
                "texture_height": 128,
                "visible_bounds_width": 3.0,
                "visible_bounds_height": 3.5,
                "visible_bounds_offset": [0, 1.5, 0]
            },
            "bones": [
                bone("head", None, [0, 24, 0], [
                    cube((-4.5, 24, -4.5), (9, 9, 9), (0, 0)),
                    cube((-1.5, 33.5, -5.5), (3, 2.5, 2), (56, 0)),
                    cube((-6.2, 26, -2.5), (1.7, 4.5, 4), (56, 8)),
                    cube((4.5, 26, -2.5), (1.7, 4.5, 4), (56, 8), mirror=True)
                ]),
                bone("body", None, [0, 0, 0], [
                    cube((-4.5, 0, -2.5), (9, 12, 5), (0, 32)),
                    cube((-2.5, 4, -3.4), (5, 4, 1), (36, 32)),
                    cube((-4.6, -0.5, -2.6), (9.2, 2, 5.2), (60, 32))
                ]),
                bone("rightArm", None, [-5, 22, 0], [
                    cube((-5.5, 10, -2.5), (4.5, 12, 5), (80, 32)),
                    cube((-6, 19.5, -3), (5.5, 4, 6), (80, 54))
                ]),
                bone("leftArm", None, [5, 22, 0], [
                    cube((1, 10, -2.5), (4.5, 12, 5), (80, 32), mirror=True),
                    cube((0.5, 19.5, -3), (5.5, 4, 6), (80, 54), mirror=True)
                ]),
                bone("rightLeg", None, [-1.9, 12, 0], [
                    cube((-2.4, -1, -2.5), (4.3, 13, 5), (0, 64)),
                    cube((-2.4, 6.5, -3.3), (4.3, 2, 1), (48, 64))
                ]),
                bone("leftLeg", None, [1.9, 12, 0], [
                    cube((-1.9, -1, -2.5), (4.3, 13, 5), (0, 64), mirror=True),
                    cube((-1.9, 6.5, -3.3), (4.3, 2, 1), (48, 64), mirror=True)
                ])
            ]
        }
    ]
}

with open(os.path.join(GEO_DIR, "ratchet_armor.geo.json"), "w", encoding="utf-8") as f:
    json.dump(ratchet_armor_geo, f, indent=2)

with open(os.path.join(ANIM_DIR, "ratchet_armor.animation.json"), "w", encoding="utf-8") as f:
    json.dump({"format_version": "1.8.0", "animations": {}}, f, indent=2)


def make_texture(out_path, boxes):
    img = Image.new("RGBA", (128, 128), (232, 236, 242, 255))
    draw = ImageDraw.Draw(img)
    for u, v, dx, dy, dz, pal, accent in boxes:
        base, dark, light = pal
        regions = [
            (u + dz, v, dx, dz, light),
            (u + dz + dx, v, dx, dz, dark),
            (u, v + dz, dz, dy, dark),
            (u + dz, v + dz, dx, dy, base),
            (u + dz + dx, v + dz, dz, dy, base),
            (u + 2 * dz + dx, v + dz, dx, dy, dark),
        ]
        for rx, ry, rw, rh, col in regions:
            rx_i, ry_i = int(rx), int(ry)
            rw_i, rh_i = max(1, round(rw)), max(1, round(rh))
            for y in range(ry_i, ry_i + rh_i):
                t = (y - ry_i) / max(1, rh_i - 1)
                c = tuple(min(255, int(ch * (1.06 - 0.14 * t))) for ch in col) + (255,)
                draw.line([(rx_i, y), (rx_i + rw_i - 1, y)], fill=c)
            draw.rectangle([rx_i, ry_i, rx_i + rw_i - 1, ry_i + rh_i - 1], outline=(55, 62, 74, 255), width=1)
        fx, fy = u + dz, v + dz
        if accent == "face":
            draw.rectangle([fx + 2, fy + 2, fx + dx - 3, fy + dy - 2], fill=(175, 184, 198, 255))
            draw.rectangle([fx + 2, fy + 3, fx + 5, fy + 5], fill=(60, 210, 255, 255))
            draw.rectangle([fx + dx - 6, fy + 3, fx + dx - 3, fy + 5], fill=(60, 210, 255, 255))
        elif accent == "cross":
            cx, cy = fx + dx // 2, fy + dy // 2
            draw.rectangle([cx - 1, cy - 4, cx + 1, cy + 4], fill=(210, 35, 42, 255))
            draw.rectangle([cx - 4, cy - 1, cx + 4, cy + 1], fill=(210, 35, 42, 255))
    img.save(out_path)


W = ((236, 240, 246), (175, 182, 194), (255, 255, 255))
R = ((212, 38, 44), (145, 22, 28), (248, 95, 102))
D = ((52, 58, 68), (30, 34, 40), (88, 96, 110))

make_texture(os.path.join(TEX_DIR, "ratchet_armor.png"), [
    (0, 0, 9, 9, 9, W, "face"), (56, 0, 3, 2.5, 2, D, None), (56, 8, 1.7, 4.5, 4, R, None),
    (0, 32, 9, 12, 5, W, None), (36, 32, 5, 4, 1, W, "cross"), (60, 32, 9.2, 2, 5.2, R, None),
    (80, 32, 4.5, 12, 5, W, None), (80, 54, 5.5, 4, 6, R, None),
    (0, 64, 4.3, 13, 5, W, None), (48, 64, 4.3, 2, 1, R, None)
])

print("ГОТОВО: модель, текстура и анимации брони Рэтчета созданы!")
