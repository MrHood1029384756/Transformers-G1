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

def kfs(pts):
    return {str(t): {"vector": list(v), "lerp_mode": "catmullrom"} for t, v in pts}

soundwave_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [
        {
            "description": {
                "identifier": "geometry.soundwave",
                "texture_width": 1024,
                "texture_height": 1024,
                "visible_bounds_width": 6.0,
                "visible_bounds_height": 8.5,
                "visible_bounds_offset": [0, 3.75, 0]
            },
            "bones": [
                {"name": "root", "pivot": [0, 0, 0]},
                bone("body", "root", [0, 56, 0]),
                bone("pelvis", "body", [0, 56, 0], [
                    cube((-14, 50, -8), (28, 10, 16), (0, 118)),
                    cube((-4.5, 48, -8.8), (9, 13, 17.6), (88, 118)),
                    cube((-15.5, 51, -6.5), (2.5, 8, 13), (144, 118), rotation=(0, 0, 10)),
                    cube((13.0, 51, -6.5), (2.5, 8, 13), (144, 118), rotation=(0, 0, -10), mirror=True)
                ]),
                bone("waist_belt", "pelvis", [0, 61, 0], [
                    cube((-15, 59, -9), (30, 4.5, 18), (178, 118)),
                    cube((-12, 59.5, -10), (7, 3.5, 2), (274, 118)),
                    cube((5, 59.5, -10), (7, 3.5, 2), (274, 118), mirror=True),
                    cube((-3, 59, -10.2), (6, 4.5, 2.2), (294, 118))
                ]),
                bone("abdomen", "pelvis", [0, 63, 0], [
                    cube((-12.5, 63, -7.5), (25, 14, 15), (0, 84)),
                    cube((-9, 64, -8.8), (18, 12, 2.2), (80, 84)),
                    cube((-13.8, 64, -5.5), (2.2, 11, 11), (122, 84)),
                    cube((11.6, 64, -5.5), (2.2, 11, 11), (122, 84), mirror=True)
                ]),
                bone("torso", "abdomen", [0, 77, 0], [
                    cube((-18, 77, -10), (36, 24, 20), (0, 36)),
                    cube((-16.5, 98.5, -11.5), (33, 3, 4), (112, 36), rotation=(-12, 0, 0)),
                    cube((-14, 79, 9.5), (28, 20, 4), (188, 36))
                ]),
                bone("cassette_door", "torso", [0, 79, -10.5], [
                    cube((-13.5, 79.5, -11.8), (27, 19, 2.5), (252, 36)),
                    cube((-11.5, 81.5, -12.3), (23, 15, 1.5), (312, 36))
                ]),
                bone("head", "torso", [0, 101, 0], [
                    cube((-7.5, 101, -7.5), (15, 15, 15), (0, 0)),
                    cube((-8.2, 113.5, -8.2), (16.4, 3.5, 16.4), (62, 0)),
                    cube((-2, 116.5, -8.5), (4, 4.5, 15), (130, 0)),
                    cube((-9.5, 104, -3.5), (2.2, 7.5, 7), (170, 0)),
                    cube((7.3, 104, -3.5), (2.2, 7.5, 7), (170, 0), mirror=True),
                    cube((-5.8, 102, -8.6), (11.6, 7.5, 2), (190, 0)),
                    cube((-5.5, 109.5, -8.8), (11, 3.0, 2.2), (218, 0))
                ]),
                bone("shoulder_launcher", "torso", [-13, 102, 0], [
                    cube((-15.5, 101, -3), (5, 7, 7), (246, 0)),
                    cube((-16.5, 107, -14), (7, 7, 24), (272, 0)),
                    cube((-15.5, 108, -20), (5, 5, 6), (336, 0))
                ]),
                bone("right_arm", "torso", [-20, 97, 0], [
                    cube((-30, 81, -6.5), (12, 19, 13), (0, 150)),
                    cube((-31.5, 84, -5), (2.2, 13, 10), (52, 150)),
                    cube((-28, 77, -4.5), (8, 4.5, 9), (78, 150))
                ]),
                bone("right_forearm", "right_arm", [-24, 78, 0], [
                    cube((-29.5, 58, -6), (11, 19, 12), (114, 150)),
                    cube((-31, 61, -4), (2.2, 12, 8), (162, 150)),
                    cube((-28, 50, -4.5), (8, 8, 9), (184, 150))
                ]),
                bone("left_arm", "torso", [20, 97, 0], [
                    cube((18, 81, -6.5), (12, 19, 13), (0, 150), mirror=True),
                    cube((29.3, 84, -5), (2.2, 13, 10), (52, 150), mirror=True),
                    cube((20, 77, -4.5), (8, 4.5, 9), (78, 150), mirror=True)
                ]),
                bone("left_forearm", "left_arm", [24, 78, 0], [
                    cube((18.5, 58, -6), (11, 19, 12), (114, 150), mirror=True),
                    cube((28.8, 61, -4), (2.2, 12, 8), (162, 150), mirror=True),
                    cube((20, 50, -4.5), (8, 8, 9), (184, 150), mirror=True)
                ]),
                bone("right_leg", "body", [-8.5, 52, 0], [
                    cube((-14, 29, -6), (11, 23, 12), (0, 188)),
                    cube((-12.5, 31, -7), (8, 18, 2), (48, 188)),
                    cube((-12.5, 25, -5), (8, 5, 10), (70, 188))
                ]),
                bone("right_shin", "right_leg", [-8.5, 27, 0], [
                    cube((-15.5, 5.5, -7.5), (14, 22, 15), (108, 188)),
                    cube((-14, 24, -9), (11, 6, 2.5), (168, 188), rotation=(-8, 0, 0)),
                    cube((-13.5, 8, -8.5), (10, 13, 2), (196, 188)),
                    cube((-16, 0, -11.5), (15, 5.5, 21), (222, 188))
                ]),
                bone("left_leg", "body", [8.5, 52, 0], [
                    cube((3, 29, -6), (11, 23, 12), (0, 188), mirror=True),
                    cube((4.5, 31, -7), (8, 18, 2), (48, 188), mirror=True),
                    cube((4.5, 25, -5), (8, 5, 10), (70, 188), mirror=True)
                ]),
                bone("left_shin", "left_leg", [8.5, 27, 0], [
                    cube((1.5, 5.5, -7.5), (14, 22, 15), (108, 188), mirror=True),
                    cube((3, 24, -9), (11, 6, 2.5), (168, 188), rotation=(-8, 0, 0), mirror=True),
                    cube((3.5, 8, -8.5), (10, 13, 2), (196, 188), mirror=True),
                    cube((1, 0, -11.5), (15, 5.5, 21), (222, 188), mirror=True)
                ])
            ]
        }
    ]
}

# Магнитофон отмасштабирован на 0.8: полная высота с ручкой ~6.6 ед. = 0.42 блока
SCALE = 0.8

def scaled_cube(origin, size, uv, rotation=None, mirror=False):
    c = cube([o * SCALE for o in origin], [s * SCALE for s in size], uv, rotation, mirror)
    return c

def scaled_bone(name, parent, pivot, cubes=None):
    b = bone(name, parent, [p * SCALE for p in pivot], None)
    if cubes:
        b["cubes"] = [scaled_cube(*c_args) for c_args in cubes]
    return b

soundwave_vehicle_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [
        {
            "description": {
                "identifier": "geometry.soundwave_vehicle",
                "texture_width": 1024,
                "texture_height": 1024,
                "visible_bounds_width": 2.0,
                "visible_bounds_height": 1.5,
                "visible_bounds_offset": [0, 0.3, 0]
            },
            "bones": [
                {"name": "root", "pivot": [0, 0, 0]},
                scaled_bone("recorder_body", "root", [0, 3.5, 0], [
                    ((-4.5, 0.0, -2.2), (9.0, 6.2, 4.4), (0, 0), None, False),
                    ((-2.6, 1.4, -2.5), (5.2, 3.6, 0.8), (30, 0), None, False),
                    ((-4.2, 1.4, -2.4), (1.3, 3.6, 0.5), (46, 0), None, False),
                    ((2.9, 1.4, -2.4), (1.3, 3.6, 0.5), (46, 0), None, True),
                    ((-3.5, 6.2, -1.2), (7.0, 0.7, 1.6), (56, 0), None, False),
                    ((-3.8, 6.2, 0.6), (0.8, 1.8, 0.8), (78, 0), None, False),
                    ((3.0, 6.2, 0.6), (0.8, 1.8, 0.8), (78, 0), None, True),
                    ((-3.8, 7.6, 0.6), (7.6, 0.7, 0.8), (86, 0), None, False)
                ])
            ]
        }
    ]
}

soundwave_anim = {
    "format_version": "1.8.0",
    "animations": {
        "transform_to_vehicle": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.4,
            "bones": {
                "root": {
                    "scale": kfs([(0.0, (1.0, 1.0, 1.0)), (0.6, (0.55, 0.55, 0.55)), (1.4, (0.14, 0.14, 0.14))]),
                    "position": kfs([(0.0, (0, 0, 0)), (1.4, (0, -6, 0))])
                },
                "head": {
                    "position": kfs([(0.0, (0, 0, 0)), (0.5, (0, -16, 0))]),
                    "scale": kfs([(0.4, (1.0, 1.0, 1.0)), (0.6, (0.5, 0.5, 0.5))])
                },
                "shoulder_launcher": {
                    "rotation": kfs([(0.0, (0, 0, 0)), (0.5, (90, 0, 0))]),
                    "position": kfs([(0.0, (0, 0, 0)), (0.5, (2, -13, 10))])
                },
                "right_arm": {"position": kfs([(0.0, (0, 0, 0)), (0.7, (4, -4, 0))])},
                "right_forearm": {"rotation": kfs([(0.0, (0, 0, 0)), (0.7, (-180, 0, 0))])},
                "left_arm": {"position": kfs([(0.0, (0, 0, 0)), (0.7, (-4, -4, 0))])},
                "left_forearm": {"rotation": kfs([(0.0, (0, 0, 0)), (0.7, (-180, 0, 0))])},
                "right_leg": {
                    "rotation": kfs([(0.0, (0, 0, 0)), (0.9, (-180, 0, 0))]),
                    "position": kfs([(0.0, (0, 0, 0)), (0.9, (-3, 26, 10))])
                },
                "left_leg": {
                    "rotation": kfs([(0.0, (0, 0, 0)), (0.9, (-180, 0, 0))]),
                    "position": kfs([(0.0, (0, 0, 0)), (0.9, (3, 26, 10))])
                }
            }
        },
        "transform_to_robot": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.4,
            "bones": {
                "root": {
                    "scale": kfs([(0.0, (0.14, 0.14, 0.14)), (0.8, (0.55, 0.55, 0.55)), (1.4, (1.0, 1.0, 1.0))]),
                    "position": kfs([(0.0, (0, -6, 0)), (1.4, (0, 0, 0))])
                },
                "head": {
                    "position": kfs([(0.0, (0, -16, 0)), (1.2, (0, 0, 0))]),
                    "scale": kfs([(0.0, (0.5, 0.5, 0.5)), (1.1, (1.0, 1.0, 1.0))])
                },
                "shoulder_launcher": {
                    "rotation": kfs([(0.0, (90, 0, 0)), (1.3, (0, 0, 0))]),
                    "position": kfs([(0.0, (2, -13, 10)), (1.3, (0, 0, 0))])
                },
                "right_arm": {"position": kfs([(0.0, (4, -4, 0)), (1.0, (0, 0, 0))])},
                "right_forearm": {"rotation": kfs([(0.0, (-180, 0, 0)), (1.0, (0, 0, 0))])},
                "left_arm": {"position": kfs([(0.0, (-4, -4, 0)), (1.0, (0, 0, 0))])},
                "left_forearm": {"rotation": kfs([(0.0, (-180, 0, 0)), (1.0, (0, 0, 0))])},
                "right_leg": {
                    "rotation": kfs([(0.0, (-180, 0, 0)), (0.9, (0, 0, 0))]),
                    "position": kfs([(0.0, (-3, 26, 10)), (0.9, (0, 0, 0))])
                },
                "left_leg": {
                    "rotation": kfs([(0.0, (-180, 0, 0)), (0.9, (0, 0, 0))]),
                    "position": kfs([(0.0, (3, 26, 10)), (0.9, (0, 0, 0))])
                }
            }
        },
        "idle": {
            "loop": True,
            "animation_length": 3.0,
            "bones": {
                "torso": {"position": kfs([(0.0, (0, 0, 0)), (1.5, (0, 1.0, 0)), (3.0, (0, 0, 0))])},
                "right_arm": {"rotation": kfs([(0.0, (0, 0, 2)), (1.5, (0, 0, 3.5)), (3.0, (0, 0, 2))])},
                "left_arm": {"rotation": kfs([(0.0, (0, 0, -2)), (1.5, (0, 0, -3.5)), (3.0, (0, 0, -2))])}
            }
        },
        "walk": {
            "loop": True,
            "animation_length": 1.5,
            "bones": {
                "body": {"position": kfs([(0.0, (0, 0, 0)), (0.38, (0, -1.8, 0)), (0.75, (0, 0, 0)), (1.12, (0, -1.8, 0)), (1.5, (0, 0, 0))])},
                "torso": {"rotation": kfs([(0.0, (0, -4, 0)), (0.75, (0, 4, 0)), (1.5, (0, -4, 0))])},
                "right_leg": {"rotation": kfs([(0.0, (-22, 0, 0)), (0.75, (22, 0, 0)), (1.5, (-22, 0, 0))])},
                "right_shin": {"rotation": kfs([(0.0, (6, 0, 0)), (0.38, (26, 0, 0)), (0.75, (0, 0, 0)), (1.5, (6, 0, 0))])},
                "left_leg": {"rotation": kfs([(0.0, (22, 0, 0)), (0.75, (-22, 0, 0)), (1.5, (22, 0, 0))])},
                "left_shin": {"rotation": kfs([(0.0, (0, 0, 0)), (0.75, (6, 0, 0)), (1.12, (26, 0, 0)), (1.5, (0, 0, 0))])},
                "right_arm": {"rotation": kfs([(0.0, (16, 0, 2)), (0.75, (-16, 0, 2)), (1.5, (16, 0, 2))])},
                "left_arm": {"rotation": kfs([(0.0, (-16, 0, -2)), (0.75, (16, 0, -2)), (1.5, (-16, 0, -2))])}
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
    (os.path.join(GEO_DIR, "soundwave.geo.json"), soundwave_geo),
    (os.path.join(GEO_DIR, "soundwave_vehicle.geo.json"), soundwave_vehicle_geo),
    (os.path.join(ANIM_DIR, "soundwave.animation.json"), soundwave_anim),
]:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def make_texture(out_path, bg, boxes):
    img = Image.new("RGBA", (1024, 1024), bg)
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
                c = tuple(min(255, int(ch * (1.07 - 0.15 * t))) for ch in col) + (255,)
                draw.line([(rx, y), (rx + rw - 1, y)], fill=c)
            draw.rectangle([rx, ry, rx + rw - 1, ry + rh - 1], outline=(18, 26, 52, 255), width=1)
        fx, fy = u + dz, v + dz
        if accent == "visor":
            draw.rectangle([fx + 1, fy + 1, fx + dx - 2, fy + dy - 2], fill=(242, 36, 48, 255))
            draw.line([(fx + 2, fy + 1), (fx + dx - 3, fy + 1)], fill=(255, 165, 175, 255), width=1)
        elif accent == "cassette":
            draw.rectangle([fx + 1, fy + 1, fx + dx - 2, fy + dy - 2], fill=(55, 85, 115, 255), outline=(238, 190, 42, 255), width=2)
            draw.rectangle([fx + 5, fy + 4, fx + 9, fy + 8], fill=(25, 30, 40, 255))
            draw.rectangle([fx + dx - 10, fy + 4, fx + dx - 6, fy + 8], fill=(25, 30, 40, 255))
        elif accent == "speaker":
            for sy in range(fy + 1, fy + dy - 1, 2):
                draw.line([(fx + 1, sy), (fx + dx - 2, sy)], fill=(45, 52, 65, 255), width=1)
    img.save(out_path)

BLUE   = ((28, 52, 132),   (16, 30, 82),    (62, 102, 205))
SILVER = ((192, 200, 214), (132, 140, 154), (236, 242, 252))
WHITE  = ((234, 238, 245), (176, 184, 196), (255, 255, 255))
DARK   = ((44, 50, 62),    (24, 28, 36),    (78, 86, 102))
GOLD   = ((238, 190, 42),  (172, 130, 20),  (255, 228, 105))
RED    = ((235, 38, 50),   (165, 20, 28),   (255, 125, 135))

make_texture(os.path.join(TEX_DIR, "soundwave.png"), (28, 52, 132, 255), [
    (0, 0, 15, 15, 15, BLUE, None), (62, 0, 17, 4, 17, BLUE, None), (130, 0, 4, 5, 15, SILVER, None),
    (170, 0, 3, 8, 7, SILVER, None), (190, 0, 12, 8, 2, SILVER, None), (218, 0, 11, 3, 3, RED, "visor"),
    (246, 0, 5, 7, 7, BLUE, None), (272, 0, 7, 7, 24, SILVER, None), (336, 0, 5, 5, 6, DARK, None),
    (0, 36, 36, 24, 20, BLUE, None), (112, 36, 33, 3, 4, BLUE, None), (188, 36, 28, 20, 4, BLUE, None),
    (252, 36, 27, 19, 3, GOLD, None), (312, 36, 23, 15, 2, SILVER, "cassette"),
    (0, 84, 25, 14, 15, BLUE, None), (80, 84, 18, 12, 3, SILVER, None), (122, 84, 3, 11, 11, BLUE, None),
    (0, 118, 28, 10, 16, BLUE, None), (88, 118, 9, 13, 18, DARK, None), (144, 118, 3, 8, 13, BLUE, None),
    (178, 118, 30, 5, 18, SILVER, None), (274, 118, 7, 4, 2, GOLD, None), (294, 118, 6, 5, 3, RED, None),
    (0, 150, 12, 19, 13, SILVER, None), (52, 150, 3, 13, 10, BLUE, None), (78, 150, 8, 5, 9, DARK, None),
    (114, 150, 11, 19, 12, BLUE, None), (162, 150, 3, 12, 8, SILVER, None), (184, 150, 8, 8, 9, BLUE, None),
    (0, 188, 11, 23, 12, WHITE, None), (48, 188, 8, 18, 2, SILVER, None), (70, 188, 8, 5, 10, DARK, None),
    (108, 188, 14, 22, 15, BLUE, None), (168, 188, 11, 6, 3, GOLD, None), (196, 188, 10, 13, 2, SILVER, None),
    (222, 188, 15, 6, 21, BLUE, None)
])

make_texture(os.path.join(TEX_DIR, "soundwave_vehicle.png"), (28, 52, 132, 255), [
    (0, 0, 9, 7, 5, BLUE, None), (30, 0, 6, 4, 1, GOLD, "cassette"), (46, 0, 2, 4, 1, SILVER, "speaker"),
    (56, 0, 7, 1, 2, SILVER, None), (78, 0, 1, 2, 1, DARK, None), (86, 0, 8, 1, 1, SILVER, None)
])

print("OK: soundwave models, animations, textures")
