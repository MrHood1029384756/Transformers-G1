import os
import json
from PIL import Image, ImageDraw

BASE_DIR = "src/main/resources/assets/transformers_g1"
GEO_DIR = os.path.join(BASE_DIR, "geo")
ANIM_DIR = os.path.join(BASE_DIR, "animations")
TEX_DIR = os.path.join(BASE_DIR, "textures", "entity")
ITEM_TEX_DIR = os.path.join(BASE_DIR, "textures", "item")

for d in (GEO_DIR, ANIM_DIR, TEX_DIR, ITEM_TEX_DIR):
    os.makedirs(d, exist_ok=True)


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


# 1. Ионный бластер (geo/ion_blaster.geo.json, текстура 256x256)
ion_blaster_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [
        {
            "description": {
                "identifier": "geometry.ion_blaster",
                "texture_width": 256,
                "texture_height": 256,
                "visible_bounds_width": 3.0,
                "visible_bounds_height": 2.5,
                "visible_bounds_offset": [0, 0.75, 0]
            },
            "bones": [
                {"name": "root", "pivot": [0, 0, 0]},
                bone("blaster_body", "root", [0, 6, 0], [
                    cube((-2.5, 3, -6), (5, 6, 14), (0, 0)),
                    cube((-3, 4, -2), (1, 3, 7), (48, 0)),
                    cube((2, 4, -2), (1, 3, 7), (48, 0), mirror=True),
                    cube((-1.5, 9, -2), (3, 2, 6), (70, 0))
                ]),
                bone("blaster_barrel", "blaster_body", [0, 6, -6], [
                    cube((-1.5, 5, -15), (3, 3, 9), (0, 26)),
                    cube((-1, 5.5, -17), (2, 2, 2), (30, 26)),
                    cube((-2, 4, -13), (4, 1, 2), (48, 26)),
                    cube((-2, 8, -13), (4, 1, 2), (48, 32))
                ]),
                bone("blaster_grip", "blaster_body", [0, 3, 0], [
                    cube((-2, -1, -3), (4, 5, 3), (0, 42), rotation=(15, 0, 0)),
                    cube((-2.5, 0, -1), (5, 2, 2), (20, 42))
                ]),
                bone("blaster_sight", "blaster_body", [0, 11, 0], [
                    cube((-1, 11, -4), (2, 3, 4), (40, 42)),
                    cube((-0.5, 14, -3), (1, 1.5, 2), (60, 42))
                ])
            ]
        }
    ]
}

# 2. Энергонная секира (geo/energon_axe.geo.json, текстура 256x256)
energon_axe_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [
        {
            "description": {
                "identifier": "geometry.energon_axe",
                "texture_width": 256,
                "texture_height": 256,
                "visible_bounds_width": 3.0,
                "visible_bounds_height": 3.5,
                "visible_bounds_offset": [0, 1.5, 0]
            },
            "bones": [
                {"name": "root", "pivot": [0, 0, 0]},
                bone("axe_handle", "root", [0, 12, 0], [
                    cube((-1.2, -2, -1.2), (2.4, 28, 2.4), (0, 0)),
                    cube((-1.8, 24, -1.8), (3.6, 3, 3.6), (14, 0)),
                    cube((-2, 2, -2), (4, 4, 4), (34, 0))
                ]),
                bone("axe_blade", "axe_handle", [1.2, 22, 0], [
                    cube((1.2, 16, -1.2), (16, 13, 2.4), (56, 0)),
                    cube((15, 18, -1.6), (4, 9, 3.2), (120, 0)),
                    cube((10, 27, -1), (9, 3, 2), (150, 0), rotation=(-20, 0, 0)),
                    cube((1.2, 14.5, -1), (10, 2, 2), (150, 10), rotation=(15, 0, 0))
                ]),
                bone("axe_emitter", "axe_handle", [0, 14, 0], [
                    cube((-2.5, 11.5, -2.5), (5, 5, 5), (0, 36)),
                    cube((-1.5, 12.5, -3.5), (3, 3, 1), (30, 36)),
                    cube((-1.5, 12.5, 2.5), (3, 3, 1), (30, 48)),
                    cube((-3.5, 12.5, -1.5), (1, 3, 3), (44, 36)),
                    cube((2.5, 12.5, -1.5), (1, 3, 3), (44, 48))
                ])
            ]
        }
    ]
}

# 3. Синий лазерный снаряд (geo/laser_blue.geo.json, текстура 64x64)
laser_blue_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [
        {
            "description": {
                "identifier": "geometry.laser_blue",
                "texture_width": 64,
                "texture_height": 64,
                "visible_bounds_width": 2.0,
                "visible_bounds_height": 2.0,
                "visible_bounds_offset": [0, 0.5, 0]
            },
            "bones": [
                {"name": "root", "pivot": [0, 0, 0]},
                bone("laser_core", "root", [0, 0, 0], [
                    cube((-2, -2, -8), (4, 4, 16), (0, 0)),
                    cube((-1, -1, -10), (2, 2, 2), (0, 24)),
                    cube((-3, -3, -7), (6, 6, 14), (0, 32))
                ])
            ]
        }
    ]
}

# 4. Анимации предметов и стоек для Оптимуса
ion_blaster_anim = {
    "format_version": "1.8.0",
    "animations": {
        "idle": {
            "loop": True,
            "animation_length": 2.0,
            "bones": {
                "blaster_body": {"position": {
                    "0.0": {"vector": [0, 0, 0]},
                    "1.0": {"vector": [0, 0.25, 0]},
                    "2.0": {"vector": [0, 0, 0]}
                }}
            }
        }
    }
}


def kfs(pts):
    return {str(t): {"vector": list(v), "lerp_mode": "catmullrom"} for t, v in pts}


optimus_stance_anims = {
    "stance_melee": {
        "loop": True,
        "animation_length": 1.0,
        "bones": {
            "torso": {"rotation": kfs([(0.0, (9, 0, 0))])},
            "head": {"rotation": kfs([(0.0, (-9, 0, 0))])},
            "right_arm": {"rotation": kfs([(0.0, (-80, 10, 6))])},
            "right_forearm": {"rotation": kfs([(0.0, (-72, 0, 0))])},
            "left_arm": {"rotation": kfs([(0.0, (-80, -10, -6))])},
            "left_forearm": {"rotation": kfs([(0.0, (-72, 0, 0))])}
        }
    },
    "stance_ranged": {
        "loop": True,
        "animation_length": 1.0,
        "bones": {
            "torso": {"rotation": kfs([(0.0, (4, 0, 0))])},
            "head": {"rotation": kfs([(0.0, (0, 0, 0))])},
            "right_arm": {"rotation": {
                "0.0": {"vector": [-92, -6, 0]},
                "0.5": {"vector": [-90, -6, 0]},
                "1.0": {"vector": [-92, -6, 0]}
            }},
            "right_forearm": {"rotation": kfs([(0.0, (-8, 0, 0))])},
            "left_arm": {"rotation": kfs([(0.0, (-48, 14, 10))])},
            "left_forearm": {"rotation": kfs([(0.0, (-75, 0, 0))])}
        }
    },
    "shoot": {
        "loop": False,
        "animation_length": 0.4,
        "bones": {
            "right_arm": {"rotation": {
                "0.0": {"vector": [-92, -6, 0]},
                "0.1": {"vector": [-102, -6, 0]},
                "0.4": {"vector": [-92, -6, 0]}
            }},
            "right_forearm": {"rotation": kfs([(0.0, (-8, 0, 0))])}
        }
    }
}

optimus_anim_path = os.path.join(ANIM_DIR, "optimus_prime.animation.json")
with open(optimus_anim_path, encoding="utf-8") as f:
    optimus_anim = json.load(f)
for name, anim in optimus_stance_anims.items():
    optimus_anim["animations"].setdefault(name, anim)
with open(optimus_anim_path, "w", encoding="utf-8") as f:
    json.dump(optimus_anim, f, indent=2)

for path, data in [
    (os.path.join(GEO_DIR, "ion_blaster.geo.json"), ion_blaster_geo),
    (os.path.join(GEO_DIR, "energon_axe.geo.json"), energon_axe_geo),
    (os.path.join(GEO_DIR, "laser_blue.geo.json"), laser_blue_geo),
    (os.path.join(ANIM_DIR, "ion_blaster.animation.json"), ion_blaster_anim),
]:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


# 5. Текстуры
def make_texture(out_path, size, bg, boxes):
    img = Image.new("RGBA", (size, size), bg)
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
            rx, ry, rw, rh = int(rx), int(ry), max(1, int(rw)), max(1, int(rh))
            for y in range(ry, ry + rh):
                t = (y - ry) / max(1, rh - 1)
                c = tuple(min(255, int(ch * (1.06 - 0.14 * t))) for ch in col) + (255,)
                draw.line([(rx, y), (rx + rw - 1, y)], fill=c)
            draw.rectangle([rx, ry, rx + rw - 1, ry + rh - 1], outline=(26, 30, 40, 255), width=1)
        fx, fy = u + dz, v + dz
        if accent == "neon" and rw >= 1 and rh >= 2:
            draw.rectangle([fx, fy, fx + rw - 1, fy + rh - 1], fill=(90, 200, 255, 255))
            if rw >= 3:
                draw.rectangle([fx + rw // 2, fy, fx + rw // 2, fy + rh - 1], fill=(220, 250, 255, 255))
        elif accent == "emitter":
            fx, fy, rw, rh = int(fx), int(fy), int(rw), int(rh)
            draw.ellipse([fx, fy, fx + rw - 1, fy + rh - 1], fill=(255, 208, 60, 255))
            draw.ellipse([fx + rw // 4, fy + rh // 4, fx + 3 * rw // 4, fy + 3 * rh // 4],
                         fill=(255, 245, 180, 255))
        elif accent == "blade" and rw >= 2 and rh >= 2:
            fx, fy, rw, rh = int(fx), int(fy), int(rw), int(rh)
            for y in range(fy, fy + rh):
                t = (y - fy) / max(1, rh - 1)
                c = (int(255 - 60 * t), int(150 + 60 * t), 40, 255)
                draw.line([(fx, y), (fx + rw - 1, y)], fill=c)
            draw.line([(fx + rw // 2, fy), (fx + rw // 2, fy + rh - 1)], fill=(255, 240, 170, 255), width=2)
    img.save(out_path)


DARKBLUE = ((26, 42, 108), (14, 24, 70), (52, 84, 180))
SILVER = ((192, 200, 214), (130, 138, 152), (238, 244, 252))
NEON = ((40, 120, 220), (20, 70, 160), (120, 220, 255))
DARK = ((40, 46, 56), (22, 26, 32), (74, 82, 96))
GOLD = ((238, 190, 42), (172, 130, 20), (255, 228, 105))
ORANGE = ((240, 120, 30), (170, 70, 12), (255, 190, 80))
CYAN = ((60, 200, 255), (30, 130, 200), (170, 240, 255))

make_texture(os.path.join(ITEM_TEX_DIR, "ion_blaster.png"), 256, (30, 36, 48, 255), [
    (0, 0, 5, 6, 14, DARKBLUE, None),
    (48, 0, 1, 3, 7, NEON, "neon"),
    (70, 0, 3, 2, 6, SILVER, None),
    (0, 26, 3, 3, 9, SILVER, None),
    (30, 26, 2, 2, 2, NEON, "neon"),
    (48, 26, 4, 1, 2, NEON, "neon"),
    (48, 32, 4, 1, 2, NEON, "neon"),
    (0, 42, 4, 5, 3, DARK, None),
    (20, 42, 5, 2, 2, SILVER, None),
    (40, 42, 2, 3, 4, DARKBLUE, None),
    (60, 42, 1, 2, 2, NEON, "neon")
])

make_texture(os.path.join(TEX_DIR, "energon_axe.png"), 256, (60, 34, 8, 255), [
    (0, 0, 2.4, 28, 2.4, DARK, None),
    (14, 0, 3.6, 3, 3.6, GOLD, None),
    (34, 0, 4, 4, 4, GOLD, None),
    (56, 0, 16, 13, 2.4, ORANGE, "blade"),
    (120, 0, 4, 9, 3.2, ORANGE, "blade"),
    (150, 0, 9, 3, 2, ORANGE, "blade"),
    (150, 10, 10, 2, 2, ORANGE, "blade"),
    (0, 36, 5, 5, 5, GOLD, "emitter"),
    (30, 36, 3, 3, 1, GOLD, "emitter"),
    (30, 48, 3, 3, 1, GOLD, "emitter"),
    (44, 36, 1, 3, 3, GOLD, "emitter"),
    (44, 48, 1, 3, 3, GOLD, "emitter")
])

make_texture(os.path.join(TEX_DIR, "laser_blue.png"), 64, (10, 20, 60, 255), [
    (0, 0, 4, 4, 16, CYAN, None),
    (0, 24, 2, 2, 2, CYAN, "neon"),
    (0, 32, 6, 6, 14, NEON, "neon")
])


# 6. Проверка UV-координат всех моделей Оптимуса
def check_uv(path, tex_dir):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    geo = data["minecraft:geometry"][0]
    desc = geo["description"]
    tw, th = desc.get("texture_width", 0), desc.get("texture_height", 0)
    errors = []
    for b in geo["bones"]:
        for c in b.get("cubes", []):
            sx, sy, sz = c["size"]
            u, v = c["uv"]
            need_w, need_h = 2 * (sz + sx), sz + sy
            if u + need_w > tw or v + need_h > th:
                errors.append(f"{b['name']}: uv({u},{v}) + {need_w}x{need_h} > {tw}x{th}")
    return tw, th, errors


checks = [
    ("geo/optimus_prime.geo.json", "entity/optimus_prime.png"),
    ("geo/optimus_prime_vehicle.geo.json", "entity/optimus_prime_vehicle.png"),
    ("geo/trailer.geo.json", "entity/trailer.png"),
    ("geo/ion_blaster.geo.json", "item/ion_blaster.png"),
    ("geo/energon_axe.geo.json", "entity/energon_axe.png"),
    ("geo/laser_blue.geo.json", "entity/laser_blue.png"),
]

print("=== Проверка UV и размеров текстур ===")
all_ok = True
for geo_rel, tex_rel in checks:
    geo_path = os.path.join(BASE_DIR, geo_rel)
    tex_path = os.path.join(BASE_DIR, "textures", tex_rel)
    tw, th, errors = check_uv(geo_path, tex_path)
    with Image.open(tex_path) as img:
        real = img.size
    size_ok = real == (tw, th)
    status = "OK" if not errors and size_ok else "FAIL"
    if status == "FAIL":
        all_ok = False
    print(f"[{status}] {geo_rel}: texture {tw}x{th} (файл {real[0]}x{real[1]})")
    for e in errors:
        print("   ", e)

print("ВСЕ UV СОВПАДАЮТ" if all_ok else "ЕСТЬ ОШИБКИ UV")
