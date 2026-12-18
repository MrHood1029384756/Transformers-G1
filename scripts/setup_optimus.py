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

# 1. High-Detail модель робота Оптимуса Прайма (8.5 блока = 136 ед.)
optimus_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [
        {
            "description": {
                "identifier": "geometry.optimus_prime",
                "texture_width": 1024,
                "texture_height": 1024,
                "visible_bounds_width": 6.0,
                "visible_bounds_height": 9.5,
                "visible_bounds_offset": [0, 4.25, 0]
            },
            "bones": [
                {"name": "root", "pivot": [0, 0, 0]},
                bone("body", "root", [0, 62, 0]),
                bone("pelvis", "body", [0, 62, 0], [
                    cube((-15, 57, -9), (30, 11, 18), (0, 128)),
                    cube((-5, 54, -9.8), (10, 14, 19.6), (96, 128)),
                    cube((-16.5, 58, -7.5), (3, 9, 15), (156, 128), rotation=(0, 0, 10)),
                    cube((13.5, 58, -7.5), (3, 9, 15), (156, 128), rotation=(0, 0, -10), mirror=True)
                ]),
                bone("waist_belt", "pelvis", [0, 68, 0], [
                    cube((-16, 66, -10), (32, 5, 20), (196, 128)),
                    cube((-13, 66.5, -11), (8, 4, 2), (300, 128)),
                    cube((5, 66.5, -11), (8, 4, 2), (300, 128), mirror=True),
                    cube((-3.5, 66, -11.3), (7, 5, 2.5), (322, 128))
                ]),
                bone("abdomen", "pelvis", [0, 71, 0], [
                    cube((-13.5, 71, -8.5), (27, 15, 17), (0, 92)),
                    cube((-10, 72, -9.8), (20, 13, 2.5), (88, 92)),
                    cube((-14.8, 72, -6), (2.5, 12, 12), (136, 92)),
                    cube((12.3, 72, -6), (2.5, 12, 12), (136, 92), mirror=True)
                ]),
                bone("torso", "abdomen", [0, 86, 0], [
                    cube((-19, 86, -11), (38, 25, 22), (0, 40)),
                    cube((-18, 109.5, -13), (36, 3, 4), (120, 40), rotation=(-14, 0, 0)),
                    cube((-15, 88, 10.5), (30, 21, 4), (200, 40)),
                    cube((-12, 108, 11), (24, 4, 3.5), (270, 40))
                ]),
                bone("chest_window_right", "torso", [-9.5, 99, -11.5], [
                    cube((-17.5, 90, -13.2), (16, 18, 3), (326, 40), rotation=(-6, 5, 0))
                ]),
                bone("chest_window_left", "torso", [9.5, 99, -11.5], [
                    cube((1.5, 90, -13.2), (16, 18, 3), (326, 40), rotation=(-6, -5, 0), mirror=True)
                ]),
                bone("head", "torso", [0, 111, 0], [
                    cube((-8.5, 111, -8.5), (17, 17, 17), (0, 0)),
                    cube((-9.2, 125.5, -9.5), (18.4, 3.5, 19), (70, 0))
                ]),
                bone("head_crest", "head", [0, 128, 0], [
                    cube((-2, 128.5, -9.2), (4, 6.5, 18), (146, 0)),
                    cube((-2.5, 126, -10.4), (5, 6, 3), (192, 0))
                ]),
                bone("facemask", "head", [0, 115, -8.5], [
                    cube((-6.5, 112, -10.2), (13, 8, 3), (210, 0)),
                    cube((-2, 112.5, -11), (4, 7.5, 2), (244, 0))
                ]),
                bone("head_ears", "head", [0, 120, 0], [
                    cube((-10.8, 116, -4), (2.5, 8, 8), (258, 0)),
                    cube((8.3, 116, -4), (2.5, 8, 8), (258, 0), mirror=True),
                    cube((-10.2, 123.5, -1), (2, 11.5, 2), (282, 0)),
                    cube((8.2, 123.5, -1), (2, 11.5, 2), (282, 0), mirror=True)
                ]),
                bone("right_arm", "torso", [-22.5, 106, 0], [
                    cube((-33, 89, -7.5), (14, 21, 15), (0, 166)),
                    cube((-34.5, 93, -6), (2.5, 14, 12), (60, 166)),
                    cube((-30.5, 85, -5), (9, 5, 10), (92, 166))
                ]),
                bone("right_smokestack", "right_arm", [-34.5, 104, 3], [
                    cube((-37.5, 94, 1.5), (3.5, 34, 3.5), (132, 166)),
                    cube((-38.2, 98, 1), (4.5, 16, 4.5), (148, 166))
                ]),
                bone("right_forearm", "right_arm", [-26, 86, 0], [
                    cube((-32.5, 64, -7), (13, 21, 14), (168, 166)),
                    cube((-34, 67, -4.5), (2.5, 14, 9), (224, 166)),
                    cube((-30.5, 55, -5), (9, 9, 10), (250, 166))
                ]),
                bone("left_arm", "torso", [22.5, 106, 0], [
                    cube((19, 89, -7.5), (14, 21, 15), (0, 166), mirror=True),
                    cube((32, 93, -6), (2.5, 14, 12), (60, 166), mirror=True),
                    cube((21.5, 85, -5), (9, 5, 10), (92, 166), mirror=True)
                ]),
                bone("left_smokestack", "left_arm", [34.5, 104, 3], [
                    cube((34, 94, 1.5), (3.5, 34, 3.5), (132, 166), mirror=True),
                    cube((33.7, 98, 1), (4.5, 16, 4.5), (148, 166), mirror=True)
                ]),
                bone("left_forearm", "left_arm", [26, 86, 0], [
                    cube((19.5, 64, -7), (13, 21, 14), (168, 166), mirror=True),
                    cube((31.5, 67, -4.5), (2.5, 14, 9), (224, 166), mirror=True),
                    cube((21.5, 55, -5), (9, 9, 10), (250, 166), mirror=True)
                ]),
                bone("right_leg", "body", [-8.5, 58, 0], [
                    cube((-15, 33, -7), (13, 25, 14), (0, 210)),
                    cube((-18, 36, -4), (4, 16, 8), (56, 210)),
                    cube((-13.5, 29, -5.5), (10, 5, 11), (82, 210))
                ]),
                bone("right_shin", "right_leg", [-8.5, 31, 0], [
                    cube((-16.5, 6, -8.5), (16, 25, 17), (126, 210)),
                    cube((-15, 27, -10.2), (13, 7, 3), (194, 210), rotation=(-8, 0, 0)),
                    cube((-14.5, 9, -9.8), (12, 15, 2.5), (228, 210)),
                    cube((-19.2, 18, -4.5), (3.5, 10, 10), (260, 210)),
                    cube((-19.2, 6.5, -4.5), (3.5, 10, 10), (260, 210)),
                    cube((-17, 0, -13), (17, 6, 24), (290, 210)),
                    cube((-16, 0, -16), (15, 4.5, 5), (374, 210), rotation=(10, 0, 0))
                ]),
                bone("left_leg", "body", [8.5, 58, 0], [
                    cube((2, 33, -7), (13, 25, 14), (0, 210), mirror=True),
                    cube((14, 36, -4), (4, 16, 8), (56, 210), mirror=True),
                    cube((3.5, 29, -5.5), (10, 5, 11), (82, 210), mirror=True)
                ]),
                bone("left_shin", "left_leg", [8.5, 31, 0], [
                    cube((0.5, 6, -8.5), (16, 25, 17), (126, 210), mirror=True),
                    cube((2, 27, -10.2), (13, 7, 3), (194, 210), rotation=(-8, 0, 0), mirror=True),
                    cube((2.5, 9, -9.8), (12, 15, 2.5), (228, 210), mirror=True),
                    cube((15.7, 18, -4.5), (3.5, 10, 10), (260, 210), mirror=True),
                    cube((15.7, 6.5, -4.5), (3.5, 10, 10), (260, 210), mirror=True),
                    cube((0, 0, -13), (17, 6, 24), (290, 210), mirror=True),
                    cube((1, 0, -16), (15, 4.5, 5), (374, 210), rotation=(10, 0, 0), mirror=True)
                ])
            ]
        }
    ]
}

# 2. High-Detail модель грузовика Оптимуса (Freightliner COE)
optimus_vehicle_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [
        {
            "description": {
                "identifier": "geometry.optimus_prime_vehicle",
                "texture_width": 1024,
                "texture_height": 1024,
                "visible_bounds_width": 8.0,
                "visible_bounds_height": 4.0,
                "visible_bounds_offset": [0, 1.5, 0]
            },
            "bones": [
                {"name": "root", "pivot": [0, 0, 0]},
                bone("truck_cab", "root", [0, 16, -24], [
                    cube((-20, 8, -48), (40, 34, 38), (0, 0)),
                    cube((-19, 41, -50), (38, 3, 5), (160, 0), rotation=(-12, 0, 0)),
                    cube((-18, 24, -49.5), (16.5, 14, 2.5), (250, 0)),
                    cube((1.5, 24, -49.5), (16.5, 14, 2.5), (250, 0), mirror=True),
                    cube((-9, 10, -49.5), (18, 12, 2.5), (295, 0)),
                    cube((-21, 6, -51), (42, 6, 6), (340, 0))
                ]),
                bone("truck_smokestack_right", "truck_cab", [-21, 20, -12], [
                    cube((-23.5, 10, -14), (3.5, 38, 3.5), (0, 80)),
                    cube((-24.2, 14, -14.5), (4.5, 18, 4.5), (20, 80))
                ]),
                bone("truck_smokestack_left", "truck_cab", [21, 20, -12], [
                    cube((20, 10, -14), (3.5, 38, 3.5), (0, 80), mirror=True),
                    cube((19.7, 14, -14.5), (4.5, 18, 4.5), (20, 80), mirror=True)
                ]),
                bone("truck_chassis", "root", [0, 10, 14], [
                    cube((-17, 8, -10), (34, 8, 56), (45, 80)),
                    cube((-20.5, 6, -8), (6, 9, 22), (230, 80)),
                    cube((14.5, 6, -8), (6, 9, 22), (230, 80), mirror=True),
                    cube((-12, 16, 18), (24, 3, 18), (295, 80))
                ]),
                bone("wheel_front_right", "root", [-19, 7, -34], [cube((-22, 0, -41), (6, 14, 14), (0, 150))]),
                bone("wheel_front_left", "root", [19, 7, -34], [cube((16, 0, -41), (6, 14, 14), (0, 150), mirror=True)]),
                bone("wheel_mid_right", "root", [-19, 7, 18], [cube((-22, 0, 11), (6, 14, 14), (0, 150))]),
                bone("wheel_mid_left", "root", [19, 7, 18], [cube((16, 0, 11), (6, 14, 14), (0, 150), mirror=True)]),
                bone("wheel_rear_right", "root", [-19, 7, 36], [cube((-22, 0, 29), (6, 14, 14), (0, 150))]),
                bone("wheel_rear_left", "root", [19, 7, 36], [cube((16, 0, 29), (6, 14, 14), (0, 150), mirror=True)])
            ]
        }
    ]
}

# 3. High-Detail модель боевого прицепа Оптимуса (trailer.geo.json)
trailer_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [
        {
            "description": {
                "identifier": "geometry.trailer",
                "texture_width": 1024,
                "texture_height": 1024,
                "visible_bounds_width": 12.0,
                "visible_bounds_height": 5.0,
                "visible_bounds_offset": [0, 2.2, 0]
            },
            "bones": [
                {"name": "root", "pivot": [0, 0, 0]},
                bone("trailer_body", "root", [0, 18, 0], [
                    cube((-21, 14, -76), (42, 38, 152), (0, 0)),
                    cube((-15, 26, -81), (30, 22, 6), (0, 195)),
                    cube((-18, 8, -72), (36, 6, 144), (80, 195))
                ]),
                bone("landing_gear_right", "trailer_body", [-15, 10, -54], [
                    cube((-17, 0, -56), (4, 12, 4), (0, 230))
                ]),
                bone("landing_gear_left", "trailer_body", [15, 10, -54], [
                    cube((13, 0, -56), (4, 12, 4), (0, 230), mirror=True)
                ]),
                bone("trailer_wheel_front_right", "trailer_body", [-19, 7, 42], [cube((-23, 0, 35), (7, 14, 14), (24, 230))]),
                bone("trailer_wheel_front_left", "trailer_body", [19, 7, 42], [cube((16, 0, 35), (7, 14, 14), (24, 230), mirror=True)]),
                bone("trailer_wheel_rear_right", "trailer_body", [-19, 7, 60], [cube((-23, 0, 53), (7, 14, 14), (24, 230))]),
                bone("trailer_wheel_rear_left", "trailer_body", [19, 7, 60], [cube((16, 0, 53), (7, 14, 14), (24, 230), mirror=True)])
            ]
        }
    ]
}
# 4. Многофазные анимации Оптимуса Прайма (optimus_prime.animation.json)
optimus_anim = {
    "format_version": "1.8.0",
    "animations": {
        "transform_to_vehicle": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.6,
            "bones": {
                "root": {"position": kfs([(0.0, (0, 0, 0)), (0.55, (0, -20, 0)), (1.25, (0, -56, -8)), (1.6, (0, -60, -10))])},
                "head": {
                    "rotation": kfs([(0.0, (0, 0, 0)), (0.55, (90, 0, 0))]),
                    "position": kfs([(0.0, (0, 0, 0)), (0.65, (0, -24, 4))]),
                    "scale": kfs([(0.5, (1, 1, 1)), (0.7, (0.55, 0.55, 0.55))])
                },
                "head_ears": {"rotation": kfs([(0.0, (0, 0, 0)), (0.4, (-90, 0, 0))])},
                "torso": {"position": kfs([(0.0, (0, 0, 0)), (1.1, (0, -10, -3))])},
                "abdomen": {"position": kfs([(0.0, (0, 0, 0)), (1.1, (0, -15, 0))])},
                "pelvis": {
                    "rotation": kfs([(0.0, (0, 0, 0)), (1.25, (90, 0, 0))]),
                    "position": kfs([(0.0, (0, 0, 0)), (1.25, (0, 14, 10))])
                },
                "right_arm": {
                    "rotation": kfs([(0.0, (0, 0, 0)), (1.15, (90, 0, 0))]),
                    "position": kfs([(0.0, (0, 0, 0)), (1.15, (8, -9, 8))])
                },
                "right_forearm": {"rotation": kfs([(0.0, (0, 0, 0)), (0.9, (-180, 0, 0))])},
                "right_smokestack": {"rotation": kfs([(0.0, (0, 0, 0)), (1.15, (-90, 0, 0))])},
                "left_arm": {
                    "rotation": kfs([(0.0, (0, 0, 0)), (1.15, (90, 0, 0))]),
                    "position": kfs([(0.0, (0, 0, 0)), (1.15, (-8, -9, 8))])
                },
                "left_forearm": {"rotation": kfs([(0.0, (0, 0, 0)), (0.9, (-180, 0, 0))])},
                "left_smokestack": {"rotation": kfs([(0.0, (0, 0, 0)), (1.15, (-90, 0, 0))])}
            }
        },
        "transform_to_robot": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.6,
            "bones": {
                "root": {"position": kfs([(0.0, (0, -60, -10)), (1.1, (0, -10, 0)), (1.6, (0, 0, 0))])},
                "head": {
                    "rotation": kfs([(0.0, (90, 0, 0)), (1.45, (0, 0, 0))]),
                    "position": kfs([(0.0, (0, -24, 4)), (1.45, (0, 0, 0))]),
                    "scale": kfs([(0.0, (0.55, 0.55, 0.55)), (1.2, (1, 1, 1))])
                },
                "head_ears": {"rotation": kfs([(0.0, (-90, 0, 0)), (1.55, (0, 0, 0))])},
                "torso": {"position": kfs([(0.0, (0, -10, -3)), (1.0, (0, 0, 0))])},
                "abdomen": {"position": kfs([(0.0, (0, -15, 0)), (1.0, (0, 0, 0))])},
                "pelvis": {
                    "rotation": kfs([(0.0, (90, 0, 0)), (0.9, (0, 0, 0))]),
                    "position": kfs([(0.0, (0, 14, 10)), (0.9, (0, 0, 0))])
                },
                "right_arm": {
                    "rotation": kfs([(0.0, (90, 0, 0)), (1.35, (0, 0, 0))]),
                    "position": kfs([(0.0, (8, -9, 8)), (1.1, (0, 0, 0))])
                },
                "right_forearm": {"rotation": kfs([(0.0, (-180, 0, 0)), (1.2, (0, 0, 0))])},
                "right_smokestack": {"rotation": kfs([(0.0, (-90, 0, 0)), (1.35, (0, 0, 0))])},
                "left_arm": {
                    "rotation": kfs([(0.0, (90, 0, 0)), (1.35, (0, 0, 0))]),
                    "position": kfs([(0.0, (-8, -9, 8)), (1.1, (0, 0, 0))])
                },
                "left_forearm": {"rotation": kfs([(0.0, (-180, 0, 0)), (1.2, (0, 0, 0))])},
                "left_smokestack": {"rotation": kfs([(0.0, (-90, 0, 0)), (1.35, (0, 0, 0))])}
            }
        },
        "idle": {
            "loop": True,
            "animation_length": 3.2,
            "bones": {
                "torso": {"position": kfs([(0.0, (0, 0, 0)), (1.6, (0, 1.2, 0)), (3.2, (0, 0, 0))])},
                "right_arm": {"rotation": kfs([(0.0, (0, 0, 2)), (1.6, (0, 0, 4)), (3.2, (0, 0, 2))])},
                "left_arm": {"rotation": kfs([(0.0, (0, 0, -2)), (1.6, (0, 0, -4)), (3.2, (0, 0, -2))])}
            }
        },
        "walk": {
            "loop": True,
            "animation_length": 1.6,
            "bones": {
                "body": {"position": kfs([(0.0, (0, 0, 0)), (0.4, (0, -2.2, 0)), (0.8, (0, 0, 0)), (1.2, (0, -2.2, 0)), (1.6, (0, 0, 0))])},
                "torso": {"rotation": kfs([(0.0, (0, -4.5, 0)), (0.8, (0, 4.5, 0)), (1.6, (0, -4.5, 0))])},
                "right_leg": {"rotation": kfs([(0.0, (-24, 0, 0)), (0.8, (24, 0, 0)), (1.6, (-24, 0, 0))])},
                "right_shin": {"rotation": kfs([(0.0, (6, 0, 0)), (0.4, (30, 0, 0)), (0.8, (0, 0, 0)), (1.6, (6, 0, 0))])},
                "left_leg": {"rotation": kfs([(0.0, (24, 0, 0)), (0.8, (-24, 0, 0)), (1.6, (24, 0, 0))])},
                "left_shin": {"rotation": kfs([(0.0, (0, 0, 0)), (0.8, (6, 0, 0)), (1.2, (30, 0, 0)), (1.6, (0, 0, 0))])},
                "right_arm": {"rotation": kfs([(0.0, (18, 0, 2)), (0.8, (-18, 0, 2)), (1.6, (18, 0, 2))])},
                "left_arm": {"rotation": kfs([(0.0, (-18, 0, -2)), (0.8, (18, 0, -2)), (1.6, (-18, 0, -2))])}
            }
        },
        "attack_right": {
            "loop": False,
            "animation_length": 0.72,
            "bones": {
                "body": {
                    "rotation": kfs([(0.0, (0, 0, 0)), (0.2, (-6, -24, 0)), (0.38, (6, 28, 0)), (0.72, (0, 0, 0))]),
                    "position": kfs([(0.0, (0, 0, 0)), (0.38, (0, -2.5, -5)), (0.72, (0, 0, 0))])
                },
                "right_arm": {"rotation": kfs([(0.0, (0, 0, 0)), (0.2, (38, -20, 15)), (0.38, (-98, 15, -10)), (0.72, (0, 0, 0))])},
                "right_forearm": {"rotation": kfs([(0.0, (0, 0, 0)), (0.2, (-55, 0, 0)), (0.38, (-10, 0, 0)), (0.72, (0, 0, 0))])}
            }
        },
        "attack_left": {
            "loop": False,
            "animation_length": 0.72,
            "bones": {
                "body": {
                    "rotation": kfs([(0.0, (0, 0, 0)), (0.2, (-6, 24, 0)), (0.38, (6, -28, 0)), (0.72, (0, 0, 0))]),
                    "position": kfs([(0.0, (0, 0, 0)), (0.38, (0, -2.5, -5)), (0.72, (0, 0, 0))])
                },
                "left_arm": {"rotation": kfs([(0.0, (0, 0, 0)), (0.2, (38, 20, -15)), (0.38, (-98, -15, 10)), (0.72, (0, 0, 0))])},
                "left_forearm": {"rotation": kfs([(0.0, (0, 0, 0)), (0.2, (-55, 0, 0)), (0.38, (-10, 0, 0)), (0.72, (0, 0, 0))])}
            }
        }
    }
}

# 5. Анимации прицепа (trailer.animation.json)
trailer_anim = {
    "format_version": "1.8.0",
    "animations": {
        "idle": {
            "loop": True,
            "animation_length": 2.0,
            "bones": {
                "trailer_body": {"position": kfs([(0.0, (0, 0, 0)), (1.0, (0, 0.3, 0)), (2.0, (0, 0, 0))])}
            }
        }
    }
}

for path, data in [
    (os.path.join(GEO_DIR, "optimus_prime.geo.json"), optimus_geo),
    (os.path.join(GEO_DIR, "optimus_prime_vehicle.geo.json"), optimus_vehicle_geo),
    (os.path.join(GEO_DIR, "trailer.geo.json"), trailer_geo),
    (os.path.join(ANIM_DIR, "optimus_prime.animation.json"), optimus_anim),
    (os.path.join(ANIM_DIR, "trailer.animation.json"), trailer_anim),
]:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

# 6. Генерация объёмных текстур 1024x1024 PNG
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
                c = tuple(min(255, int(ch * (1.06 - 0.14 * t))) for ch in col) + (255,)
                draw.line([(rx, y), (rx + rw - 1, y)], fill=c)
            draw.rectangle([rx, ry, rx + rw - 1, ry + rh - 1], outline=(32, 38, 48, 255), width=1)
        fx, fy = u + dz, v + dz
        if accent == "face":
            draw.rectangle([fx + 3, fy + 4, fx + 7, fy + 7], fill=(55, 215, 255, 255))
            draw.rectangle([fx + dx - 8, fy + 4, fx + dx - 4, fy + 7], fill=(55, 215, 255, 255))
        elif accent == "window":
            draw.rectangle([fx + 1, fy + 1, fx + dx - 2, fy + dy - 2], fill=(65, 175, 235, 255))
            draw.line([(fx + 2, fy + dy - 2), (fx + dx - 3, fy + 2)], fill=(220, 248, 255, 255), width=2)
        elif accent == "grille":
            for gx in range(fx + 2, fx + dx - 2, 3):
                draw.line([(gx, fy + 1), (gx, fy + dy - 2)], fill=(70, 78, 92, 255), width=1)
        elif accent == "cab":
            draw.rectangle([u, v + dz + 18, u + 2 * dz + 2 * dx, v + dz + 23], fill=(238, 242, 248, 255))
        elif accent == "trailer_stripe":
            draw.rectangle([u, v + dz + 16, u + 2 * dz + 2 * dx, v + dz + 22], fill=(45, 95, 215, 255))
            draw.rectangle([u, v + dz + 15, u + 2 * dz + 2 * dx, v + dz + 16], fill=(235, 240, 248, 255))
            draw.rectangle([u, v + dz + 22, u + 2 * dz + 2 * dx, v + dz + 23], fill=(235, 240, 248, 255))
    img.save(out_path)

RED    = ((205, 34, 42),   (140, 18, 24),   (248, 88, 96))
BLUE   = ((34, 78, 188),   (20, 48, 128),   (78, 132, 245))
SILVER = ((192, 200, 214), (132, 140, 154), (236, 242, 252))
WHITE  = ((234, 238, 245), (176, 184, 196), (255, 255, 255))
DARK   = ((44, 50, 60),    (26, 30, 36),    (78, 86, 100))
GOLD   = ((238, 190, 42),  (172, 130, 20),  (255, 228, 105))

make_texture(os.path.join(TEX_DIR, "optimus_prime.png"), (205, 34, 42, 255), [
    (0, 0, 17, 17, 17, BLUE, "face"), (70, 0, 19, 4, 19, BLUE, None), (146, 0, 4, 7, 18, BLUE, None),
    (192, 0, 5, 6, 3, SILVER, None), (210, 0, 13, 8, 3, SILVER, None), (244, 0, 4, 8, 2, WHITE, None),
    (258, 0, 3, 8, 8, BLUE, None), (282, 0, 2, 12, 2, BLUE, None),
    (0, 40, 38, 25, 22, RED, None), (120, 40, 36, 3, 4, RED, None), (200, 40, 30, 21, 4, RED, None),
    (270, 40, 24, 4, 4, BLUE, None), (326, 40, 16, 18, 3, WHITE, "window"),
    (0, 92, 27, 15, 17, RED, None), (88, 92, 20, 13, 3, SILVER, "grille"), (136, 92, 3, 12, 12, RED, None),
    (0, 128, 30, 11, 18, BLUE, None), (96, 128, 10, 14, 20, DARK, None), (156, 128, 3, 9, 15, BLUE, None),
    (196, 128, 32, 5, 20, WHITE, None), (300, 128, 8, 4, 2, GOLD, None), (322, 128, 7, 5, 3, GOLD, None),
    (0, 166, 14, 21, 15, RED, None), (60, 166, 3, 14, 12, RED, None), (92, 166, 9, 5, 10, DARK, None),
    (132, 166, 4, 34, 4, SILVER, None), (148, 166, 5, 16, 5, WHITE, None),
    (168, 166, 13, 21, 14, RED, None), (224, 166, 3, 14, 9, RED, None), (250, 166, 9, 9, 10, BLUE, None),
    (0, 210, 13, 25, 14, WHITE, None), (56, 210, 4, 16, 8, SILVER, None), (82, 210, 10, 5, 11, DARK, None),
    (126, 210, 16, 25, 17, BLUE, None), (194, 210, 13, 7, 3, BLUE, None), (228, 210, 12, 15, 3, SILVER, None),
    (260, 210, 4, 10, 10, DARK, None), (290, 210, 17, 6, 24, BLUE, None), (374, 210, 15, 5, 5, SILVER, None)
])

make_texture(os.path.join(TEX_DIR, "optimus_prime_vehicle.png"), (205, 34, 42, 255), [
    (0, 0, 40, 34, 38, RED, "cab"), (160, 0, 38, 3, 5, RED, None), (250, 0, 17, 14, 3, WHITE, "window"),
    (295, 0, 18, 12, 3, SILVER, "grille"), (340, 0, 42, 6, 6, SILVER, None),
    (0, 80, 4, 38, 4, SILVER, None), (20, 80, 5, 18, 5, WHITE, None),
    (45, 80, 34, 8, 56, BLUE, None), (230, 80, 6, 9, 22, SILVER, None), (295, 80, 24, 3, 18, DARK, None),
    (0, 150, 6, 14, 14, DARK, None)
])

make_texture(os.path.join(TEX_DIR, "trailer.png"), (204, 210, 222, 255), [
    (0, 0, 42, 38, 152, SILVER, "trailer_stripe"), (0, 195, 30, 22, 6, SILVER, None),
    (80, 195, 36, 6, 144, BLUE, None), (0, 230, 4, 12, 4, DARK, None), (24, 230, 7, 14, 14, DARK, None)
])

print("ГОТОВО: Модели, анимации и текстуры Оптимуса Прайма и Прицепа созданы!")
