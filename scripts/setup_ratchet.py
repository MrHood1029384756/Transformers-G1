import os
import json
from PIL import Image, ImageDraw

BASE_DIR = "src/main/resources/assets/transformers_g1"
GEO_DIR = os.path.join(BASE_DIR, "geo")
ANIM_DIR = os.path.join(BASE_DIR, "animations")
TEX_DIR = os.path.join(BASE_DIR, "textures", "entity")

for d in (GEO_DIR, ANIM_DIR, TEX_DIR):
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

# 1. Модель робота Рэтчета (6.1 блока = 97.6 ед.)
ratchet_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [
        {
            "description": {
                "identifier": "geometry.ratchet",
                "texture_width": 1024,
                "texture_height": 1024,
                "visible_bounds_width": 5.0,
                "visible_bounds_height": 7.0,
                "visible_bounds_offset": [0, 3.05, 0]
            },
            "bones": [
                {"name": "root", "pivot": [0, 0, 0]},
                bone("body", "root", [0, 44, 0]),
                bone("pelvis", "body", [0, 44, 0], [
                    cube((-11, 40, -6.5), (22, 9, 13), (0, 96)),
                    cube((-4, 38, -7.2), (8, 10, 14.4), (76, 96)),
                    cube((-12.5, 41, -5.5), (2.5, 7, 11), (126, 96), rotation=(0, 0, 12)),
                    cube((10, 41, -5.5), (2.5, 7, 11), (126, 96), rotation=(0, 0, -12), mirror=True)
                ]),
                bone("waist_belt", "pelvis", [0, 49, 0], [
                    cube((-12, 47, -7.5), (24, 4, 15), (160, 96)),
                    cube((-3.5, 46.5, -8.3), (7, 5, 2), (242, 96))
                ]),
                bone("abdomen", "pelvis", [0, 50, 0], [
                    cube((-10, 50, -6), (20, 11, 12), (0, 66)),
                    cube((-11, 51, -4.5), (2, 9, 9), (68, 66)),
                    cube((9, 51, -4.5), (2, 9, 9), (68, 66), mirror=True),
                    cube((-6, 51, -6.8), (12, 9, 2), (96, 66))
                ]),
                bone("torso", "abdomen", [0, 61, 0], [
                    cube((-14, 61, -8), (28, 18, 16), (0, 28)),
                    cube((-13, 62, -9.8), (26, 5, 3), (92, 28)),
                    cube((-13.5, 76.5, -9.5), (27, 3, 4), (92, 38), rotation=(-10, 0, 0)),
                    cube((-11, 63, 7.5), (22, 15, 3), (156, 28))
                ]),
                bone("chest_windshield_right", "torso", [-6.8, 72, -8.5], [
                    cube((-12.5, 67, -10.2), (11.5, 10, 2.5), (210, 28), rotation=(-12, 6, 0))
                ]),
                bone("chest_windshield_left", "torso", [6.8, 72, -8.5], [
                    cube((1, 67, -10.2), (11.5, 10, 2.5), (210, 28), rotation=(-12, -6, 0), mirror=True)
                ]),
                bone("back_lightbar", "torso", [0, 80, 5], [
                    cube((-8, 79, 3.5), (16, 3, 3.5), (244, 28)),
                    cube((-7.5, 80, 4), (5, 2.5, 2.5), (286, 28)),
                    cube((2.5, 80, 4), (5, 2.5, 2.5), (286, 28), mirror=True)
                ]),
                bone("head", "torso", [0, 79, 0], [
                    cube((-6.5, 79, -6.5), (13, 13, 13), (0, 0)),
                    cube((-7, 89.5, -7.2), (14, 3, 14.2), (56, 0)),
                    cube((-5.5, 80, -7.2), (11, 5.5, 2), (116, 0))
                ]),
                bone("head_crest", "head", [0, 91, -6], [
                    cube((-1.5, 91.5, -7), (3, 4.5, 13), (146, 0)),
                    cube((-5.5, 91, -7.5), (3, 6.5, 2), (182, 0), rotation=(12, 0, -24)),
                    cube((2.5, 91, -7.5), (3, 6.5, 2), (182, 0), rotation=(12, 0, 24), mirror=True)
                ]),
                bone("head_ears", "head", [0, 86, 0], [
                    cube((-8.2, 83, -3), (2, 6, 6), (196, 0)),
                    cube((6.2, 83, -3), (2, 6, 6), (196, 0), mirror=True),
                    cube((-7.8, 88.5, -0.8), (1.5, 6.5, 1.5), (216, 0)),
                    cube((6.3, 88.5, -0.8), (1.5, 6.5, 1.5), (216, 0), mirror=True)
                ]),
                bone("right_arm", "torso", [-16.5, 76, 0], [
                    cube((-25, 63, -5.5), (11, 16, 11), (0, 124)),
                    cube((-26.2, 66, -4.5), (2, 11, 9), (48, 124), rotation=(0, 0, -6)),
                    cube((-23, 60, -3.5), (7, 4, 7), (74, 124))
                ]),
                bone("right_forearm", "right_arm", [-19.5, 61, 0], [
                    cube((-24.5, 45, -5), (10, 15, 10), (106, 124)),
                    cube((-25.5, 47, -3.5), (2, 10, 7), (150, 124)),
                    cube((-23, 38.5, -3.5), (7, 6.5, 7), (172, 124))
                ]),
                bone("left_arm", "torso", [16.5, 76, 0], [
                    cube((14, 63, -5.5), (11, 16, 11), (0, 124), mirror=True),
                    cube((24.2, 66, -4.5), (2, 11, 9), (48, 124), rotation=(0, 0, 6), mirror=True),
                    cube((16, 60, -3.5), (7, 4, 7), (74, 124), mirror=True)
                ]),
                bone("left_forearm", "left_arm", [19.5, 61, 0], [
                    cube((14.5, 45, -5), (10, 15, 10), (106, 124), mirror=True),
                    cube((23.5, 47, -3.5), (2, 10, 7), (150, 124), mirror=True),
                    cube((16, 38.5, -3.5), (7, 6.5, 7), (172, 124), mirror=True)
                ]),
                bone("right_leg", "body", [-6.5, 41, 0], [
                    cube((-11.5, 23, -5), (10, 18, 10), (0, 156)),
                    cube((-10.5, 25, -5.8), (8, 13, 2), (44, 156)),
                    cube((-10, 20, -4), (7, 4, 8), (68, 156))
                ]),
                bone("right_shin", "right_leg", [-6.5, 22, 0], [
                    cube((-12.5, 4.5, -6), (12, 18, 12), (102, 156)),
                    cube((-11.5, 19, -7.2), (10, 5, 2.5), (154, 156), rotation=(-8, 0, 0)),
                    cube((-11, 7, -6.8), (9, 10, 2), (184, 156)),
                    cube((-14.2, 6, -3.5), (2.5, 8.5, 8.5), (210, 156)),
                    cube((-13, 0, -9.5), (13, 4.5, 17.5), (236, 156)),
                    cube((-12, 0, -11.5), (11, 3.5, 4), (300, 156), rotation=(10, 0, 0))
                ]),
                bone("left_leg", "body", [6.5, 41, 0], [
                    cube((1.5, 23, -5), (10, 18, 10), (0, 156), mirror=True),
                    cube((2.5, 25, -5.8), (8, 13, 2), (44, 156), mirror=True),
                    cube((3, 20, -4), (7, 4, 8), (68, 156), mirror=True)
                ]),
                bone("left_shin", "left_leg", [6.5, 22, 0], [
                    cube((0.5, 4.5, -6), (12, 18, 12), (102, 156), mirror=True),
                    cube((1.5, 19, -7.2), (10, 5, 2.5), (154, 156), rotation=(-8, 0, 0), mirror=True),
                    cube((2, 7, -6.8), (9, 10, 2), (184, 156), mirror=True),
                    cube((11.7, 6, -3.5), (2.5, 8.5, 8.5), (210, 156), mirror=True),
                    cube((0, 0, -9.5), (13, 4.5, 17.5), (236, 156), mirror=True),
                    cube((1, 0, -11.5), (11, 3.5, 4), (300, 156), rotation=(10, 0, 0), mirror=True)
                ])
            ]
        }
    ]
}

# 2. Модель скорой помощи Рэтчета
ratchet_vehicle_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [
        {
            "description": {
                "identifier": "geometry.ratchet_vehicle",
                "texture_width": 1024,
                "texture_height": 1024,
                "visible_bounds_width": 6.0,
                "visible_bounds_height": 3.5,
                "visible_bounds_offset": [0, 1.4, 0]
            },
            "bones": [
                {"name": "root", "pivot": [0, 0, 0]},
                bone("ambulance_body", "root", [0, 14, 0], [
                    cube((-18, 6, -34), (36, 26, 68), (0, 0)),
                    cube((-17, 18, -42), (34, 12, 10), (0, 100), rotation=(14, 0, 0)),
                    cube((-19, 4, -44), (38, 5, 88), (150, 100)),
                    cube((-10, 32, -16), (20, 4, 6), (0, 140)),
                    cube((-9.5, 33, -15.5), (6, 3.5, 5), (60, 140)),
                    cube((3.5, 33, -15.5), (6, 3.5, 5), (60, 140), mirror=True)
                ]),
                bone("wheel_front_right", "ambulance_body", [-17.5, 6, -24], [
                    cube((-20, 0, -30), (5, 12, 12), (100, 140))
                ]),
                bone("wheel_front_left", "ambulance_body", [17.5, 6, -24], [
                    cube((15, 0, -30), (5, 12, 12), (100, 140), mirror=True)
                ]),
                bone("wheel_rear_right", "ambulance_body", [-17.5, 6, 22], [
                    cube((-20, 0, 16), (5, 12, 12), (100, 140))
                ]),
                bone("wheel_rear_left", "ambulance_body", [17.5, 6, 22], [
                    cube((15, 0, 16), (5, 12, 12), (100, 140), mirror=True)
                ])
            ]
        }
    ]
}

# 3. Анимации Рэтчета
def kf(t, vec):
    return {str(t): {"vector": list(vec), "lerp_mode": "catmullrom"}}

def kfs(pts):
    return {str(t): {"vector": list(v), "lerp_mode": "catmullrom"} for t, v in pts}

ratchet_anim = {
    "format_version": "1.8.0",
    "animations": {
        "transform_to_vehicle": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.4,
            "bones": {
                "root": {"position": kfs([(0.0, (0, 0, 0)), (0.5, (0, -14, 0)), (1.1, (0, -40, -5)), (1.4, (0, -43, -6))])},
                "head": {
                    "rotation": kfs([(0.0, (0, 0, 0)), (0.5, (90, 0, 0))]),
                    "position": kfs([(0.0, (0, 0, 0)), (0.6, (0, -18, 3))]),
                    "scale": kfs([(0.45, (1, 1, 1)), (0.65, (0.6, 0.6, 0.6))])
                },
                "head_ears": {"rotation": kfs([(0.0, (0, 0, 0)), (0.4, (-90, 0, 0))])},
                "torso": {"position": kfs([(0.0, (0, 0, 0)), (1.0, (0, -8, -2))])},
                "abdomen": {"position": kfs([(0.0, (0, 0, 0)), (1.0, (0, -11, 0))])},
                "pelvis": {
                    "rotation": kfs([(0.0, (0, 0, 0)), (1.1, (90, 0, 0))]),
                    "position": kfs([(0.0, (0, 0, 0)), (1.1, (0, 10, 7))])
                },
                "right_arm": {
                    "rotation": kfs([(0.0, (0, 0, 0)), (1.0, (90, 0, 0))]),
                    "position": kfs([(0.0, (0, 0, 0)), (1.0, (6, -7, 6))])
                },
                "right_forearm": {"rotation": kfs([(0.0, (0, 0, 0)), (0.8, (-180, 0, 0))])},
                "left_arm": {
                    "rotation": kfs([(0.0, (0, 0, 0)), (1.0, (90, 0, 0))]),
                    "position": kfs([(0.0, (0, 0, 0)), (1.0, (-6, -7, 6))])
                },
                "left_forearm": {"rotation": kfs([(0.0, (0, 0, 0)), (0.8, (-180, 0, 0))])}
            }
        },
        "transform_to_robot": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.4,
            "bones": {
                "root": {"position": kfs([(0.0, (0, -43, -6)), (1.0, (0, -8, 0)), (1.4, (0, 0, 0))])},
                "head": {
                    "rotation": kfs([(0.0, (90, 0, 0)), (1.3, (0, 0, 0))]),
                    "position": kfs([(0.0, (0, -18, 3)), (1.3, (0, 0, 0))]),
                    "scale": kfs([(0.0, (0.6, 0.6, 0.6)), (1.1, (1, 1, 1))])
                },
                "head_ears": {"rotation": kfs([(0.0, (-90, 0, 0)), (1.4, (0, 0, 0))])},
                "torso": {"position": kfs([(0.0, (0, -8, -2)), (0.9, (0, 0, 0))])},
                "abdomen": {"position": kfs([(0.0, (0, -11, 0)), (0.9, (0, 0, 0))])},
                "pelvis": {
                    "rotation": kfs([(0.0, (90, 0, 0)), (0.8, (0, 0, 0))]),
                    "position": kfs([(0.0, (0, 10, 7)), (0.8, (0, 0, 0))])
                },
                "right_arm": {
                    "rotation": kfs([(0.0, (90, 0, 0)), (1.2, (0, 0, 0))]),
                    "position": kfs([(0.0, (6, -7, 6)), (1.0, (0, 0, 0))])
                },
                "right_forearm": {"rotation": kfs([(0.0, (-180, 0, 0)), (1.1, (0, 0, 0))])},
                "left_arm": {
                    "rotation": kfs([(0.0, (90, 0, 0)), (1.2, (0, 0, 0))]),
                    "position": kfs([(0.0, (-6, -7, 6)), (1.0, (0, 0, 0))])
                },
                "left_forearm": {"rotation": kfs([(0.0, (-180, 0, 0)), (1.1, (0, 0, 0))])}
            }
        },
        "idle": {
            "loop": True,
            "animation_length": 3.0,
            "bones": {
                "torso": {"position": kfs([(0.0, (0, 0, 0)), (1.5, (0, 0.9, 0)), (3.0, (0, 0, 0))])},
                "right_arm": {"rotation": kfs([(0.0, (0, 0, 2)), (1.5, (0, 0, 4)), (3.0, (0, 0, 2))])},
                "left_arm": {"rotation": kfs([(0.0, (0, 0, -2)), (1.5, (0, 0, -4)), (3.0, (0, 0, -2))])}
            }
        },
        "walk": {
            "loop": True,
            "animation_length": 1.4,
            "bones": {
                "body": {"position": kfs([(0.0, (0, 0, 0)), (0.35, (0, -1.8, 0)), (0.7, (0, 0, 0)), (1.05, (0, -1.8, 0)), (1.4, (0, 0, 0))])},
                "torso": {"rotation": kfs([(0.0, (0, -4, 0)), (0.7, (0, 4, 0)), (1.4, (0, -4, 0))])},
                "right_leg": {"rotation": kfs([(0.0, (-24, 0, 0)), (0.7, (24, 0, 0)), (1.4, (-24, 0, 0))])},
                "right_shin": {"rotation": kfs([(0.0, (6, 0, 0)), (0.35, (28, 0, 0)), (0.7, (0, 0, 0)), (1.4, (6, 0, 0))])},
                "left_leg": {"rotation": kfs([(0.0, (24, 0, 0)), (0.7, (-24, 0, 0)), (1.4, (24, 0, 0))])},
                "left_shin": {"rotation": kfs([(0.0, (0, 0, 0)), (0.7, (6, 0, 0)), (1.05, (28, 0, 0)), (1.4, (0, 0, 0))])},
                "right_arm": {"rotation": kfs([(0.0, (18, 0, 2)), (0.7, (-18, 0, 2)), (1.4, (18, 0, 2))])},
                "left_arm": {"rotation": kfs([(0.0, (-18, 0, -2)), (0.7, (18, 0, -2)), (1.4, (-18, 0, -2))])}
            }
        },
        "attack_right": {
            "loop": False,
            "animation_length": 0.68,
            "bones": {
                "body": {
                    "rotation": kfs([(0.0, (0, 0, 0)), (0.18, (-5, -22, 0)), (0.34, (6, 26, 0)), (0.68, (0, 0, 0))]),
                    "position": kfs([(0.0, (0, 0, 0)), (0.34, (0, -2, -4.5)), (0.68, (0, 0, 0))])
                },
                "right_arm": {"rotation": kfs([(0.0, (0, 0, 0)), (0.18, (35, -20, 15)), (0.34, (-96, 15, -10)), (0.68, (0, 0, 0))])},
                "right_forearm": {"rotation": kfs([(0.0, (0, 0, 0)), (0.18, (-50, 0, 0)), (0.34, (-10, 0, 0)), (0.68, (0, 0, 0))])}
            }
        },
        "attack_left": {
            "loop": False,
            "animation_length": 0.68,
            "bones": {
                "body": {
                    "rotation": kfs([(0.0, (0, 0, 0)), (0.18, (-5, 22, 0)), (0.34, (6, -26, 0)), (0.68, (0, 0, 0))]),
                    "position": kfs([(0.0, (0, 0, 0)), (0.34, (0, -2, -4.5)), (0.68, (0, 0, 0))])
                },
                "left_arm": {"rotation": kfs([(0.0, (0, 0, 0)), (0.18, (35, 20, -15)), (0.34, (-96, -15, 10)), (0.68, (0, 0, 0))])},
                "left_forearm": {"rotation": kfs([(0.0, (0, 0, 0)), (0.18, (-50, 0, 0)), (0.34, (-10, 0, 0)), (0.68, (0, 0, 0))])}
            }
        }
    }
}

for path, data in [
    (os.path.join(GEO_DIR, "ratchet.geo.json"), ratchet_geo),
    (os.path.join(GEO_DIR, "ratchet_vehicle.geo.json"), ratchet_vehicle_geo),
    (os.path.join(ANIM_DIR, "ratchet.animation.json"), ratchet_anim),
]:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

# 4. Генерация текстур 1024x1024
def make_texture(out_path, boxes):
    img = Image.new("RGBA", (1024, 1024), (232, 236, 242, 255))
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
            for y in range(ry, ry + rh):
                t = (y - ry) / max(1, rh - 1)
                c = tuple(min(255, int(ch * (1.06 - 0.14 * t))) for ch in col) + (255,)
                draw.line([(rx, y), (rx + rw - 1, y)], fill=c)
            draw.rectangle([rx, ry, rx + rw - 1, ry + rh - 1], outline=(55, 62, 74, 255), width=1)
        fx, fy = u + dz, v + dz
        if accent == "face":
            draw.rectangle([fx + 2, fy + 2, fx + dx - 3, fy + dy - 2], fill=(175, 184, 198, 255))
            draw.rectangle([fx + 2, fy + 3, fx + 5, fy + 5], fill=(60, 210, 255, 255))
            draw.rectangle([fx + dx - 6, fy + 3, fx + dx - 3, fy + 5], fill=(60, 210, 255, 255))
        elif accent == "windshield":
            draw.rectangle([fx + 1, fy + 1, fx + dx - 2, fy + dy - 2], fill=(75, 165, 225, 255))
            draw.line([(fx + 2, fy + dy - 2), (fx + dx - 3, fy + 2)], fill=(215, 245, 255, 255), width=2)
        elif accent == "cross":
            cx, cy = fx + dx // 2, fy + dy // 2
            draw.rectangle([cx - 1, cy - 4, cx + 1, cy + 4], fill=(210, 35, 42, 255))
            draw.rectangle([cx - 4, cy - 1, cx + 4, cy + 1], fill=(210, 35, 42, 255))
        elif accent == "van":
            draw.rectangle([u, v + dz + 11, u + 2 * dz + 2 * dx, v + dz + 15], fill=(212, 38, 44, 255))
            draw.rectangle([fx + 2, fy + 2, fx + dx - 3, fy + 9], fill=(75, 165, 225, 255))
    img.save(out_path)

W = ((236, 240, 246), (175, 182, 194), (255, 255, 255))
R = ((212, 38, 44),   (145, 22, 28),   (248, 95, 102))
D = ((52, 58, 68),    (30, 34, 40),    (88, 96, 110))
G = ((235, 188, 45),  (170, 128, 22),  (255, 226, 110))
S = ((175, 184, 198), (120, 128, 140), (220, 228, 240))

make_texture(os.path.join(TEX_DIR, "ratchet.png"), [
    (0, 0, 13, 13, 13, W, "face"), (56, 0, 14, 3, 14, W, None), (116, 0, 11, 6, 2, S, None),
    (146, 0, 3, 5, 13, D, None), (182, 0, 3, 7, 2, D, None), (196, 0, 2, 6, 6, R, None), (216, 0, 2, 7, 2, D, None),
    (0, 28, 28, 18, 16, W, None), (92, 28, 26, 5, 3, R, None), (92, 38, 27, 3, 4, W, None),
    (156, 28, 22, 15, 3, W, None), (210, 28, 12, 10, 3, W, "windshield"), (244, 28, 16, 3, 4, W, None), (286, 28, 5, 3, 3, R, None),
    (0, 66, 20, 11, 12, W, None), (68, 66, 2, 9, 9, R, None), (96, 66, 12, 9, 2, S, None),
    (0, 96, 22, 9, 13, W, None), (76, 96, 8, 10, 14, D, None), (126, 96, 3, 7, 11, R, None),
    (160, 96, 24, 4, 15, R, None), (242, 96, 7, 5, 2, G, None),
    (0, 124, 11, 16, 11, W, None), (48, 124, 2, 11, 9, W, "cross"), (74, 124, 7, 4, 7, D, None),
    (106, 124, 10, 15, 10, W, None), (150, 124, 2, 10, 7, R, None), (172, 124, 7, 7, 7, R, None),
    (0, 156, 10, 18, 10, W, None), (44, 156, 8, 13, 2, W, None), (68, 156, 7, 4, 8, D, None),
    (102, 156, 12, 18, 12, W, None), (154, 156, 10, 5, 3, R, None), (184, 156, 9, 10, 2, S, None),
    (210, 156, 3, 9, 9, D, None), (236, 156, 13, 5, 18, R, None), (300, 156, 11, 4, 4, W, None)
])

make_texture(os.path.join(TEX_DIR, "ratchet_vehicle.png"), [
    (0, 0, 36, 26, 68, W, "van"), (0, 100, 34, 12, 10, W, "windshield"),
    (150, 100, 38, 5, 88, S, None), (0, 140, 20, 4, 6, W, None), (60, 140, 6, 4, 5, R, None),
    (100, 140, 5, 12, 12, D, None)
])

print("ГОТОВО: Модели, анимации и текстуры Рэтчета успешно созданы!")
