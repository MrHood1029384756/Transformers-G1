#!/usr/bin/env python3
"""Generates all assets for the player-model rewrite (v0.4.0):
geo/player_transformer.geo.json, animations/player_transformer.animation.json,
textures/entity/{optimus,ratchet,starscream}.png (64x64), lang files."""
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


def cube(origin, size, uv, rotation=None):
    c = {"origin": list(origin), "size": list(size), "uv": list(uv)}
    if rotation is not None:
        c["rotation"] = list(rotation)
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


geo = {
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
            bone("body", "root", [0, 24, 0], [cube((-4, 12, -2), (8, 12, 4), (16, 16))]),
            bone("head", "body", [0, 24, 0], [cube((-4, 24, -4), (8, 8, 8), (0, 0))]),
            bone("right_arm", "body", [-5, 22, 0], [cube((-8, 10, -2), (4, 12, 4), (40, 16))]),
            bone("left_arm", "body", [5, 22, 0], [cube((4, 10, -2), (4, 12, 4), (32, 48))]),
            bone("right_leg", "root", [-1.9, 12, 0], [cube((-3.9, 0, -2), (4, 12, 4), (0, 16))]),
            bone("left_leg", "root", [1.9, 12, 0], [cube((-0.1, 0, -2), (4, 12, 4), (16, 48))]),
            bone("alt_bumper", "root", [0, 28, -1.5],
                 [cube((-6, 26, -3), (12, 4, 3), (0, 32))]),
            bone("front_wheel_left", "root", [-6, 19.5, -3.5],
                 [cube((-7, 17, -6), (2, 5, 5), (32, 0))]),
            bone("front_wheel_right", "root", [6, 19.5, -3.5],
                 [cube((5, 17, -6), (2, 5, 5), (48, 0))]),
            bone("rear_wheel_left", "root", [-6, 6, -3.5],
                 [cube((-7, 3.5, -6), (2, 5, 5), (0, 56))]),
            bone("rear_wheel_right", "root", [6, 6, -3.5],
                 [cube((5, 3.5, -6), (2, 5, 5), (48, 48))]),
            bone("alt_siren", "root", [0, 17, 3],
                 [cube((-1.5, 14, 2), (3, 6, 2), (0, 48))]),
            bone("seeker_nose", "root", [0, 28, 0],
                 [cube((-2, 24, -2), (4, 8, 4), (32, 32))]),
            bone("seeker_wings", "body", [0, 19, 2.5],
                 [cube((-14, 14, 2), (12, 10, 1), (0, 40)),
                  cube((2, 14, 2), (12, 10, 1), (0, 40))]),
        ]
    }]
}
with open(os.path.join(GEO_DIR, "player_transformer.geo.json"), "w") as f:
    json.dump(geo, f, indent=2)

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
                "seeker_wings": {"rotation": kfs([(0.0, [0, 0, 2]), (1.5, [0, 0, -2]), (3.0, [0, 0, 2])])}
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
                "left_arm": {"rotation": kfs([(0.0, [32, 0, -2]), (0.5, [-32, 0, -2]), (1.0, [32, 0, -2])])}
            }
        },
        "optimus_to_vehicle": {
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
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.8, [-90, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.8, [1, 0, 0])])
                },
                "left_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.8, [-90, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.8, [-1, 0, 0])])
                },
                "alt_bumper": {"scale": kfs([(0.0, HIDE), (0.7, HIDE), (0.95, SHOW), (1.2, SHOW)])},
                "front_wheel_left": {"scale": kfs([(0.0, HIDE), (0.7, HIDE), (0.95, SHOW), (1.2, SHOW)])},
                "front_wheel_right": {"scale": kfs([(0.0, HIDE), (0.7, HIDE), (0.95, SHOW), (1.2, SHOW)])},
                "rear_wheel_left": {"scale": kfs([(0.0, HIDE), (0.7, HIDE), (0.95, SHOW), (1.2, SHOW)])},
                "rear_wheel_right": {"scale": kfs([(0.0, HIDE), (0.7, HIDE), (0.95, SHOW), (1.2, SHOW)])}
            }
        },
        "optimus_to_robot": {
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
                    "rotation": kfs([(0.0, [-90, 0, 0]), (0.4, [-90, 0, 0]), (1.0, [0, 0, 0])]),
                    "position": kfs([(0.0, [1, 0, 0]), (0.4, [1, 0, 0]), (1.0, [0, 0, 0])])
                },
                "left_arm": {
                    "rotation": kfs([(0.0, [-90, 0, 0]), (0.4, [-90, 0, 0]), (1.0, [0, 0, 0])]),
                    "position": kfs([(0.0, [-1, 0, 0]), (0.4, [-1, 0, 0]), (1.0, [0, 0, 0])])
                },
                "alt_bumper": {"scale": kfs([(0.0, SHOW), (0.3, SHOW), (0.6, HIDE), (1.2, HIDE)])},
                "front_wheel_left": {"scale": kfs([(0.0, SHOW), (0.3, SHOW), (0.6, HIDE), (1.2, HIDE)])},
                "front_wheel_right": {"scale": kfs([(0.0, SHOW), (0.3, SHOW), (0.6, HIDE), (1.2, HIDE)])},
                "rear_wheel_left": {"scale": kfs([(0.0, SHOW), (0.3, SHOW), (0.6, HIDE), (1.2, HIDE)])},
                "rear_wheel_right": {"scale": kfs([(0.0, SHOW), (0.3, SHOW), (0.6, HIDE), (1.2, HIDE)])}
            }
        },
        "optimus_drive": {
            "loop": True,
            "animation_length": 0.5,
            "bones": {
                "root": {
                    "rotation": [90, 0, 0],
                    "position": kfs([(0.0, [0, 6, 0]), (0.25, [0, 6.3, 0]), (0.5, [0, 6, 0])])
                },
                "head": {"position": [0, -9, 0], "scale": HIDE},
                "right_arm": {"rotation": [-90, 0, 0], "position": [1, 0, 0]},
                "left_arm": {"rotation": [-90, 0, 0], "position": [-1, 0, 0]}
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
                "left_leg": {"position": kfs([(0.0, [0, 0, 0]), (0.6, [0.1, 0, 0])])},
                "alt_bumper": {"scale": kfs([(0.0, HIDE), (0.7, HIDE), (1.1, SHOW), (1.2, SHOW)])},
                "alt_siren": {"scale": kfs([(0.0, HIDE), (0.85, HIDE), (1.2, SHOW)])},
                "front_wheel_left": {"scale": kfs([(0.0, HIDE), (0.8, HIDE), (1.2, SHOW)])},
                "front_wheel_right": {"scale": kfs([(0.0, HIDE), (0.8, HIDE), (1.2, SHOW)])},
                "rear_wheel_left": {"scale": kfs([(0.0, HIDE), (0.7, HIDE), (1.2, SHOW)])},
                "rear_wheel_right": {"scale": kfs([(0.0, HIDE), (0.7, HIDE), (1.2, SHOW)])}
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
                "left_leg": {"position": kfs([(0.0, [0.1, 0, 0]), (0.6, [0, 0, 0])])},
                "alt_bumper": {"scale": kfs([(0.0, SHOW), (0.3, SHOW), (0.6, HIDE), (1.2, HIDE)])},
                "alt_siren": {"scale": kfs([(0.0, SHOW), (0.3, SHOW), (0.6, HIDE), (1.2, HIDE)])},
                "front_wheel_left": {"scale": kfs([(0.0, SHOW), (0.3, SHOW), (0.6, HIDE), (1.2, HIDE)])},
                "front_wheel_right": {"scale": kfs([(0.0, SHOW), (0.3, SHOW), (0.6, HIDE), (1.2, HIDE)])},
                "rear_wheel_left": {"scale": kfs([(0.0, SHOW), (0.3, SHOW), (0.6, HIDE), (1.2, HIDE)])},
                "rear_wheel_right": {"scale": kfs([(0.0, SHOW), (0.3, SHOW), (0.6, HIDE), (1.2, HIDE)])}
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
                "left_leg": {"position": [0.1, 0, 0]}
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
                },
                "seeker_nose": {"scale": kfs([(0.0, HIDE), (0.7, HIDE), (0.95, SHOW), (1.2, SHOW)])}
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
                },
                "seeker_nose": {"scale": kfs([(0.0, SHOW), (0.3, SHOW), (0.6, HIDE), (1.2, HIDE)])}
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
# 64x64 skins
# ---------------------------------------------------------------------------
from PIL import Image, ImageDraw  # noqa: E402

random.seed(7)


def shade(color, factor):
    return tuple(max(0, min(255, int(c * factor))) for c in color)


def paint_region(draw, x, y, w, h, base, outline=(24, 26, 32), noise=6):
    for yy in range(h):
        for xx in range(w):
            factor = 1.0 + 0.10 * (1.0 - yy / max(1, h - 1))
            jitter = random.randint(-noise, noise) / 255.0
            c = shade(base, factor + jitter)
            draw.point((x + xx, y + yy), fill=c)
    if outline and w > 1 and h > 1:
        draw.rectangle([x, y, x + w - 1, y + h - 1], outline=outline)


def paint_part(draw, u, v, w, h, d, colors, accents=None):
    """colors: dict face->base color. accents: list of (face, rx, ry, rw, rh, color)."""
    faces = {
        "top": (u + d, v, w, d),
        "bottom": (u + d + w, v, w, d),
        "right": (u, v + d, d, h),
        "front": (u + d, v + d, w, h),
        "left": (u + d + w, v + d, d, h),
        "back": (u + d + w + d, v + d, w, h),
    }
    for face, (x, y, rw, rh) in faces.items():
        base = colors.get(face, colors.get("all"))
        if base is None:
            continue
        paint_region(draw, x, y, rw, rh, base)
    if accents:
        for face, rx, ry, rw, rh, color in accents:
            x, y, _, _ = faces[face]
            draw.rectangle([x + rx, y + ry, x + rx + rw - 1, y + ry + rh - 1], fill=color)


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


def make_skin(path, palette, accents, user_skin=None):
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for (u, v, w, h, d, colors) in palette:
        paint_part(draw, u, v, w, h, d, colors)
    for (u, v, w, h, d, face, rx, ry, rw, rh, color) in accents:
        x, y, _, _ = face_of(u, v, w, h, d, face)
        draw.rectangle([x + rx, y + ry, x + rx + rw - 1, y + ry + rh - 1], fill=color)
    if user_skin:
        user = Image.open(user_skin).convert("RGBA")
        for region in [(0, 0, 32, 16), (16, 16, 40, 32), (40, 16, 56, 32),
                       (0, 16, 16, 32), (32, 48, 48, 64), (16, 48, 32, 64)]:
            img.paste(user.crop(region), (region[0], region[1]))
    img.save(path)


SILVER = (204, 204, 204)
DARK = (70, 74, 84)
TIRE = (38, 38, 42)
HUB = (188, 192, 200)

ALT_COLORS = {
    "top": SILVER, "bottom": DARK, "right": SILVER, "front": SILVER,
    "left": SILVER, "back": SILVER,
}

BUMPER = (0, 32, 12, 4, 3, ALT_COLORS)
SIREN_PART = (0, 48, 3, 6, 2, {"top": (222, 48, 48), "bottom": DARK, "front": (238, 240, 244),
                               "back": (222, 48, 48), "right": (222, 48, 48), "left": (222, 48, 48)})
NOSE = (32, 32, 4, 8, 4, {"top": (150, 154, 164), "bottom": (120, 124, 134), "front": (150, 154, 164),
                          "back": (150, 154, 164), "right": (150, 154, 164), "left": (150, 154, 164)})
WING = (0, 40, 12, 10, 1, {"top": (168, 172, 180), "bottom": (120, 124, 134), "front": (168, 172, 180),
                           "back": (168, 172, 180), "right": (140, 144, 152), "left": (140, 144, 152)})

WHEELS = [
    (32, 0), (48, 0), (0, 56), (48, 48),
]

WHEEL_COLORS = {
    "top": TIRE, "bottom": TIRE, "right": TIRE, "front": TIRE, "left": TIRE, "back": TIRE,
}


def wheel_accents():
    out = []
    for (u, v) in WHEELS:
        out.append((u, v, 2, 5, 5, "front", 0, 1, 2, 3, HUB))
        out.append((u, v, 2, 5, 5, "back", 0, 1, 2, 3, HUB))
        out.append((u, v, 2, 5, 5, "top", 0, 1, 2, 3, HUB))
        out.append((u, v, 2, 5, 5, "bottom", 0, 1, 2, 3, HUB))
    return out


# --- Optimus ---------------------------------------------------------------
BLUE = (48, 80, 156)
DEEPBLUE = (36, 58, 118)
RED = (190, 42, 38)
DEEPRED = (140, 30, 28)
YELLOW = (240, 200, 60)
GLASS = (110, 160, 220)

optimus_parts = [
    (0, 0, 8, 8, 8, {"top": BLUE, "bottom": BLUE, "right": BLUE, "left": BLUE, "back": BLUE, "front": BLUE}),
    (16, 16, 8, 12, 4, {"top": SILVER, "bottom": DARK, "right": DEEPBLUE, "left": DEEPBLUE,
                        "back": RED, "front": RED}),
    (40, 16, 4, 12, 4, {"top": DEEPRED, "bottom": DARK, "right": RED, "left": RED, "back": RED, "front": RED}),
    (32, 48, 4, 12, 4, {"top": DEEPRED, "bottom": DARK, "right": RED, "left": RED, "back": RED, "front": RED}),
    (0, 16, 4, 12, 4, {"top": DEEPBLUE, "bottom": DARK, "right": BLUE, "left": BLUE, "back": BLUE, "front": BLUE}),
    (16, 48, 4, 12, 4, {"top": DEEPBLUE, "bottom": DARK, "right": BLUE, "left": BLUE, "back": BLUE, "front": BLUE}),
    BUMPER, SIREN_PART, NOSE, WING,
] + [(u, v, 2, 5, 5, WHEEL_COLORS) for (u, v) in WHEELS]

optimus_accents = [
    (0, 0, 8, 8, 8, "front", 2, 1, 4, 2, YELLOW),
    (0, 0, 8, 8, 8, "front", 1, 4, 6, 3, SILVER),
    (0, 0, 8, 8, 8, "top", 2, 2, 4, 4, DEEPBLUE),
    (16, 16, 8, 12, 4, "front", 1, 1, 6, 3, GLASS),
    (16, 16, 8, 12, 4, "front", 2, 5, 4, 2, SILVER),
    (16, 16, 8, 12, 4, "front", 0, 8, 8, 4, DEEPBLUE),
    (40, 16, 4, 12, 4, "front", 0, 9, 4, 3, SILVER),
    (32, 48, 4, 12, 4, "front", 0, 9, 4, 3, SILVER),
    (0, 16, 4, 12, 4, "front", 0, 9, 4, 3, SILVER),
    (16, 48, 4, 12, 4, "front", 0, 9, 4, 3, SILVER),
    (0, 40, 12, 10, 1, "front", 5, 0, 2, 10, RED),
    (0, 40, 12, 10, 1, "back", 5, 0, 2, 10, RED),
    (0, 32, 12, 4, 3, "front", 0, 1, 12, 2, SILVER),
] + wheel_accents()

OPTIMUS_SKIN = "/tmp/agent-files/session-uploads-87176bb1/01a285a4-bff0-7385-b0df-065cf4746060/Optimus-Prime-on-planetminecraft-com.png"
RATCHET_SKIN = "/tmp/agent-files/session-uploads-87176bb1/01a285ec-2d1d-7543-a76d-ea120a651390/Transformers-g1-Ratchet-on-planetminecraft-com.png"
import os as _os  # noqa: E402
make_skin(os.path.join(TEX_DIR, "optimus.png"), optimus_parts, optimus_accents,
          user_skin=OPTIMUS_SKIN if _os.path.exists(OPTIMUS_SKIN) else None)

# --- Ratchet ----------------------------------------------------------------
WHITE = (234, 238, 242)
OFFWHITE = (208, 214, 222)
RRED = (200, 40, 44)
DEEPR = (150, 28, 32)
CYAN = (90, 170, 220)

ratchet_parts = [
    (0, 0, 8, 8, 8, {"all": RRED}),
    (16, 16, 8, 12, 4, {"top": OFFWHITE, "bottom": DARK, "right": OFFWHITE, "left": OFFWHITE,
                        "back": WHITE, "front": WHITE}),
    (40, 16, 4, 12, 4, {"top": RRED, "bottom": DARK, "right": WHITE, "left": WHITE, "back": WHITE, "front": WHITE}),
    (32, 48, 4, 12, 4, {"top": RRED, "bottom": DARK, "right": WHITE, "left": WHITE, "back": WHITE, "front": WHITE}),
    (0, 16, 4, 12, 4, {"top": OFFWHITE, "bottom": DARK, "right": WHITE, "left": WHITE, "back": WHITE, "front": WHITE}),
    (16, 48, 4, 12, 4, {"top": OFFWHITE, "bottom": DARK, "right": WHITE, "left": WHITE, "back": WHITE, "front": WHITE}),
    BUMPER, SIREN_PART, NOSE, WING,
] + [(u, v, 2, 5, 5, WHEEL_COLORS) for (u, v) in WHEELS]

ratchet_accents = [
    (0, 0, 8, 8, 8, "front", 2, 1, 4, 2, CYAN),
    (0, 0, 8, 8, 8, "front", 1, 4, 6, 3, WHITE),
    (16, 16, 8, 12, 4, "front", 3, 0, 2, 8, RRED),
    (16, 16, 8, 12, 4, "front", 0, 8, 8, 4, OFFWHITE),
    (40, 16, 4, 12, 4, "front", 0, 0, 4, 2, RRED),
    (32, 48, 4, 12, 4, "front", 0, 0, 4, 2, RRED),
    (0, 16, 4, 12, 4, "front", 0, 9, 4, 3, RRED),
    (16, 48, 4, 12, 4, "front", 0, 9, 4, 3, RRED),
    (0, 40, 12, 10, 1, "front", 5, 0, 2, 10, RRED),
    (0, 40, 12, 10, 1, "back", 5, 0, 2, 10, RRED),
    (0, 32, 12, 4, 3, "front", 0, 1, 12, 2, RRED),
] + wheel_accents()

make_skin(os.path.join(TEX_DIR, "ratchet.png"), ratchet_parts, ratchet_accents,
          user_skin=RATCHET_SKIN if _os.path.exists(RATCHET_SKIN) else None)

# --- Starscream -------------------------------------------------------------
SGREY = (168, 172, 180)
DGREY = (120, 124, 134)
SRED = (190, 40, 44)
SBLUE = (60, 80, 160)
CANOPY = (90, 150, 210)

starscream_parts = [
    (0, 0, 8, 8, 8, {"all": DGREY}),
    (16, 16, 8, 12, 4, {"top": SGREY, "bottom": DGREY, "right": DGREY, "left": DGREY,
                        "back": SGREY, "front": SGREY}),
    (40, 16, 4, 12, 4, {"top": DGREY, "bottom": DARK, "right": SGREY, "left": SGREY, "back": SGREY, "front": SGREY}),
    (32, 48, 4, 12, 4, {"top": DGREY, "bottom": DARK, "right": SGREY, "left": SGREY, "back": SGREY, "front": SGREY}),
    (0, 16, 4, 12, 4, {"top": DGREY, "bottom": DARK, "right": SGREY, "left": SGREY, "back": SGREY, "front": SGREY}),
    (16, 48, 4, 12, 4, {"top": DGREY, "bottom": DARK, "right": SGREY, "left": SGREY, "back": SGREY, "front": SGREY}),
    BUMPER, SIREN_PART, NOSE, WING,
] + [(u, v, 2, 5, 5, WHEEL_COLORS) for (u, v) in WHEELS]

starscream_accents = [
    (0, 0, 8, 8, 8, "front", 2, 1, 4, 2, SRED),
    (0, 0, 8, 8, 8, "front", 1, 4, 6, 3, (210, 214, 220)),
    (16, 16, 8, 12, 4, "front", 1, 1, 6, 4, CANOPY),
    (16, 16, 8, 12, 4, "front", 0, 6, 8, 2, SRED),
    (16, 16, 8, 12, 4, "front", 0, 9, 8, 3, SBLUE),
    (40, 16, 4, 12, 4, "front", 0, 9, 4, 3, DGREY),
    (32, 48, 4, 12, 4, "front", 0, 9, 4, 3, DGREY),
    (0, 16, 4, 12, 4, "front", 0, 9, 4, 3, DGREY),
    (16, 48, 4, 12, 4, "front", 0, 9, 4, 3, DGREY),
    (0, 40, 12, 10, 1, "front", 0, 4, 12, 2, SRED),
    (0, 40, 12, 10, 1, "back", 0, 4, 12, 2, SRED),
    (0, 40, 12, 10, 1, "front", 5, 0, 2, 10, DGREY),
    (32, 32, 4, 8, 4, "front", 0, 0, 4, 2, SRED),
] + wheel_accents()

make_skin(os.path.join(TEX_DIR, "starscream.png"), starscream_parts, starscream_accents)

# ---------------------------------------------------------------------------
# Lang
# ---------------------------------------------------------------------------
en_us = {
    "key.categories.g1transformers": "G1 Transformers",
    "key.g1transformers.transform": "Transform (R)",
    "key.g1transformers.cycle": "Cycle Character (G)",
    "key.g1transformers.boost": "Thrusters (V)",
    "character.g1transformers.none": "Human",
    "character.g1transformers.optimus": "Optimus Prime",
    "character.g1transformers.ratchet": "Ratchet",
    "character.g1transformers.starscream": "Starscream",
    "message.g1transformers.set": "Character: %s",
    "message.g1transformers.cycled": "Character: %s",
    "message.g1transformers.unknown": "Unknown character: %s"
}
ru_ru = {
    "key.categories.g1transformers": "G1 Трансформеры",
    "key.g1transformers.transform": "Трансформация (R)",
    "key.g1transformers.cycle": "Сменить персонажа (G)",
    "key.g1transformers.boost": "Тяга / форсаж (V)",
    "character.g1transformers.none": "Человек",
    "character.g1transformers.optimus": "Оптимус Прайм",
    "character.g1transformers.ratchet": "Рэтчет",
    "character.g1transformers.starscream": "Старскрим",
    "message.g1transformers.set": "Персонаж: %s",
    "message.g1transformers.cycled": "Персонаж: %s",
    "message.g1transformers.unknown": "Неизвестный персонаж: %s"
}
with open(os.path.join(LANG_DIR, "en_us.json"), "w", encoding="utf-8") as f:
    json.dump(en_us, f, ensure_ascii=False, indent=2)
with open(os.path.join(LANG_DIR, "ru_ru.json"), "w", encoding="utf-8") as f:
    json.dump(ru_ru, f, ensure_ascii=False, indent=2)

print("OK: geo, animations, skins, lang generated")
