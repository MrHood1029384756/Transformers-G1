#!/usr/bin/env python3
"""Generates all assets for the player-model rewrite:
- geo/player_transformer.geo.json  (exact Steve 64x64 UV + second-layer inflate cubes)
- geo/alt_parts.geo.json           (vehicle parts + weapons, own texture alt_parts.png)
- geo/optimus_trailer.geo.json     (trailer, texture 128x128)
- animations/player_transformer.animation.json
- textures: optimus/ratchet/starscream.png (64x64, base+overlay), alt_parts.png (64x64),
  optimus_trailer.png (128x128), lang files."""
import json
import os
import random

BASE = os.path.join(os.path.dirname(__file__), "..", "src", "main", "resources", "assets", "g1transformers")
GEO_DIR = os.path.join(BASE, "geo")
ANIM_DIR = os.path.join(BASE, "animations")
TEX_DIR = os.path.join(BASE, "textures", "entity")
LANG_DIR = os.path.join(BASE, "lang")
for d in (GEO_DIR, ANIM_DIR, TEX_DIR, LANG_DIR):
    os.makedirs(d, exist_ok=True)


def cube(origin, size, uv, rotation=None, inflate=None):
    c = {"origin": list(origin), "size": list(size), "uv": list(uv)}
    if rotation is not None:
        c["rotation"] = list(rotation)
    if inflate is not None:
        c["inflate"] = inflate
    return c


def bone(name, parent, pivot, cubes=None):
    b = {"name": name, "pivot": list(pivot)}
    if parent is not None:
        b["parent"] = parent
    if cubes:
        b["cubes"] = cubes
    return b


def kfs(points):
    return {str(t): {"vector": list(v), "lerp_mode": "catmullrom"} for t, v in points}


# ---------------------------------------------------------------------------
# 1. player_transformer.geo.json - exact Steve layout + second layers
# ---------------------------------------------------------------------------
player_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": "geometry.player_transformer",
            "texture_width": 64,
            "texture_height": 64,
            "visible_bounds_width": 4.0,
            "visible_bounds_height": 3.0,
            "visible_bounds_offset": [0, 1.0, 0]
        },
        "bones": [
            bone("root", None, [0, 0, 0]),
            bone("body", "root", [0, 24, 0], [
                cube((-4, 12, -2), (8, 12, 4), (16, 16)),
                cube((-4, 12, -2), (8, 12, 4), (16, 32), inflate=0.25)
            ]),
            bone("head", "body", [0, 24, 0], [
                cube((-4, 24, -4), (8, 8, 8), (0, 0)),
                cube((-4, 24, -4), (8, 8, 8), (32, 0), inflate=0.5)
            ]),
            bone("right_arm", "body", [-5, 22, 0], [
                cube((-8, 12, -2), (4, 12, 4), (40, 16)),
                cube((-8, 12, -2), (4, 12, 4), (40, 32), inflate=0.25)
            ]),
            bone("left_arm", "body", [5, 22, 0], [
                cube((4, 12, -2), (4, 12, 4), (32, 48)),
                cube((4, 12, -2), (4, 12, 4), (48, 48), inflate=0.25)
            ]),
            bone("right_leg", "root", [-1.9, 12, 0], [
                cube((-3.9, 0, -2), (4, 12, 4), (0, 16)),
                cube((-3.9, 0, -2), (4, 12, 4), (0, 32), inflate=0.25)
            ]),
            bone("left_leg", "root", [1.9, 12, 0], [
                cube((-0.1, 0, -2), (4, 12, 4), (16, 48)),
                cube((-0.1, 0, -2), (4, 12, 4), (0, 48), inflate=0.25)
            ]),
        ]
    }]
}
with open(os.path.join(GEO_DIR, "player_transformer.geo.json"), "w") as f:
    json.dump(player_geo, f, indent=2)

# ---------------------------------------------------------------------------
# 2. alt_parts.geo.json - vehicle parts + weapons (own texture)
# ---------------------------------------------------------------------------
alt_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": "geometry.alt_parts",
            "texture_width": 64,
            "texture_height": 64,
            "visible_bounds_width": 6.0,
            "visible_bounds_height": 4.0,
            "visible_bounds_offset": [0, 1.5, 0]
        },
        "bones": [
            bone("root", None, [0, 0, 0]),
            bone("body", "root", [0, 24, 0]),
            bone("right_arm", "body", [-5, 22, 0]),
            bone("left_arm", "body", [5, 22, 0]),
            bone("alt_bumper", "body", [0, 12, -2],
                 [cube((-8, 11, -3.5), (16, 2.5, 2), (0, 0)),
                  cube((-2.5, 13, -3.2), (5, 5, 1.5), (0, 5))]),
            bone("alt_pipes", "body", [0, 18, 2],
                 [cube((-8.5, 12, 1.5), (1.5, 14, 1.5), (36, 0)),
                  cube((7, 12, 1.5), (1.5, 14, 1.5), (42, 0))]),
            bone("front_wheels", "body", [0, 14, 1],
                 [cube((-9.2, 11, -2), (2, 6, 6), (0, 14)),
                  cube((7.2, 11, -2), (2, 6, 6), (0, 14))]),
            bone("rear_wheels", "root", [0, 9, 1],
                 [cube((-6.5, 6, -2), (2.5, 6, 6), (0, 26)),
                  cube((4, 6, -2), (2.5, 6, 6), (0, 26))]),
            bone("rear_wheels_lower", "root", [0, 2, 1],
                 [cube((-6.5, -1, -2), (2.5, 6, 6), (0, 26)),
                  cube((4, -1, -2), (2.5, 6, 6), (0, 26))]),
            bone("alt_siren", "root", [0, 17, 3],
                 [cube((-1.5, 14, 2), (3, 6, 2), (20, 26))]),
            bone("seeker_nose", "root", [0, 28, 0],
                 [cube((-2, 24, -2), (4, 8, 4), (32, 16))]),
            bone("seeker_wings", "body", [0, 19, 2.5],
                 [cube((-14, 14, 2), (12, 10, 1), (0, 36)),
                  cube((2, 14, 2), (12, 10, 1), (0, 36))]),
            bone("energon_axe", "right_arm", [-6, 12, 0], [
                cube((-6.5, 12.4, -6.5), (1, 1.2, 9), (0, 48)),
                cube((-9.5, 10.5, -14), (6, 7, 2.5), (32, 36))
            ]),
            bone("ratchet_scalpel", "right_arm", [-6, 13, 0],
                 [cube((-6.4, 12.6, -5), (0.8, 0.8, 7), (48, 8))]),
            bone("null_blade", "right_arm", [-6, 13, 0],
                 [cube((-6.4, 11.8, -10), (1, 2.4, 10), (18, 60))]),
            bone("optimus_blaster", "right_arm", [-6, 13, 0], [
                cube((-7.2, 11.5, -5.5), (2.5, 3, 8), (20, 48)),
                cube((-6.6, 12.3, -11.5), (1.3, 1.6, 6), (42, 48))
            ]),
            bone("ratchet_tool", "right_arm", [-6, 13, 0],
                 [cube((-7.2, 11.5, -4.5), (2.5, 3, 6), (0, 52))]),
            bone("seeker_null_rays_right", "right_arm", [-6, 14, 0],
                 [cube((-7.6, 13, -3), (2, 2, 6), (48, 0))]),
            bone("seeker_null_rays_left", "left_arm", [6, 14, 0],
                 [cube((5.6, 13, -3), (2, 2, 6), (48, 0))]),
        ]
    }]
}
with open(os.path.join(GEO_DIR, "alt_parts.geo.json"), "w") as f:
    json.dump(alt_geo, f, indent=2)

# ---------------------------------------------------------------------------
# 3. optimus_trailer.geo.json (texture 128x128)
# ---------------------------------------------------------------------------
trailer_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": "geometry.optimus_trailer",
            "texture_width": 128,
            "texture_height": 128,
            "visible_bounds_width": 3.0,
            "visible_bounds_height": 2.0,
            "visible_bounds_offset": [0, 1.0, 0]
        },
        "bones": [
            bone("root", None, [0, 0, 0]),
            bone("trailer_body", "root", [0, 9, 13],
                 [cube((-12, 4, 0), (24, 10, 26), (0, 0))]),
            bone("trailer_wheel_front", "root", [0, 2.5, 2.5], [
                cube((-12.5, 0, 0), (2, 5, 5), (0, 40)),
                cube((10.5, 0, 0), (2, 5, 5), (0, 40))
            ]),
            bone("trailer_wheel_rear", "root", [0, 2.5, 22.5], [
                cube((-12.5, 0, 20), (2, 5, 5), (16, 40)),
                cube((10.5, 0, 20), (2, 5, 5), (16, 40))
            ]),
        ]
    }]
}
with open(os.path.join(GEO_DIR, "optimus_trailer.geo.json"), "w") as f:
    json.dump(trailer_geo, f, indent=2)

# ---------------------------------------------------------------------------
# 4. Animations
# ---------------------------------------------------------------------------
HIDE = [0.001, 0.001, 0.001]
SHOW = [1.0, 1.0, 1.0]

anims = {
    "format_version": "1.8.0",
    "animations": {
        "robot_idle": {
            "loop": True,
            "animation_length": 3.0,
            "bones": {
                "body": {
                    "position": kfs([(0.0, [0, 0, 0]), (1.5, [0, 0.3, 0]), (3.0, [0, 0, 0])]),
                    "rotation": kfs([(0.0, [0, 0, 1]), (1.5, [0, 0, -1]), (3.0, [0, 0, 1])])
                },
                "right_arm": {"rotation": kfs([(0.0, [0, 0, 2]), (1.5, [0, 0, 4]), (3.0, [0, 0, 2])])},
                "left_arm": {"rotation": kfs([(0.0, [0, 0, -2]), (1.5, [0, 0, -4]), (3.0, [0, 0, -2])])},
                "seeker_wings": {"rotation": kfs([(0.0, [0, 0, 2]), (1.5, [0, 0, -2]), (3.0, [0, 0, 2])])},
                "alt_bumper": {"scale": HIDE},
                "alt_pipes": {"scale": HIDE},
                "front_wheels": {"scale": HIDE},
                "rear_wheels": {"scale": HIDE},
                "rear_wheels_lower": {"scale": HIDE}
            }
        },
        "robot_walk": {
            "loop": True,
            "animation_length": 1.0,
            "bones": {
                "body": {"position": kfs([(0.0, [0, 0, 0]), (0.25, [0, -0.4, 0]), (0.5, [0, 0, 0]),
                                          (0.75, [0, -0.4, 0]), (1.0, [0, 0, 0])])},
                "right_leg": {"rotation": kfs([(0.0, [32, 0, 0]), (0.5, [-32, 0, 0]), (1.0, [32, 0, 0])])},
                "left_leg": {"rotation": kfs([(0.0, [-32, 0, 0]), (0.5, [32, 0, 0]), (1.0, [-32, 0, 0])])},
                "right_arm": {"rotation": kfs([(0.0, [-32, 0, 2]), (0.5, [32, 0, 2]), (1.0, [-32, 0, 2])])},
                "left_arm": {"rotation": kfs([(0.0, [32, 0, -2]), (0.5, [-32, 0, -2]), (1.0, [32, 0, -2])])},
                "alt_bumper": {"scale": HIDE},
                "alt_pipes": {"scale": HIDE},
                "front_wheels": {"scale": HIDE},
                "rear_wheels": {"scale": HIDE},
                "rear_wheels_lower": {"scale": HIDE}
            }
        },
        "robot_melee_slash": {
            "loop": False,
            "animation_length": 0.5,
            "bones": {
                "body": {"rotation": kfs([(0.0, [0, 0, 0]), (0.15, [0, -14, 0]), (0.35, [0, 10, 0]), (0.5, [0, 0, 0])])},
                "right_arm": {"rotation": kfs([(0.0, [0, 0, 0]), (0.15, [-120, 0, 20]), (0.35, [45, 0, -10]), (0.5, [0, 0, 0])])}
            }
        },
        "robot_ranged_shoot": {
            "loop": False,
            "animation_length": 0.6,
            "bones": {
                "right_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.25, [-90, 0, 0]), (0.35, [-80, 0, 0]), (0.6, [0, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.25, [0, 0, -1]), (0.35, [0, 0, 0]), (0.6, [0, 0, 0])])
                }
            }
        },
        "optimus_to_vehicle": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.2,
            "bones": {
                "root": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.35, [20, 0, 0]), (1.0, [90, 0, 0]), (1.2, [90, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.35, [0, -2, 0]), (1.0, [0, 4, -10]), (1.2, [0, 4, -10])])
                },
                "head": {
                    "position": kfs([(0.0, [0, 0, 0]), (0.4, [0, -7, 0])]),
                    "scale": kfs([(0.0, SHOW), (0.3, SHOW), (0.45, HIDE), (1.2, HIDE)])
                },
                "right_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.3, [0, 0, 18]), (0.85, [0, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.3, [-1.5, 0, 0]), (0.85, [1.0, 0, 0])])
                },
                "left_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.3, [0, 0, -18]), (0.85, [0, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.3, [1.5, 0, 0]), (0.85, [-1.0, 0, 0])])
                },
                "right_leg": {"position": kfs([(0.0, [0, 0, 0]), (0.6, [0.1, 0, 0])])},
                "left_leg": {"position": kfs([(0.0, [0, 0, 0]), (0.6, [-0.1, 0, 0])])},
                "alt_bumper": {
                    "scale": kfs([(0.0, HIDE), (0.7, HIDE), (1.1, SHOW)])
                },
                "alt_pipes": {
                    "scale": kfs([(0.0, HIDE), (0.75, HIDE), (1.15, SHOW)])
                },
                "front_wheels": {
                    "scale": kfs([(0.0, HIDE), (0.8, HIDE), (1.2, SHOW)])
                },
                "rear_wheels": {
                    "scale": kfs([(0.0, HIDE), (0.75, HIDE), (1.2, SHOW)])
                },
                "rear_wheels_lower": {
                    "scale": kfs([(0.0, HIDE), (0.75, HIDE), (1.2, SHOW)])
                }
            }
        },
        "optimus_to_robot": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.2,
            "bones": {
                "root": {
                    "rotation": kfs([(0.0, [90, 0, 0]), (0.2, [90, 0, 0]), (0.85, [20, 0, 0]), (1.2, [0, 0, 0])]),
                    "position": kfs([(0.0, [0, 4, -10]), (0.2, [0, 4, -10]), (0.85, [0, -2, 0]), (1.2, [0, 0, 0])])
                },
                "head": {
                    "position": kfs([(0.0, [0, -7, 0]), (0.8, [0, 0, 0])]),
                    "scale": kfs([(0.0, HIDE), (0.75, HIDE), (0.9, SHOW), (1.2, SHOW)])
                },
                "right_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.35, [0, 0, 0]), (0.9, [0, 0, 18]), (1.2, [0, 0, 0])]),
                    "position": kfs([(0.0, [1.0, 0, 0]), (0.35, [1.0, 0, 0]), (0.9, [-1.5, 0, 0]), (1.2, [0, 0, 0])])
                },
                "left_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.35, [0, 0, 0]), (0.9, [0, 0, -18]), (1.2, [0, 0, 0])]),
                    "position": kfs([(0.0, [-1.0, 0, 0]), (0.35, [-1.0, 0, 0]), (0.9, [1.5, 0, 0]), (1.2, [0, 0, 0])])
                },
                "right_leg": {"position": kfs([(0.0, [0.1, 0, 0]), (0.6, [0, 0, 0])])},
                "left_leg": {"position": kfs([(0.0, [-0.1, 0, 0]), (0.6, [0, 0, 0])])},
                "alt_bumper": {
                    "scale": kfs([(0.0, SHOW), (0.2, SHOW), (0.7, HIDE), (1.2, HIDE)])
                },
                "alt_pipes": {
                    "scale": kfs([(0.0, SHOW), (0.2, SHOW), (0.7, HIDE), (1.2, HIDE)])
                },
                "front_wheels": {
                    "scale": kfs([(0.0, SHOW), (0.2, SHOW), (0.7, HIDE), (1.2, HIDE)])
                },
                "rear_wheels": {
                    "scale": kfs([(0.0, SHOW), (0.2, SHOW), (0.7, HIDE), (1.2, HIDE)])
                },
                "rear_wheels_lower": {
                    "scale": kfs([(0.0, SHOW), (0.2, SHOW), (0.7, HIDE), (1.2, HIDE)])
                }
            }
        },
        "optimus_drive": {
            "loop": True,
            "animation_length": 0.5,
            "bones": {
                "root": {
                    "rotation": [90, 0, 0],
                    "position": kfs([(0.0, [0, 4, -10]), (0.25, [0, 4.25, -10]), (0.5, [0, 4, -10])])
                },
                "head": {"position": [0, -7, 0], "scale": HIDE},
                "right_arm": {"position": [1.0, 0, 0]},
                "left_arm": {"position": [-1.0, 0, 0]},
                "right_leg": {"position": [0.1, 0, 0]},
                "left_leg": {"position": [-0.1, 0, 0]},
                "alt_bumper": {"scale": SHOW},
                "alt_pipes": {"scale": SHOW},
                "front_wheels": {
                    "scale": SHOW,
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])])
                },
                "rear_wheels": {
                    "scale": SHOW,
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])])
                },
                "rear_wheels_lower": {
                    "scale": SHOW,
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])])
                }
            }
        },
        "ratchet_to_vehicle": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.2,
            "bones": {
                "root": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.3, [30, 0, 0]), (0.9, [90, 0, 0]), (1.2, [90, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.3, [0, 2, 0]), (0.9, [0, 6, 0]), (1.2, [0, 6, 0])])
                },
                "head": {
                    "position": kfs([(0.0, [0, 0, 0]), (0.35, [0, -9, 0])]),
                    "scale": kfs([(0.0, SHOW), (0.4, SHOW), (0.55, HIDE), (1.2, HIDE)])
                },
                "right_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.8, [90, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.3, [1, 0, 0]), (0.8, [1, 0, -2])])
                },
                "left_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.3, [0, 0, -15]), (0.8, [90, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.3, [-1, 0, 0]), (0.8, [-1, 0, -2])])
                },
                "right_leg": {"position": kfs([(0.0, [0, 0, 0]), (0.6, [-0.1, 0, 0])])},
                "left_leg": {"position": kfs([(0.0, [0, 0, 0]), (0.6, [0.1, 0, 0])])}
            }
        },
        "ratchet_to_robot": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.2,
            "bones": {
                "root": {
                    "rotation": kfs([(0.0, [90, 0, 0]), (0.3, [90, 0, 0]), (0.9, [30, 0, 0]), (1.2, [0, 0, 0])]),
                    "position": kfs([(0.0, [0, 6, 0]), (0.3, [0, 6, 0]), (0.9, [0, 2, 0]), (1.2, [0, 0, 0])])
                },
                "head": {
                    "position": kfs([(0.0, [0, -9, 0]), (0.9, [0, 0, 0])]),
                    "scale": kfs([(0.0, HIDE), (0.65, HIDE), (0.8, SHOW), (1.2, SHOW)])
                },
                "right_arm": {
                    "rotation": kfs([(0.0, [90, 0, 0]), (0.4, [90, 0, 0]), (1.0, [0, 0, 0])]),
                    "position": kfs([(0.0, [1, 0, -2]), (0.4, [1, 0, -2]), (1.0, [0, 0, 0])])
                },
                "left_arm": {
                    "rotation": kfs([(0.0, [90, 0, 0]), (0.4, [90, 0, 0]), (1.0, [0, 0, 0])]),
                    "position": kfs([(0.0, [-1, 0, -2]), (0.4, [-1, 0, -2]), (1.0, [0, 0, 0])])
                },
                "right_leg": {"position": kfs([(0.0, [-0.1, 0, 0]), (0.6, [0, 0, 0])])},
                "left_leg": {"position": kfs([(0.0, [0.1, 0, 0]), (0.6, [0, 0, 0])])}
            }
        },
        "ratchet_drive": {
            "loop": True,
            "animation_length": 0.5,
            "bones": {
                "root": {
                    "rotation": [90, 0, 0],
                    "position": kfs([(0.0, [0, 6, 0]), (0.25, [0, 6.3, 0]), (0.5, [0, 6, 0])])
                },
                "head": {"position": [0, -9, 0], "scale": HIDE},
                "right_arm": {"rotation": [90, 0, 0], "position": [1, 0, -2]},
                "left_arm": {"rotation": [90, 0, 0], "position": [-1, 0, -2]},
                "right_leg": {"position": [-0.1, 0, 0]},
                "left_leg": {"position": [0.1, 0, 0]},
                "front_wheels": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])])
                },
                "rear_wheels": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])])
                },
                "rear_wheels_lower": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])])
                }
            }
        },
        "starscream_to_vehicle": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.2,
            "bones": {
                "root": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.3, [30, 0, 0]), (0.9, [90, 0, 0]), (1.2, [90, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.3, [0, 2, 0]), (0.9, [0, 6, 0]), (1.2, [0, 6, 0])])
                },
                "head": {
                    "position": kfs([(0.0, [0, 0, 0]), (0.35, [0, -9, 0])]),
                    "scale": kfs([(0.0, SHOW), (0.4, SHOW), (0.55, HIDE), (1.2, HIDE)])
                },
                "right_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.8, [0, 0, -20])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.8, [-0.5, 0, 0])])
                },
                "left_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.8, [0, 0, 20])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.8, [0.5, 0, 0])])
                }
            }
        },
        "starscream_to_robot": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.2,
            "bones": {
                "root": {
                    "rotation": kfs([(0.0, [90, 0, 0]), (0.3, [90, 0, 0]), (0.9, [30, 0, 0]), (1.2, [0, 0, 0])]),
                    "position": kfs([(0.0, [0, 6, 0]), (0.3, [0, 6, 0]), (0.9, [0, 2, 0]), (1.2, [0, 0, 0])])
                },
                "head": {
                    "position": kfs([(0.0, [0, -9, 0]), (0.9, [0, 0, 0])]),
                    "scale": kfs([(0.0, HIDE), (0.65, HIDE), (0.8, SHOW), (1.2, SHOW)])
                },
                "right_arm": {
                    "rotation": kfs([(0.0, [0, 0, -20]), (0.4, [0, 0, -20]), (1.0, [0, 0, 0])]),
                    "position": kfs([(0.0, [-0.5, 0, 0]), (0.4, [-0.5, 0, 0]), (1.0, [0, 0, 0])])
                },
                "left_arm": {
                    "rotation": kfs([(0.0, [0, 0, 20]), (0.4, [0, 0, 20]), (1.0, [0, 0, 0])]),
                    "position": kfs([(0.0, [0.5, 0, 0]), (0.4, [0.5, 0, 0]), (1.0, [0, 0, 0])])
                }
            }
        },
        "starscream_fly": {
            "loop": True,
            "animation_length": 1.0,
            "bones": {
                "root": {
                    "rotation": [90, 0, 0],
                    "position": kfs([(0.0, [0, 6, 0]), (0.5, [0, 6.4, 0]), (1.0, [0, 6, 0])])
                },
                "head": {"position": [0, -9, 0], "scale": HIDE},
                "right_arm": {"rotation": [0, 0, -20], "position": [-0.5, 0, 0]},
                "left_arm": {"rotation": [0, 0, 20], "position": [0.5, 0, 0]},
                "seeker_wings": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [0, 0, -3]), (1.0, [0, 0, 0])])},
                "body": {"position": kfs([(0.0, [0, 0, 0]), (0.5, [0, 0.3, 0]), (1.0, [0, 0, 0])])}
            }
        }
    }
}
with open(os.path.join(ANIM_DIR, "player_transformer.animation.json"), "w") as f:
    json.dump(anims, f, indent=2)

# ---------------------------------------------------------------------------
# 5. Textures
# ---------------------------------------------------------------------------
from PIL import Image, ImageDraw  # noqa: E402

random.seed(7)


def shade(color, factor):
    return tuple(max(0, min(255, int(c * factor))) for c in color)


def paint_region(draw, x, y, w, h, base, outline=(24, 26, 32), noise=6):
    if w <= 0 or h <= 0:
        return
    for yy in range(int(h)):
        for xx in range(int(w)):
            factor = 1.0 + 0.10 * (1.0 - yy / max(1, h - 1))
            jitter = random.randint(-noise, noise) / 255.0
            c = shade(base, factor + jitter)
            draw.point((x + xx, y + yy), fill=c)
    if outline and w > 1 and h > 1:
        draw.rectangle([x, y, x + int(w) - 1, y + int(h) - 1], outline=outline)


def face_of(u, v, w, h, d, name):
    faces = {
        "top": (u + d, v, w, d),
        "bottom": (u + d + w, v, w, d),
        "right": (u, v + d, d, h),
        "front": (u + d, v + d, w, h),
        "left": (u + d + w, v + d, d, h),
        "back": (u + d + w + d, v + d, w, h),
    }
    return faces[name]


def paint_part(draw, u, v, w, h, d, colors):
    faces = face_of(u, v, w, h, d, "front")  # ensure helper consistent
    all_faces = {
        "top": (u + d, v, w, d),
        "bottom": (u + d + w, v, w, d),
        "right": (u, v + d, d, h),
        "front": (u + d, v + d, w, h),
        "left": (u + d + w, v + d, d, h),
        "back": (u + d + w + d, v + d, w, h),
    }
    for face, (x, y, rw, rh) in all_faces.items():
        base = colors.get(face, colors.get("all"))
        if base is None:
            continue
        paint_region(draw, x, y, rw, rh, base)


OPTIMUS_SKIN = "/tmp/agent-files/session-uploads-87176bb1/01a285a4-bff0-7385-b0df-065cf4746060/Optimus-Prime-on-planetminecraft-com.png"
RATCHET_SKIN = "/tmp/agent-files/session-uploads-87176bb1/01a285ec-2d1d-7543-a76d-ea120a651390/Transformers-g1-Ratchet-on-planetminecraft-com.png"

BASE_REGIONS = [(0, 0, 32, 16), (16, 16, 40, 32), (40, 16, 56, 32),
                (0, 16, 16, 32), (32, 48, 48, 64), (16, 48, 32, 64)]
OVERLAY_REGIONS = [(32, 0, 64, 16), (16, 32, 40, 48), (40, 32, 56, 48),
                   (0, 32, 16, 48), (48, 48, 64, 64), (0, 48, 16, 64)]


def copy_region_if_contentful(user, img, region):
    x0, y0, x1, y1 = region
    crop = user.crop(region).convert("RGBA")
    colors = crop.getcolors(x1 * x1)
    if colors is None:
        img.paste(crop, (x0, y0))
        return
    if len(colors) <= 2:
        return
    img.paste(crop, (x0, y0))


def make_skin(path, user_skin, generated_parts=None):
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    if generated_parts:
        draw = ImageDraw.Draw(img)
        for (u, v, w, h, d, colors) in generated_parts:
            paint_part(draw, u, v, w, h, d, colors)
    if user_skin and os.path.exists(user_skin):
        user = Image.open(user_skin).convert("RGBA")
        for region in BASE_REGIONS:
            x0, y0, x1, y1 = region
            img.paste(user.crop(region).convert("RGBA"), (x0, y0))
        for region in OVERLAY_REGIONS:
            copy_region_if_contentful(user, img, region)
    img.save(path)


make_skin(os.path.join(TEX_DIR, "optimus.png"), OPTIMUS_SKIN)
make_skin(os.path.join(TEX_DIR, "ratchet.png"), RATCHET_SKIN)

# Starscream - generated base layers (overlays stay transparent)
SGREY = (168, 172, 180)
DGREY = (120, 124, 134)
SRED = (190, 40, 44)
SBLUE = (60, 80, 160)
CANOPY = (90, 150, 210)
DARK = (44, 48, 56)
starscream_parts = [
    (0, 0, 8, 8, 8, {"all": DGREY}),
    (16, 16, 8, 12, 4, {"top": SGREY, "bottom": DGREY, "right": DGREY, "left": DGREY,
                        "back": SGREY, "front": SGREY}),
    (40, 16, 4, 12, 4, {"top": DGREY, "bottom": DARK, "right": SGREY, "left": SGREY, "back": SGREY, "front": SGREY}),
    (32, 48, 4, 12, 4, {"top": DGREY, "bottom": DARK, "right": SGREY, "left": SGREY, "back": SGREY, "front": SGREY}),
    (0, 16, 4, 12, 4, {"top": DGREY, "bottom": DARK, "right": SGREY, "left": SGREY, "back": SGREY, "front": SGREY}),
    (16, 48, 4, 12, 4, {"top": DGREY, "bottom": DARK, "right": SGREY, "left": SGREY, "back": SGREY, "front": SGREY}),
]
img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)
for part in starscream_parts:
    paint_part(draw, *part)
for face, rx, ry, rw, rh, color in [
    ("front", 2, 1, 4, 2, SRED), ("front", 1, 4, 6, 3, (210, 214, 220)),
    ("front", 1, 1, 6, 4, CANOPY), ("front", 0, 6, 8, 2, SRED), ("front", 0, 9, 8, 3, SBLUE),
]:
    x, y, _, _ = face_of(16, 16, 8, 12, 4, face)
    draw.rectangle([x + rx, y + ry, x + rx + rw - 1, y + ry + rh - 1], fill=color)
for u, v in [(40, 16), (32, 48), (0, 16), (16, 48)]:
    x, y, _, _ = face_of(u, v, 4, 12, 4, "front")
    draw.rectangle([x, y + 9, x + 3, y + 11], fill=DGREY)
img.save(os.path.join(TEX_DIR, "starscream.png"))

# --- alt_parts.png (64x64) --------------------------------------------------
SILVER = (204, 204, 204)
CHROME = (216, 222, 233)
CHROME_HI = (236, 239, 244)
STEEL_DARK = (76, 86, 106)
TIRE = (30, 30, 36)
TREAD = (46, 52, 64)
HUB = (188, 192, 200)
ALT_DARK = (70, 74, 84)
RRED = (200, 40, 44)
SGREY_W = (168, 172, 180)
CYAN = (90, 200, 240)
PURPLE = (170, 60, 220)


def chrome_region(draw, x, y, w, h, outline=STEEL_DARK):
    for yy in range(y, y + h):
        t = (yy - y) / max(1, h - 1)
        col = tuple(int(CHROME[i] + (CHROME_HI[i] - CHROME[i]) * (0.5 - abs(t - 0.5)) * 2) for i in range(3))
        draw.line([(x, yy), (x + w - 1, yy)], fill=col)
    draw.rectangle([x, y, x + w - 1, y + h - 1], outline=outline, width=1)


def wheel_texture(draw, u, v, w, h, d):
    tire_u, tire_v = u + d, v + d
    for yy in range(tire_v, tire_v + h):
        tread = TREAD if (yy - tire_v) % 2 == 0 else TIRE
        draw.line([(tire_u, yy), (tire_u + w - 1, yy)], fill=tread)
        draw.line([(tire_u + w + d, yy), (tire_u + 2 * w + d - 1, yy)], fill=tread)
    draw.rectangle([tire_u, tire_v, tire_u + w - 1, tire_v + h - 1], outline=(12, 12, 16), width=1)
    draw.rectangle([tire_u + w + d, tire_v, tire_u + 2 * w + d - 1, tire_v + h - 1], outline=(12, 12, 16), width=1)
    for side in (0, 1):
        sx = tire_u + (w + d) * side
        hx, hy = sx + w // 2 - 2, tire_v + h // 2 - 2
        draw.rectangle([hx, hy, hx + 3, hy + 3], fill=HUB, outline=ALT_DARK, width=1)
        draw.rectangle([hx + 1, hy + 1, hx + 1, hy + 1], fill=ALT_DARK)
        draw.rectangle([hx + 2, hy + 2, hx + 2, hy + 2], fill=ALT_DARK)
    draw.rectangle([u, v + d, u + d - 1, v + d + h - 1], fill=TIRE, outline=(12, 12, 16), width=1)
    draw.rectangle([u + d + w, v + d, u + 2 * d + w - 1, v + d + h - 1], fill=TIRE, outline=(12, 12, 16), width=1)
    draw.rectangle([u + d, v, u + d + w - 1, v + d - 1], fill=TREAD, outline=(12, 12, 16), width=1)
    draw.rectangle([u + d, v + d + h, u + d + w - 1, v + 2 * d + h - 1], fill=TIRE, outline=(12, 12, 16), width=1)


img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

random.seed(7)

# bumper (0,0) 16x2.5x2 - polished chrome with headlights on the front face
chrome_region(draw, 0, 0, 36, 5)
bx, by, _, _ = face_of(0, 0, 16, 2.5, 2, "front")
draw.rectangle([bx + 1, by, bx + 3, by + 1], fill=(255, 236, 150))
draw.rectangle([bx + 12, by, bx + 14, by + 1], fill=(255, 236, 150))
draw.rectangle([bx + 4, by, bx + 11, by + 1], fill=(245, 248, 252))

# radiator grille (0,5) 5x5x1.5 - silver frame with dark horizontal slats
gx, gy, _, _ = face_of(0, 5, 5, 5, 1.5, "front")
chrome_region(draw, 0, 5, 13, 7)
for sy in range(int(gy) + 1, int(gy) + 5, 2):
    draw.line([(int(gx) + 1, sy), (int(gx) + 3, sy)], fill=(52, 56, 66), width=1)

# exhaust pipes (36,0) and (42,0) 1.5x14x1.5 - polished chrome, dark opening on top
for pu in (36, 42):
    chrome_region(draw, pu, 0, 6, 16, outline=(56, 60, 70))
    tx, ty, _, _ = face_of(pu, 0, 1.5, 14, 1.5, "top")
    draw.rectangle([tx + 1, ty + 1, tx + 3, ty + 2], fill=(22, 24, 30))

# wheels: front pair (0,14) 2x6x6, rear pair (0,26) 2.5x6x6 (shared UV)
wheel_texture(draw, 0, 14, 2, 6, 6)
wheel_texture(draw, 0, 26, 2.5, 6, 6)

# siren (20,26) 3x6x2
paint_part(draw, 20, 26, 3, 6, 2, {"all": RRED})
draw.rectangle([21, 28, 21, 31], fill=(238, 240, 244))

# seeker nose (32,16) 4x8x4
paint_part(draw, 32, 16, 4, 8, 4, {"all": SGREY_W})
nx, ny, _, _ = face_of(32, 16, 4, 8, 4, "front")
draw.rectangle([nx + 1, ny + 5, nx + 2, ny + 7], fill=SRED)

# seeker wings (0,36) 12x10x1
paint_part(draw, 0, 36, 12, 10, 1, {"all": SGREY_W})
draw.rectangle([5, 38, 6, 46], fill=SRED)
draw.rectangle([18, 38, 19, 46], fill=SRED)

# energon axe: blade (32,36) 6x7x2.5, handle (0,48) 1x1.2x9
paint_part(draw, 32, 36, 6, 7, 2.5, {"all": SILVER})
ax, ay, _, _ = face_of(32, 36, 6, 7, 2.5, "front")
draw.rectangle([ax + 1, ay + 1, ax + 4, ay + 5], fill=CYAN)
paint_part(draw, 0, 48, 1, 1.2, 9, {"all": (120, 90, 40)})

# optimus blaster: body (20,48) 2.5x3x8, barrel (42,48) 1.3x1.6x6
paint_part(draw, 20, 48, 2.5, 3, 8, {"all": (72, 88, 150)})
paint_part(draw, 42, 48, 1.3, 1.6, 6, {"all": SILVER})

# ratchet tool (0,52) 2.5x3x6
paint_part(draw, 0, 52, 2.5, 3, 6, {"all": (222, 226, 232)})

# null blade (18,60) 1x2.4x10
paint_part(draw, 18, 60, 1, 2.4, 10, {"all": (70, 40, 110)})

# null rays (48,0) 2x2x6
paint_part(draw, 48, 0, 2, 2, 6, {"all": (80, 50, 120)})
draw.rectangle([52, 4, 55, 7], fill=PURPLE)

# scalpel (48,8) 0.8x0.8x7
paint_part(draw, 48, 8, 0.8, 0.8, 7, {"all": (225, 228, 235)})
img.save(os.path.join(TEX_DIR, "alt_parts.png"))

# --- optimus_trailer.png (128x128) -------------------------------------------
TRAILER_SILVER = (196, 200, 208)
TRAILER_BLUE = (48, 80, 156)
img = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)
paint_part(draw, 0, 0, 24, 10, 26, {"all": TRAILER_SILVER})
fx, fy, _, _ = face_of(0, 0, 24, 10, 26, "front")
draw.rectangle([fx, fy + 2, fx + 23, fy + 4], fill=TRAILER_BLUE)
bx, by, _, _ = face_of(0, 0, 24, 10, 26, "back")
draw.rectangle([bx, by + 2, bx + 23, by + 4], fill=TRAILER_BLUE)
tx, ty, _, _ = face_of(0, 0, 24, 10, 26, "top")
draw.rectangle([tx + 8, ty + 2, tx + 15, ty + 23], fill=TRAILER_BLUE)
paint_part(draw, 0, 40, 2, 5, 5, {"all": TIRE})
paint_part(draw, 16, 40, 2, 5, 5, {"all": TIRE})
img.save(os.path.join(TEX_DIR, "optimus_trailer.png"))

# ---------------------------------------------------------------------------
# 6. Lang
# ---------------------------------------------------------------------------
en_us = {
    "key.categories.g1transformers": "G1 Transformers",
    "key.g1transformers.transform": "Transform (R)",
    "key.g1transformers.melee": "Melee Attack (G)",
    "key.g1transformers.ranged": "Ranged Attack (Z)",
    "key.g1transformers.special": "Special Ability (V)",
    "character.g1transformers.none": "Human",
    "character.g1transformers.optimus": "Optimus Prime",
    "character.g1transformers.ratchet": "Ratchet",
    "character.g1transformers.starscream": "Starscream",
    "message.g1transformers.command_set": "Assigned %s to %s",
    "message.g1transformers.command_clear": "Transformer form cleared for %s",
    "message.g1transformers.unknown": "Unknown transformer: %s"
}
ru_ru = {
    "key.categories.g1transformers": "G1 Трансформеры",
    "key.g1transformers.transform": "Трансформация (R)",
    "key.g1transformers.melee": "Ближний бой (G)",
    "key.g1transformers.ranged": "Дальний бой (Z)",
    "key.g1transformers.special": "Спецспособность (V)",
    "character.g1transformers.none": "Человек",
    "character.g1transformers.optimus": "Оптимус Прайм",
    "character.g1transformers.ratchet": "Рэтчет",
    "character.g1transformers.starscream": "Старскрим",
    "message.g1transformers.command_set": "Игроку %s назначен трансформер: %s",
    "message.g1transformers.command_clear": "Форма трансформера у игрока %s сброшена",
    "message.g1transformers.unknown": "Неизвестный трансформер: %s"
}
with open(os.path.join(LANG_DIR, "en_us.json"), "w", encoding="utf-8") as f:
    json.dump(en_us, f, ensure_ascii=False, indent=2)
with open(os.path.join(LANG_DIR, "ru_ru.json"), "w", encoding="utf-8") as f:
    json.dump(ru_ru, f, ensure_ascii=False, indent=2)

print("OK: geo (player/alt/trailer), animations, textures, lang generated")
