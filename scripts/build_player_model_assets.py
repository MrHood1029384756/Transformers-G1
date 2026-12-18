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


def cube(origin, size, uv, rotation=None, inflate=None, pivot=None):
    c = {"origin": list(origin), "size": list(size), "uv": list(uv)}
    if rotation is not None:
        c["rotation"] = list(rotation)
    if pivot is not None:
        c["pivot"] = list(pivot)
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
            "texture_width": 128,
            "texture_height": 128,
            "visible_bounds_width": 6.0,
            "visible_bounds_height": 4.0,
            "visible_bounds_offset": [0, 1.5, 0]
        },
        "bones": [
            bone("root", None, [0, 0, 0]),
            bone("body", "root", [0, 24, 0]),
            bone("head", "body", [0, 24, 0]),
            bone("right_arm", "body", [-5, 22, 0]),
            bone("left_arm", "body", [5, 22, 0]),
            bone("right_leg", "root", [-1.9, 12, 0]),
            bone("left_leg", "root", [1.9, 12, 0]),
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
            bone("seeker_robot_wings", "body", [0, 22, 2], [
                cube((-6, 8, 2.2), (3, 15, 1.0), (68, 0),
                     rotation=(8, 25, -10), pivot=(-3, 21, 2.5)),
                cube((-9, 8, 2.2), (3, 12, 1.0), (76, 0),
                     rotation=(8, 25, -10), pivot=(-3, 21, 2.5)),
                cube((-12, 8, 2.2), (3, 8, 1.0), (84, 0),
                     rotation=(8, 25, -10), pivot=(-3, 21, 2.5)),
                cube((-14.5, 8, 2.2), (2.5, 4.5, 1.0), (92, 0),
                     rotation=(8, 25, -10), pivot=(-3, 21, 2.5)),
                cube((3, 8, 2.2), (3, 15, 1.0), (68, 0),
                     rotation=(8, -25, 10), pivot=(3, 21, 2.5)),
                cube((6, 8, 2.2), (3, 12, 1.0), (76, 0),
                     rotation=(8, -25, 10), pivot=(3, 21, 2.5)),
                cube((9, 8, 2.2), (3, 8, 1.0), (84, 0),
                     rotation=(8, -25, 10), pivot=(3, 21, 2.5)),
                cube((12, 8, 2.2), (2.5, 4.5, 1.0), (92, 0),
                     rotation=(8, -25, 10), pivot=(3, 21, 2.5)),
                cube((-6.5, 2, 2.2), (3.5, 6, 0.8), (100, 0)),
                cube((-8.5, 2, 2.2), (2, 3.5, 0.8), (110, 0)),
                cube((3.0, 2, 2.2), (3.5, 6, 0.8), (100, 0)),
                cube((6.5, 2, 2.2), (2, 3.5, 0.8), (110, 0))
            ]),
            bone("null_ray_right", "right_arm", [-6, 14, 0],
                 [cube((-7.6, 13, -3), (2, 2, 6), (48, 0))]),
            bone("null_ray_left", "left_arm", [6, 14, 0],
                 [cube((5.6, 13, -3), (2, 2, 6), (48, 0))]),
            bone("shoulder_cannon", "body", [-5, 24, 0], [
                cube((-7.5, 25, -3), (3, 5, 8), (44, 60)),
                cube((-6.8, 28.5, -6.5), (1.6, 1.8, 4), (44, 74))
            ]),
            bone("optimus_helmet_ears", "head", [0, 24, 0], [
                cube((-4.8, 27, -1), (1, 6, 2), (56, 28)),
                cube((3.8, 27, -1), (1, 6, 2), (56, 28)),
                cube((-1, 31.5, -4.2), (2, 2, 8.4), (66, 44))
            ]),
            bone("pipe_right", "body", [-4.6, 21, 2.25],
                 [cube((-5.2, 16, 1.5), (1.2, 10, 1.5), (96, 36))]),
            bone("pipe_left", "body", [4.6, 21, 2.25],
                 [cube((4.0, 16, 1.5), (1.2, 10, 1.5), (96, 36))]),
            bone("wheel_rl1", "right_leg", [-4.4, 7.5, 0],
                 [cube((-5.1, 5, -2.5), (1.4, 5, 5), (76, 52))]),
            bone("wheel_rl2", "right_leg", [-4.4, 2.5, 0],
                 [cube((-5.1, 0, -2.5), (1.4, 5, 5), (76, 52))]),
            bone("wheel_rr1", "left_leg", [4.4, 7.5, 0],
                 [cube((3.7, 5, -2.5), (1.4, 5, 5), (76, 52))]),
            bone("wheel_rr2", "left_leg", [4.4, 2.5, 0],
                 [cube((3.7, 0, -2.5), (1.4, 5, 5), (76, 52))]),
            bone("wheel_fl", "body", [-4.8, 12, -1.5],
                 [cube((-5.5, 9.5, -4), (1.4, 5, 5), (100, 50))]),
            bone("wheel_fr", "body", [4.8, 12, -1.5],
                 [cube((4.1, 9.5, -4), (1.4, 5, 5), (100, 50))]),
            bone("soundwave_blaster", "right_arm", [-6, 13, 0],
                 [cube((-7.2, 11.5, -4.5), (1.5, 2, 6), (49, 38))]),
        ]
    }]
}
with open(os.path.join(GEO_DIR, "alt_parts.geo.json"), "w") as f:
    json.dump(alt_geo, f, indent=2)

# ---------------------------------------------------------------------------
# 3. optimus_trailer.geo.json - G1 trailer, 2.5 blocks wide (40px),
#    3.0 blocks tall (48px), 4.5 blocks long (72px), texture 256x256
# ---------------------------------------------------------------------------
trailer_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": "geometry.optimus_trailer",
            "texture_width": 256,
            "texture_height": 256,
            "visible_bounds_width": 6.0,
            "visible_bounds_height": 4.0,
            "visible_bounds_offset": [0, 1.5, 2.5]
        },
        "bones": [
            bone("trailer_root", None, [0, 0, 0]),
            bone("trailer_body", "trailer_root", [0, 12, 50], [
                cube((-20, 12, 10), (40, 36, 80), (0, 0)),
                cube((-14, 24, 8.8), (28, 18, 1.2), (0, 110)),
                cube((-19, 13, 89.5), (38, 34, 1), (64, 110))
            ]),
            bone("trailer_chassis", "trailer_root", [0, 6, 50], [
                cube((-15, 6, 50), (30, 6, 32), (132, 150)),
                cube((-3, 8, 16), (6, 4, 8), (0, 148)),
                cube((-14, 2, 24), (3, 10, 4), (32, 148)),
                cube((11, 2, 24), (3, 10, 4), (48, 148)),
                cube((-19.5, 2, 85), (7, 10, 1.5), (64, 148)),
                cube((12.5, 2, 85), (7, 10, 1.5), (84, 148))
            ]),
            bone("trailer_wheel_fl", "trailer_root", [-18, 6, 60],
                 [cube((-20.5, 0, 54), (5, 12, 12), (0, 170))]),
            bone("trailer_wheel_fr", "trailer_root", [18, 6, 60],
                 [cube((15.5, 0, 54), (5, 12, 12), (36, 170))]),
            bone("trailer_wheel_rl", "trailer_root", [-18, 6, 74],
                 [cube((-20.5, 0, 68), (5, 12, 12), (0, 196))]),
            bone("trailer_wheel_rr", "trailer_root", [18, 6, 74],
                 [cube((15.5, 0, 68), (5, 12, 12), (36, 196))])
        ]
    }]
}
with open(os.path.join(GEO_DIR, "optimus_trailer.geo.json"), "w") as f:
    json.dump(trailer_geo, f, indent=2)

# ---------------------------------------------------------------------------
# 4. Animations
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# 2b. optimus_truck.geo.json - dedicated G1 Freightliner FL86 tractor (128x128)
# ---------------------------------------------------------------------------
truck_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": "geometry.optimus_truck",
            "texture_width": 128,
            "texture_height": 128,
            "visible_bounds_width": 6.0,
            "visible_bounds_height": 3.0,
            "visible_bounds_offset": [0, 1.0, 0]
        },
        "bones": [
            bone("truck_root", None, [0, 0, 0]),
            bone("chassis", "truck_root", [0, 0, 0], [
                cube((-7, 3, -22), (14, 3, 44), (0, 0)),
                cube((-12, 6, 2), (5, 2, 16), (0, 48)),
                cube((7, 6, 2), (5, 2, 16), (0, 48)),
                cube((-4, 6, 14), (8, 1.5, 8), (44, 48)),
                cube((-9.5, 3.5, -6), (3.5, 4, 12), (0, 68)),
                cube((6, 3.5, -6), (3.5, 4, 12), (0, 68))
            ]),
            bone("cab", "truck_root", [0, 6, -12], [
                cube((-9, 6, -21), (18, 16, 15), (0, 86)),
                cube((-8, 14, -21.3), (7, 6, 1), (68, 0)),
                cube((1, 14, -21.3), (7, 6, 1), (68, 0)),
                cube((-9.3, 20.5, -22.2), (18.6, 1.5, 2), (68, 10)),
                cube((-2.5, 22, -11), (1, 0.8, 1), (68, 15)),
                cube((-0.5, 22, -11), (1, 0.8, 1), (68, 15)),
                cube((1.5, 22, -11), (1, 0.8, 1), (68, 15)),
                cube((-3, 6.5, -21.5), (6, 7, 1.2), (68, 22)),
                cube((-9.5, 3, -22.5), (19, 3, 2.5), (76, 52)),
                cube((-10.5, 6, -7.5), (2, 20, 2), (114, 0)),
                cube((8.5, 6, -7.5), (2, 20, 2), (114, 0)),
                cube((-10, 16, -20), (0.8, 4, 0.8), (104, 0)),
                cube((9.2, 16, -20), (0.8, 4, 0.8), (104, 0)),
                cube((-11, 17, -20.8), (2, 3, 0.8), (108, 0)),
                cube((9, 17, -20.8), (2, 3, 0.8), (108, 0))
            ]),
            bone("wheel_fl", "truck_root", [-8.95, 3, -15],
                 [cube((-10.2, 0, -18), (2.5, 6, 6), (92, 24))]),
            bone("wheel_fr", "truck_root", [8.95, 3, -15],
                 [cube((7.7, 0, -18), (2.5, 6, 6), (92, 24))]),
            bone("wheel_rl1", "truck_root", [-8.7, 3, 10],
                 [cube((-10.2, 0, 7), (3, 6, 6), (92, 38))]),
            bone("wheel_rr1", "truck_root", [8.7, 3, 10],
                 [cube((7.2, 0, 7), (3, 6, 6), (92, 38))]),
            bone("wheel_rl2", "truck_root", [-8.7, 3, 18],
                 [cube((-10.2, 0, 15), (3, 6, 6), (92, 38))]),
            bone("wheel_rr2", "truck_root", [8.7, 3, 18],
                 [cube((7.2, 0, 15), (3, 6, 6), (92, 38))])
        ]
    }]
}
with open(os.path.join(GEO_DIR, "optimus_truck.geo.json"), "w") as f:
    json.dump(truck_geo, f, indent=2)

# ---------------------------------------------------------------------------
# 2c. ratchet_van.geo.json - dedicated G1 Nissan Cherry Vanette ambulance
# ---------------------------------------------------------------------------
van_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": "geometry.ratchet_van",
            "texture_width": 128,
            "texture_height": 128,
            "visible_bounds_width": 5.0,
            "visible_bounds_height": 2.5,
            "visible_bounds_offset": [0, 1.0, 0]
        },
        "bones": [
            bone("van_root", None, [0, 0, 0]),
            bone("chassis", "van_root", [0, 0, 0], [
                cube((-7.5, 2.5, -18), (15, 2.5, 36), (0, 0)),
                cube((-8.5, 2.5, -19.5), (17, 2.5, 2), (32, 98)),
                cube((-8.5, 2.5, 17.5), (17, 2.5, 2), (32, 104))
            ]),
            bone("van_body", "van_root", [0, 5, 0], [
                cube((-8, 5, -18), (16, 13, 36), (0, 40)),
                cube((-7.5, 11, -18.5), (15, 6, 1), (0, 90)),
                cube((-4, 6, -18.4), (8, 3.5, 0.8), (102, 6)),
                cube((-8.2, 11.5, -16), (0.5, 5, 7), (34, 90)),
                cube((7.7, 11.5, -16), (0.5, 5, 7), (34, 90)),
                cube((-7, 6, 17.8), (14, 11, 0.6), (0, 98)),
                cube((-8.8, 12, -16), (0.6, 4, 0.6), (102, 0)),
                cube((8.2, 12, -16), (0.6, 4, 0.6), (102, 0)),
                cube((-9.9, 13, -16.4), (1.5, 2.5, 0.6), (105, 0)),
                cube((8.4, 13, -16.4), (1.5, 2.5, 0.6), (105, 0))
            ]),
            bone("siren_lightbar", "van_body", [0, 18, -8], [
                cube((-5.5, 18, -9.5), (11, 1, 3), (72, 98)),
                cube((-5.2, 19, -9.2), (4, 2, 2.4), (62, 104)),
                cube((-1.2, 19, -9.2), (2.4, 2, 2.4), (76, 104)),
                cube((1.2, 19, -9.2), (4, 2, 2.4), (87, 104))
            ]),
            bone("wheel_fl", "van_root", [-8.1, 2.75, -10.2],
                 [cube((-9.2, 0, -13.6), (2.2, 5.5, 6.8), (102, 12))]),
            bone("wheel_fr", "van_root", [8.1, 2.75, -10.2],
                 [cube((7.0, 0, -13.6), (2.2, 5.5, 6.8), (102, 12))]),
            bone("wheel_rl", "van_root", [-8.1, 2.75, 12.0],
                 [cube((-9.2, 0, 8.6), (2.2, 5.5, 6.8), (102, 12))]),
            bone("wheel_rr", "van_root", [8.1, 2.75, 12.0],
                 [cube((7.0, 0, 8.6), (2.2, 5.5, 6.8), (102, 12))])
        ]
    }]
}
with open(os.path.join(GEO_DIR, "ratchet_van.geo.json"), "w") as f:
    json.dump(van_geo, f, indent=2)

# ---------------------------------------------------------------------------
# 2d. starscream_jet.geo.json - G1 F-15 Eagle fighter (128x128)
#     Proper F-15 proportions: wingspan X -24..+24 = 48px = 3.0 blocks,
#     tail fins up to Y = 28 = 1.75 blocks, ground at Y = 0, nose at -Z.
# ---------------------------------------------------------------------------
jet_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": "geometry.starscream_jet",
            "texture_width": 128,
            "texture_height": 128,
            "visible_bounds_width": 5.0,
            "visible_bounds_height": 2.5,
            "visible_bounds_offset": [0, 1.0, 0]
        },
        "bones": [
            bone("jet_root", None, [0, 0, 0]),
            bone("fuselage", "jet_root", [0, 10, 0], [
                cube((-6, 8, -12), (12, 6, 26), (0, 0)),
                cube((-9.5, 8, -14), (3.5, 6, 22), (0, 34)),
                cube((6, 8, -14), (3.5, 6, 22), (52, 34)),
                cube((-5, 9, -20), (10, 5, 8), (0, 64)),
                cube((-3.5, 9.5, -27), (7, 4, 7), (36, 64)),
                cube((-2, 10, -32), (4, 3, 5), (64, 64)),
                cube((-1, 10.5, -36), (2, 2, 4), (76, 26)),
                cube((-0.5, 11, -40), (1, 1, 4), (90, 118)),
                cube((-3, 13.5, -18), (6, 3.5, 13), (84, 0)),
                cube((-5, 9, 14), (4, 4, 4), (84, 18)),
                cube((1, 9, 14), (4, 4, 4), (102, 18)),
                cube((-4.2, 10, 18.2), (2.4, 2, 1.6), (118, 18)),
                cube((1.8, 10, 18.2), (2.4, 2, 1.6), (118, 24))
            ]),
            bone("wings", "fuselage", [0, 12, 0], [
                cube((-16, 12, -6), (10, 1.2, 20), (0, 78)),
                cube((6, 12, -6), (10, 1.2, 20), (0, 78)),
                cube((-20, 12, -2), (4, 1.2, 15), (60, 78)),
                cube((16, 12, -2), (4, 1.2, 15), (60, 78)),
                cube((-22.5, 12, 3), (2.5, 1.2, 10), (0, 100)),
                cube((20, 12, 3), (2.5, 1.2, 10), (0, 100)),
                cube((-24, 12, 8), (1.5, 1.2, 7), (26, 100)),
                cube((22.5, 12, 8), (1.5, 1.2, 7), (26, 100)),
                cube((-14, 10, -4), (1.8, 1.8, 12), (44, 100)),
                cube((12.2, 10, -4), (1.8, 1.8, 12), (44, 100)),
                cube((-18, 10.6, 0), (1.2, 1.2, 10), (74, 100)),
                cube((16.8, 10.6, 0), (1.2, 1.2, 10), (74, 100)),
                cube((-14, 11, 12), (8, 1, 7), (30, 112)),
                cube((6, 11, 12), (8, 1, 7), (30, 112))
            ]),
            bone("tail_fins", "fuselage", [0, 14, 9.5], [
                cube((-6.5, 14, 5), (1.2, 13, 9), (104, 64),
                     rotation=(0, 0, -8), pivot=(-6, 14, 9.5)),
                cube((-7.4, 16, 6), (1.2, 9, 7), (104, 87),
                     rotation=(0, 0, -8), pivot=(-6, 14, 9.5)),
                cube((-8.2, 18, 7), (1.2, 5, 5), (98, 106),
                     rotation=(0, 0, -8), pivot=(-6, 14, 9.5)),
                cube((5.3, 14, 5), (1.2, 13, 9), (104, 64),
                     rotation=(0, 0, 8), pivot=(6, 14, 9.5)),
                cube((6.2, 16, 6), (1.2, 9, 7), (104, 87),
                     rotation=(0, 0, 8), pivot=(6, 14, 9.5)),
                cube((7.0, 18, 7), (1.2, 5, 5), (98, 106),
                     rotation=(0, 0, 8), pivot=(6, 14, 9.5))
            ]),
            bone("landing_gear", "fuselage", [0, 8, 0], [
                cube((-1, 0, -16), (2, 8, 2), (0, 118)),
                cube((-6.5, 0, 6), (2, 8, 2), (9, 118)),
                cube((4.5, 0, 6), (2, 8, 2), (18, 118))
            ])
        ]
    }]
}
with open(os.path.join(GEO_DIR, "starscream_jet.geo.json"), "w") as f:
    json.dump(jet_geo, f, indent=2)

HIDE = [0.001, 0.001, 0.001]
SHOW = [1.0, 1.0, 1.0]
TRUCK_SCALE = [0.72, 0.83, 0.72]
LEG_STRETCH = [1.0, 1.46, 1.0]
WHEEL_COMP = [1.0, 0.685, 1.0]
TAPE_SCALE = [1.75, 1.62, 3.5]
TAPE_DROP = [0, -24.9, 0]
TAPE_BODY = [1.0, 0.72, 1.0]
JET_SCALE = [0.5, 0.5, 0.5]
JET_DROP = [0, 1, 0]

anims = {
    "format_version": "1.8.0",
    "animations": {
        "robot_idle": {
            "loop": True,
            "animation_length": 3.0,
            "bones": {
                "head": {"position": [0, 0, 0], "scale": SHOW},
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
                "head": {"position": [0, 0, 0], "scale": SHOW},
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
        "robot_punch_right": {
            "loop": False,
            "animation_length": 0.45,
            "bones": {
                "body": {"rotation": kfs([(0.0, [0, 0, 0]), (0.12, [0, -12, 0]), (0.28, [0, 14, 0]), (0.45, [0, 0, 0])])},
                "right_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.12, [30, 0, 18]), (0.28, [-95, 8, 0]), (0.45, [0, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.12, [0, 0, 1]), (0.28, [0, 0, -2.5]), (0.45, [0, 0, 0])])
                }
            }
        },
        "robot_punch_left": {
            "loop": False,
            "animation_length": 0.45,
            "bones": {
                "body": {"rotation": kfs([(0.0, [0, 0, 0]), (0.12, [0, 12, 0]), (0.28, [0, -14, 0]), (0.45, [0, 0, 0])])},
                "left_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.12, [30, 0, -18]), (0.28, [-95, -8, 0]), (0.45, [0, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.12, [0, 0, 1]), (0.28, [0, 0, -2.5]), (0.45, [0, 0, 0])])
                }
            }
        },
        "robot_melee_idle": {
            "loop": True,
            "animation_length": 2.0,
            "bones": {
                "body": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (1.0, [2, 0, 1.5]), (2.0, [0, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (1.0, [0, 0.2, 0]), (2.0, [0, 0, 0])])
                },
                "right_arm": {"rotation": kfs([(0.0, [-70, 0, 12]), (1.0, [-64, 0, 15]), (2.0, [-70, 0, 12])])},
                "left_arm": {"rotation": kfs([(0.0, [-70, 0, -12]), (1.0, [-64, 0, -15]), (2.0, [-70, 0, -12])])}
            }
        },
        "robot_melee_walk": {
            "loop": True,
            "animation_length": 1.0,
            "bones": {
                "body": {"position": kfs([(0.0, [0, 0, 0]), (0.25, [0, -0.4, 0]), (0.5, [0, 0, 0]),
                                          (0.75, [0, -0.4, 0]), (1.0, [0, 0, 0])])},
                "right_leg": {"rotation": kfs([(0.0, [32, 0, 0]), (0.5, [-32, 0, 0]), (1.0, [32, 0, 0])])},
                "left_leg": {"rotation": kfs([(0.0, [-32, 0, 0]), (0.5, [32, 0, 0]), (1.0, [-32, 0, 0])])},
                "right_arm": {"rotation": kfs([(0.0, [-78, 0, 12]), (0.5, [-56, 0, 12]), (1.0, [-78, 0, 12])])},
                "left_arm": {"rotation": kfs([(0.0, [-56, 0, -12]), (0.5, [-78, 0, -12]), (1.0, [-56, 0, -12])])}
            }
        },
        "robot_ranged_idle": {
            "loop": True,
            "animation_length": 2.0,
            "bones": {
                "body": {"rotation": kfs([(0.0, [0, -6, 0]), (1.0, [1, -6, 0]), (2.0, [0, -6, 0])])},
                "right_arm": {"rotation": kfs([(0.0, [-90, 0, 0]), (1.0, [-86, 0, 0]), (2.0, [-90, 0, 0])])},
                "left_arm": {"rotation": kfs([(0.0, [-72, 0, -22]), (1.0, [-66, 0, -25]), (2.0, [-72, 0, -22])])}
            }
        },
        "robot_ranged_walk": {
            "loop": True,
            "animation_length": 1.0,
            "bones": {
                "body": {"position": kfs([(0.0, [0, 0, 0]), (0.25, [0, -0.4, 0]), (0.5, [0, 0, 0]),
                                          (0.75, [0, -0.4, 0]), (1.0, [0, 0, 0])]),
                         "rotation": [0, -6, 0]},
                "right_leg": {"rotation": kfs([(0.0, [32, 0, 0]), (0.5, [-32, 0, 0]), (1.0, [32, 0, 0])])},
                "left_leg": {"rotation": kfs([(0.0, [-32, 0, 0]), (0.5, [32, 0, 0]), (1.0, [-32, 0, 0])])},
                "right_arm": {"rotation": [-90, 0, 0]},
                "left_arm": {"rotation": kfs([(0.0, [-72, 0, -22]), (0.5, [-64, 0, -25]), (1.0, [-72, 0, -22])])}
            }
        },
        "optimus_to_vehicle": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.2,
            "bones": {
                "root": {
                    "position": kfs([(0.0, [0, 0, 0]), (0.35, [0, -2.5, 0]), (1.0, [0, -7.9, 0]), (1.2, [0, -7.9, 0])]),
                    "scale": kfs([(0.0, SHOW), (0.55, SHOW), (1.0, TRUCK_SCALE), (1.2, TRUCK_SCALE)])
                },
                "head": {
                    "position": kfs([(0.0, [0, 0, 0]), (0.4, [0, -9, 0])]),
                    "scale": kfs([(0.0, SHOW), (0.35, SHOW), (0.5, HIDE), (1.2, HIDE)])
                },
                "optimus_helmet_ears": {
                    "scale": kfs([(0.0, SHOW), (0.35, SHOW), (0.5, HIDE), (1.2, HIDE)])
                },
                "right_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.3, [0, 0, 18]), (1.0, [90, 0, 0]), (1.2, [90, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.3, [-1.5, 0, 0]), (1.0, [2.0, -2.0, 2.5]), (1.2, [2.0, -2.0, 2.5])])
                },
                "left_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.3, [0, 0, -18]), (1.0, [90, 0, 0]), (1.2, [90, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.3, [1.5, 0, 0]), (1.0, [-2.0, -2.0, 2.5]), (1.2, [-2.0, -2.0, 2.5])])
                },
                "wheel_fl": {
                    "scale": kfs([(0.0, HIDE), (0.7, HIDE), (1.1, SHOW), (1.2, SHOW)])
                },
                "wheel_fr": {
                    "scale": kfs([(0.0, HIDE), (0.7, HIDE), (1.1, SHOW), (1.2, SHOW)])
                },
                "wheel_rl1": {
                    "scale": kfs([(0.0, SHOW), (0.55, SHOW), (1.0, WHEEL_COMP), (1.2, WHEEL_COMP)])
                },
                "wheel_rl2": {
                    "scale": kfs([(0.0, SHOW), (0.55, SHOW), (1.0, WHEEL_COMP), (1.2, WHEEL_COMP)])
                },
                "wheel_rr1": {
                    "scale": kfs([(0.0, SHOW), (0.55, SHOW), (1.0, WHEEL_COMP), (1.2, WHEEL_COMP)])
                },
                "wheel_rr2": {
                    "scale": kfs([(0.0, SHOW), (0.55, SHOW), (1.0, WHEEL_COMP), (1.2, WHEEL_COMP)])
                },
                "right_leg": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.4, [20, 0, 0]), (1.0, [90, 0, 0]), (1.2, [90, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (1.0, [-0.1, 0, 0]), (1.2, [-0.1, 0, 0])]),
                    "scale": kfs([(0.0, SHOW), (0.55, SHOW), (1.0, LEG_STRETCH), (1.2, LEG_STRETCH)])
                },
                "left_leg": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.4, [20, 0, 0]), (1.0, [90, 0, 0]), (1.2, [90, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (1.0, [0.1, 0, 0]), (1.2, [0.1, 0, 0])]),
                    "scale": kfs([(0.0, SHOW), (0.55, SHOW), (1.0, LEG_STRETCH), (1.2, LEG_STRETCH)])
                }
            }
        },
        "optimus_to_robot": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.2,
            "bones": {
                "root": {
                    "position": kfs([(0.0, [0, -7.9, 0]), (0.2, [0, -7.9, 0]), (0.85, [0, -2.5, 0]), (1.2, [0, 0, 0])]),
                    "scale": kfs([(0.0, TRUCK_SCALE), (0.2, TRUCK_SCALE), (0.7, SHOW), (1.2, SHOW)])
                },
                "head": {
                    "position": kfs([(0.0, [0, -9, 0]), (0.8, [0, 0, 0])]),
                    "scale": kfs([(0.0, HIDE), (0.7, HIDE), (0.85, SHOW), (1.2, SHOW)])
                },
                "optimus_helmet_ears": {
                    "scale": kfs([(0.0, HIDE), (0.7, HIDE), (0.85, SHOW), (1.2, SHOW)])
                },
                "right_arm": {
                    "rotation": kfs([(0.0, [90, 0, 0]), (0.2, [90, 0, 0]), (0.9, [0, 0, 18]), (1.2, [0, 0, 0])]),
                    "position": kfs([(0.0, [2.0, -2.0, 2.5]), (0.2, [2.0, -2.0, 2.5]), (0.9, [-1.5, 0, 0]), (1.2, [0, 0, 0])])
                },
                "left_arm": {
                    "rotation": kfs([(0.0, [90, 0, 0]), (0.2, [90, 0, 0]), (0.9, [0, 0, -18]), (1.2, [0, 0, 0])]),
                    "position": kfs([(0.0, [-2.0, -2.0, 2.5]), (0.2, [-2.0, -2.0, 2.5]), (0.9, [1.5, 0, 0]), (1.2, [0, 0, 0])])
                },
                "wheel_fl": {
                    "scale": kfs([(0.0, SHOW), (0.2, SHOW), (0.6, HIDE), (1.2, HIDE)])
                },
                "wheel_fr": {
                    "scale": kfs([(0.0, SHOW), (0.2, SHOW), (0.6, HIDE), (1.2, HIDE)])
                },
                "wheel_rl1": {
                    "scale": kfs([(0.0, WHEEL_COMP), (0.2, WHEEL_COMP), (0.6, SHOW), (1.2, SHOW)])
                },
                "wheel_rl2": {
                    "scale": kfs([(0.0, WHEEL_COMP), (0.2, WHEEL_COMP), (0.6, SHOW), (1.2, SHOW)])
                },
                "wheel_rr1": {
                    "scale": kfs([(0.0, WHEEL_COMP), (0.2, WHEEL_COMP), (0.6, SHOW), (1.2, SHOW)])
                },
                "wheel_rr2": {
                    "scale": kfs([(0.0, WHEEL_COMP), (0.2, WHEEL_COMP), (0.6, SHOW), (1.2, SHOW)])
                },
                "right_leg": {
                    "rotation": kfs([(0.0, [90, 0, 0]), (0.2, [90, 0, 0]), (0.85, [20, 0, 0]), (1.2, [0, 0, 0])]),
                    "position": kfs([(0.0, [-0.1, 0, 0]), (0.2, [-0.1, 0, 0]), (1.2, [0, 0, 0])]),
                    "scale": kfs([(0.0, LEG_STRETCH), (0.2, LEG_STRETCH), (0.7, SHOW), (1.2, SHOW)])
                },
                "left_leg": {
                    "rotation": kfs([(0.0, [90, 0, 0]), (0.2, [90, 0, 0]), (0.85, [20, 0, 0]), (1.2, [0, 0, 0])]),
                    "position": kfs([(0.0, [0.1, 0, 0]), (0.2, [0.1, 0, 0]), (1.2, [0, 0, 0])]),
                    "scale": kfs([(0.0, LEG_STRETCH), (0.2, LEG_STRETCH), (0.7, SHOW), (1.2, SHOW)])
                }
            }
        },
        "optimus_drive": {
            "loop": True,
            "animation_length": 0.5,
            "bones": {
                "root": {
                    "position": kfs([(0.0, [0, -7.9, 0]), (0.25, [0, -7.65, 0]), (0.5, [0, -7.9, 0])]),
                    "scale": TRUCK_SCALE
                },
                "head": {"position": [0, -9, 0], "scale": HIDE},
                "optimus_helmet_ears": {"scale": HIDE},
                "right_arm": {"rotation": [90, 0, 0], "position": [2.0, -2.0, 2.5]},
                "left_arm": {"rotation": [90, 0, 0], "position": [-2.0, -2.0, 2.5]},
                "wheel_fl": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])])},
                "wheel_fr": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])])},
                "wheel_rl1": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])]), "scale": WHEEL_COMP},
                "wheel_rl2": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])]), "scale": WHEEL_COMP},
                "wheel_rr1": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])]), "scale": WHEEL_COMP},
                "wheel_rr2": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])]), "scale": WHEEL_COMP},
                "right_leg": {"rotation": [90, 0, 0], "position": [-0.1, 0, 0], "scale": LEG_STRETCH},
                "left_leg": {"rotation": [90, 0, 0], "position": [0.1, 0, 0], "scale": LEG_STRETCH}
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
        "soundwave_to_vehicle": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.0,
            "bones": {
                "root": {
                    "position": kfs([(0.0, [0, 0, 0]), (0.25, [0, -6, 0]), (0.55, [0, -12, 0]),
                                     (0.8, [0, -19, 0]), (1.0, TAPE_DROP)]),
                    "scale": kfs([(0.0, SHOW), (0.55, SHOW), (0.8, [1.2, 1.1, 2.2]), (1.0, TAPE_SCALE)])
                },
                "body": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.3, [12, 0, 0]), (0.55, [6, 0, 0]), (1.0, [0, 0, 0])]),
                    "scale": kfs([(0.0, SHOW), (0.3, SHOW), (0.6, TAPE_BODY), (1.0, TAPE_BODY)])
                },
                "head": {
                    "position": kfs([(0.0, [0, 0, 0]), (0.3, [0, -3, 0]), (0.6, [0, 18, 0])]),
                    "scale": kfs([(0.0, SHOW), (0.4, SHOW), (0.6, HIDE), (1.0, HIDE)])
                },
                "right_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.25, [0, 0, 25]), (0.55, [-100, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.25, [-0.5, 0, 0]), (0.6, [0, 18, 0]), (1.0, [0, 18, 0])]),
                    "scale": kfs([(0.0, SHOW), (0.35, SHOW), (0.6, HIDE), (1.0, HIDE)])
                },
                "left_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.25, [0, 0, -25]), (0.55, [-100, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.25, [0.5, 0, 0]), (0.6, [0, 18, 0]), (1.0, [0, 18, 0])]),
                    "scale": kfs([(0.0, SHOW), (0.35, SHOW), (0.6, HIDE), (1.0, HIDE)])
                },
                "right_leg": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.3, [-45, 0, 0]), (0.55, [-100, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.3, [-0.1, 0, 0]), (0.6, [0, 18, 0]), (1.0, [0, 18, 0])]),
                    "scale": kfs([(0.0, SHOW), (0.4, SHOW), (0.6, HIDE), (1.0, HIDE)])
                },
                "left_leg": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.3, [-45, 0, 0]), (0.55, [-100, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.3, [0.1, 0, 0]), (0.6, [0, 18, 0]), (1.0, [0, 18, 0])]),
                    "scale": kfs([(0.0, SHOW), (0.4, SHOW), (0.6, HIDE), (1.0, HIDE)])
                },
                "shoulder_cannon": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.4, [90, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.4, [0, -2, 2]), (0.6, [0, 18, 0])]),
                    "scale": kfs([(0.0, SHOW), (0.45, SHOW), (0.6, HIDE), (1.0, HIDE)])
                }
            }
        },
        "soundwave_to_robot": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.0,
            "bones": {
                "root": {
                    "position": kfs([(0.0, TAPE_DROP), (0.2, [0, -19, 0]), (0.45, [0, -12, 0]),
                                     (0.75, [0, -6, 0]), (1.0, [0, 0, 0])]),
                    "scale": kfs([(0.0, TAPE_SCALE), (0.2, [1.2, 1.1, 2.2]), (0.45, SHOW), (1.0, SHOW)])
                },
                "body": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.45, [6, 0, 0]), (0.7, [12, 0, 0]), (1.0, [0, 0, 0])]),
                    "scale": kfs([(0.0, TAPE_BODY), (0.3, TAPE_BODY), (0.55, SHOW), (1.0, SHOW)])
                },
                "head": {
                    "position": kfs([(0.0, [0, 18, 0]), (0.5, [0, -3, 0]), (0.65, [0, 0, 0])]),
                    "scale": kfs([(0.0, HIDE), (0.45, HIDE), (0.6, SHOW), (1.0, SHOW)])
                },
                "right_arm": {
                    "rotation": kfs([(0.0, [-180, 0, 0]), (0.2, [-180, 0, 0]), (0.45, [-100, 0, 0]), (0.75, [0, 0, 25]), (1.0, [0, 0, 0])]),
                    "position": kfs([(0.0, [0, 18, 0]), (0.2, [0, 18, 0]), (0.75, [-0.5, 0, 0]), (1.0, [0, 0, 0])]),
                    "scale": kfs([(0.0, HIDE), (0.2, HIDE), (0.45, SHOW), (1.0, SHOW)])
                },
                "left_arm": {
                    "rotation": kfs([(0.0, [-180, 0, 0]), (0.2, [-180, 0, 0]), (0.45, [-100, 0, 0]), (0.75, [0, 0, -25]), (1.0, [0, 0, 0])]),
                    "position": kfs([(0.0, [0, 18, 0]), (0.2, [0, 18, 0]), (0.75, [0.5, 0, 0]), (1.0, [0, 0, 0])]),
                    "scale": kfs([(0.0, HIDE), (0.2, HIDE), (0.45, SHOW), (1.0, SHOW)])
                },
                "right_leg": {
                    "rotation": kfs([(0.0, [-180, 0, 0]), (0.2, [-180, 0, 0]), (0.45, [-100, 0, 0]),
                                     (0.75, [-45, 0, 0]), (1.0, [0, 0, 0])]),
                    "position": kfs([(0.0, [0, 18, 0]), (0.2, [0, 18, 0]), (0.75, [-0.1, 0, 0]), (1.0, [0, 0, 0])]),
                    "scale": kfs([(0.0, HIDE), (0.2, HIDE), (0.45, SHOW), (1.0, SHOW)])
                },
                "left_leg": {
                    "rotation": kfs([(0.0, [-180, 0, 0]), (0.2, [-180, 0, 0]), (0.45, [-100, 0, 0]),
                                     (0.75, [-45, 0, 0]), (1.0, [0, 0, 0])]),
                    "position": kfs([(0.0, [0, 18, 0]), (0.2, [0, 18, 0]), (0.75, [0.1, 0, 0]), (1.0, [0, 0, 0])]),
                    "scale": kfs([(0.0, HIDE), (0.2, HIDE), (0.45, SHOW), (1.0, SHOW)])
                },
                "shoulder_cannon": {
                    "rotation": kfs([(0.0, [90, 0, 0]), (0.6, [0, 0, 0])]),
                    "position": kfs([(0.0, [0, 18, 0]), (0.6, [0, 0, 0])]),
                    "scale": kfs([(0.0, HIDE), (0.4, HIDE), (0.55, SHOW), (1.0, SHOW)])
                }
            }
        },
        "soundwave_tape_idle": {
            "loop": True,
            "animation_length": 1.0,
            "bones": {
                "root": {"position": TAPE_DROP, "scale": TAPE_SCALE},
                "body": {"scale": TAPE_BODY},
                "head": {"position": [0, 18, 0], "scale": HIDE},
                "right_arm": {"rotation": [-180, 0, 0], "position": [0, 18, 0], "scale": HIDE},
                "left_arm": {"rotation": [-180, 0, 0], "position": [0, 18, 0], "scale": HIDE},
                "right_leg": {"rotation": [-180, 0, 0], "position": [0, 18, 0], "scale": HIDE},
                "left_leg": {"rotation": [-180, 0, 0], "position": [0, 18, 0], "scale": HIDE},
                "shoulder_cannon": {"position": [0, 18, 0], "scale": HIDE}
            }
        },
        "soundwave_eject_cassette": {
            "loop": False,
            "animation_length": 0.9,
            "bones": {
                "left_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.25, [-75, -35, 0]), (0.55, [-75, -35, 0]), (0.9, [0, 0, 0])])
                },
                "body": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.35, [-12, 0, 0]), (0.7, [-12, 0, 0]), (0.9, [0, 0, 0])])
                }
            }
        },
        "soundwave_shoot": {
            "loop": False,
            "animation_length": 0.4,
            "bones": {
                "right_arm": {
                    "rotation": kfs([(0.0, [-90, 0, 0]), (0.15, [-102, 0, 0]), (0.4, [-90, 0, 0])])
                },
                "shoulder_cannon": {
                    "position": kfs([(0.0, [0, 0, 0]), (0.1, [0, 0, 1.5]), (0.4, [0, 0, 0])])
                }
            }
        },
        "starscream_to_vehicle": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.2,
            "bones": {
                "root": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.3, [30, 0, 0]), (0.9, [90, 0, 0]), (1.2, [90, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.3, [0, 1, 0]), (0.9, [0, 1, 0]), (1.2, [0, 1, 0])]),
                    "scale": kfs([(0.0, SHOW), (0.55, SHOW), (0.85, [0.75, 0.75, 0.75]),
                                  (1.0, JET_SCALE), (1.2, JET_SCALE)])
                },
                "head": {
                    "position": kfs([(0.0, [0, 0, 0]), (0.35, [0, -9, 0])]),
                    "scale": kfs([(0.0, SHOW), (0.4, SHOW), (0.55, HIDE), (1.2, HIDE)])
                },
                "right_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.8, [0, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.8, [1.0, 0, 0])])
                },
                "left_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.8, [0, 0, 0])]),
                    "position": kfs([(0.0, [0, 0, 0]), (0.8, [-1.0, 0, 0])])
                }
            }
        },
        "starscream_to_robot": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.2,
            "bones": {
                "root": {
                    "rotation": kfs([(0.0, [90, 0, 0]), (0.3, [90, 0, 0]), (0.9, [30, 0, 0]), (1.2, [0, 0, 0])]),
                    "position": kfs([(0.0, JET_DROP), (0.3, [0, 1, 0]), (0.9, [0, 0.5, 0]), (1.2, [0, 0, 0])]),
                    "scale": kfs([(0.0, JET_SCALE), (0.35, JET_SCALE), (0.65, [0.75, 0.75, 0.75]), (0.9, SHOW), (1.2, SHOW)])
                },
                "head": {
                    "position": kfs([(0.0, [0, -9, 0]), (0.9, [0, 0, 0])]),
                    "scale": kfs([(0.0, HIDE), (0.65, HIDE), (0.8, SHOW), (1.2, SHOW)])
                },
                "right_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.4, [0, 0, 0]), (1.0, [0, 0, 0])]),
                    "position": kfs([(0.0, [1.0, 0, 0]), (0.4, [1.0, 0, 0]), (1.0, [0, 0, 0])])
                },
                "left_arm": {
                    "rotation": kfs([(0.0, [0, 0, 0]), (0.4, [0, 0, 0]), (1.0, [0, 0, 0])]),
                    "position": kfs([(0.0, [-1.0, 0, 0]), (0.4, [-1.0, 0, 0]), (1.0, [0, 0, 0])])
                }
            }
        },
        "starscream_fly": {
            "loop": True,
            "animation_length": 1.0,
            "bones": {
                "root": {
                    "rotation": [90, 0, 0],
                    "position": kfs([(0.0, JET_DROP), (0.5, [0, 1.3, 0]), (1.0, JET_DROP)]),
                    "scale": JET_SCALE
                },
                "head": {"position": [0, -9, 0], "scale": HIDE},
                "right_arm": {"rotation": [0, 0, 0], "position": [1.0, 0, 0]},
                "left_arm": {"rotation": [0, 0, 0], "position": [-1.0, 0, 0]},
                "seeker_wings": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [0, 0, -3]), (1.0, [0, 0, 0])])},
                "body": {"position": kfs([(0.0, [0, 0, 0]), (0.5, [0, 0.3, 0]), (1.0, [0, 0, 0])])}
            }
        }
    }
}
# ---------------------------------------------------------------------------
# 3b. optimus_truck.animation.json / ratchet_van.animation.json
#     (also merged into player_transformer.animation.json - GeckoLib binds a
#      single animation file per model, the controller plays these clips)
# ---------------------------------------------------------------------------
truck_anims = {
    "format_version": "1.8.0",
    "animations": {
        "truck_idle": {
            "loop": True,
            "animation_length": 0.4,
            "bones": {
                "cab": {"position": kfs([(0.0, [0, 0, 0]), (0.2, [0, 0.15, 0]), (0.4, [0, 0, 0])])}
            }
        },
        "truck_drive": {
            "loop": True,
            "animation_length": 0.5,
            "bones": {
                "cab": {"position": kfs([(0.0, [0, 0, 0]), (0.25, [0, 0.12, 0]), (0.5, [0, 0, 0])])},
                "wheel_fl": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])])},
                "wheel_fr": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])])},
                "wheel_rl1": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])])},
                "wheel_rr1": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])])},
                "wheel_rl2": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])])},
                "wheel_rr2": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])])}
            }
        },
        "truck_appear": {
            "loop": False,
            "animation_length": 0.4,
            "bones": {
                "truck_root": {"scale": kfs([(0.0, [0.6, 0.6, 0.6]), (0.4, [1.0, 1.0, 1.0])])}
            }
        }
    }
}
van_anims = {
    "format_version": "1.8.0",
    "animations": {
        "van_idle": {
            "loop": True,
            "animation_length": 0.4,
            "bones": {
                "van_body": {"position": kfs([(0.0, [0, 0, 0]), (0.2, [0, 0.12, 0]), (0.4, [0, 0, 0])])}
            }
        },
        "van_drive": {
            "loop": True,
            "animation_length": 0.5,
            "bones": {
                "van_body": {"position": kfs([(0.0, [0, 0, 0]), (0.25, [0, 0.1, 0]), (0.5, [0, 0, 0])])},
                "wheel_fl": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])])},
                "wheel_fr": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])])},
                "wheel_rl": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])])},
                "wheel_rr": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [-360, 0, 0])])}
            }
        },
        "van_appear": {
            "loop": False,
            "animation_length": 0.4,
            "bones": {
                "van_root": {"scale": kfs([(0.0, [0.6, 0.6, 0.6]), (0.4, [1.0, 1.0, 1.0])])}
            }
        }
    }
}
jet_anims = {
    "format_version": "1.8.0",
    "animations": {
        "jet_ground_idle": {
            "loop": True,
            "animation_length": 0.4,
            "bones": {
                "fuselage": {"position": kfs([(0.0, [0, 0, 0]), (0.2, [0, 0.15, 0]), (0.4, [0, 0, 0])])}
            }
        },
        "jet_fly": {
            "loop": True,
            "animation_length": 1.0,
            "bones": {
                "fuselage": {"position": kfs([(0.0, [0, 0, 0]), (0.5, [0, 0.4, 0]), (1.0, [0, 0, 0])])},
                "wings": {"rotation": kfs([(0.0, [0, 0, 0]), (0.5, [0, 0, -1.5]), (1.0, [0, 0, 0])])}
            }
        },
        "jet_appear": {
            "loop": False,
            "animation_length": 0.4,
            "bones": {
                "jet_root": {"scale": kfs([(0.0, [0.6, 0.6, 0.6]), (0.4, [1.0, 1.0, 1.0])])}
            }
        }
    }
}
with open(os.path.join(ANIM_DIR, "optimus_truck.animation.json"), "w") as f:
    json.dump(truck_anims, f, indent=2)
with open(os.path.join(ANIM_DIR, "ratchet_van.animation.json"), "w") as f:
    json.dump(van_anims, f, indent=2)
with open(os.path.join(ANIM_DIR, "starscream_jet.animation.json"), "w") as f:
    json.dump(jet_anims, f, indent=2)
anims["animations"].update(truck_anims["animations"])
anims["animations"].update(van_anims["animations"])
anims["animations"].update(jet_anims["animations"])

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
SOUNDWAVE_SKIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "soundwave_skin.png")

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
make_skin(os.path.join(TEX_DIR, "soundwave.png"), SOUNDWAVE_SKIN)

# Starscream - user skin from planetminecraft (64x64 base + overlay)
STARSCREAM_SKIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "starscream_skin.png")
make_skin(os.path.join(TEX_DIR, "starscream.png"), STARSCREAM_SKIN)

# --- alt_parts.png (64x64) --------------------------------------------------
SILVER = (204, 204, 204)
SRED = (190, 40, 44)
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


img = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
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
# seeker robot wings (68,0)/(76,0)/(84,0)/(92,0) stepped delta plates, tail (100,0)/(110,0)
paint_part(draw, 68, 0, 3, 15, 1.0, {"all": SGREY_W})
paint_part(draw, 76, 0, 3, 12, 1.0, {"all": SGREY_W})
paint_part(draw, 84, 0, 3, 8, 1.0, {"all": SGREY_W})
paint_part(draw, 92, 0, 2.5, 4.5, 1.0, {"all": SGREY_W})
draw.rectangle([71, 2, 74, 5], fill=SRED)
draw.rectangle([71, 6, 74, 8], fill=(250, 250, 252))
draw.rectangle([79, 2, 82, 5], fill=SRED)
draw.rectangle([79, 6, 82, 8], fill=(250, 250, 252))
draw.rectangle([87, 2, 90, 5], fill=SRED)
draw.rectangle([94, 2, 96, 4], fill=(250, 250, 252))
paint_part(draw, 100, 0, 3.5, 6, 0.8, {"all": SGREY_W})
paint_part(draw, 110, 0, 2, 3.5, 0.8, {"all": SGREY_W})
draw.rectangle([103, 2, 106, 5], fill=SRED)
draw.rectangle([112, 1, 114, 3], fill=SRED)
# soundwave shoulder cannon (44,60) 3x5x8 - silver box with blue stripe, barrel (44,74)
paint_part(draw, 44, 60, 3, 5, 8, {"all": SILVER})
scx, scy, _, _ = face_of(44, 60, 3, 5, 8, "front")
draw.rectangle([scx, scy + 1, scx + 2, scy + 2], fill=(72, 88, 150))
draw.rectangle([scx, scy + 4, scx + 2, scy + 4], fill=(52, 60, 76))
paint_part(draw, 44, 74, 1.6, 1.8, 4, {"all": (72, 88, 150)})
sbx2, sby2, _, _ = face_of(44, 74, 1.6, 1.8, 4, "front")
draw.rectangle([sbx2, sby2, sbx2 + 1, sby2], fill=SILVER)
# soundwave blaster (49,38) 1.5x2x6 - blue-silver battery blaster
paint_part(draw, 49, 38, 1.5, 2, 6, {"all": (72, 88, 150)})
sbx, sby, _, _ = face_of(49, 38, 1.5, 2, 6, "front")
draw.rectangle([sbx, sby, sbx + 1, sby], fill=SILVER)

# optimus helmet ears (56,28) 1x6x2 shared - blue antennae
paint_part(draw, 56, 28, 1, 6, 2, {"all": (52, 90, 176)})
# optimus helmet crest (66,44) 2x2x8.4 - blue ridge with silver stripe
paint_part(draw, 66, 44, 2, 2, 8.4, {"all": (52, 90, 176)})
crx, cry, _, _ = face_of(66, 44, 2, 2, 8.4, "front")
draw.rectangle([crx, cry, crx + 1, cry + 1], fill=(210, 218, 232))
# optimus shoulder pipes (96,36) 1.2x9x1.5 - polished chrome
paint_part(draw, 96, 36, 1.2, 9, 1.5, {"all": SILVER})
# optimus leg wheels (76,52) 1.4x5x5 shared - tire with chrome hub on side faces
paint_part(draw, 76, 52, 1.4, 5, 5, {"all": TIRE})
for fx, fy in [(76, 57), (82, 57)]:
    draw.rectangle([fx + 1, fy + 1, fx + 3, fy + 3], fill=HUB, outline=ALT_DARK)
    draw.point((fx + 2, fy + 2), fill=ALT_DARK)
# optimus front wheels (100,50) 1.5x5x5 shared - tire with chrome hub
paint_part(draw, 100, 50, 1.5, 5, 5, {"all": TIRE})
for fx, fy in [(100, 55), (107, 55)]:
    draw.rectangle([fx + 1, fy + 1, fx + 3, fy + 3], fill=HUB, outline=ALT_DARK)
    draw.point((fx + 2, fy + 2), fill=ALT_DARK)
img.save(os.path.join(TEX_DIR, "alt_parts.png"))

# --- optimus_truck.png (128x128) ---------------------------------------------
TRUCK_RED = (200, 29, 37)
TRUCK_RED_DARK = (150, 18, 24)
TRUCK_SILVER = (229, 233, 240)
TRUCK_BLUE_METAL = (30, 58, 138)
GLASS_TOP = (94, 129, 172)
GLASS_BOT = (136, 192, 208)
CHROME_DARK = (76, 86, 106)
HEADLIGHT = (255, 236, 150)

timg = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
tdraw = ImageDraw.Draw(timg)


def truck_chrome(x, y, w, h, outline=CHROME_DARK):
    for yy in range(y, y + h):
        t = (yy - y) / max(1, h - 1)
        c = int(CHROME[0] + (CHROME_HI[0] - CHROME[0]) * (0.5 - abs(t - 0.5)) * 2)
        tdraw.line([(x, yy), (x + w - 1, yy)], fill=(c, c + 6, c + 17))
    tdraw.rectangle([x, y, x + w - 1, y + h - 1], outline=outline, width=1)


def truck_metal(x, y, w, h, base, dark):
    for yy in range(y, y + h):
        t = (yy - y) / max(1, h - 1)
        f = 1.0 - 0.25 * t
        col = tuple(min(255, int(ch * f)) for ch in base)
        tdraw.line([(x, yy), (x + w - 1, yy)], fill=col)
    tdraw.rectangle([x, y, x + w - 1, y + h - 1], outline=dark, width=1)


def truck_glass(x, y, w, h):
    for yy in range(y, y + h):
        t = (yy - y) / max(1, h - 1)
        col = tuple(int(GLASS_TOP[i] + (GLASS_BOT[i] - GLASS_TOP[i]) * t) for i in range(3))
        tdraw.line([(x, yy), (x + w - 1, yy)], fill=col)
    for s in range(-h, w, 7):
        for k in range(h):
            px, py = x + s + k, y + k
            if x <= px < x + w and y <= py < y + h:
                tdraw.point((px, py), fill=(240, 248, 252))
    tdraw.rectangle([x, y, x + w - 1, y + h - 1], outline=(40, 50, 70), width=1)


def truck_wheel(u, v, w, h, d):
    fx, fy = int(u + d), int(v + d)
    w, h, d = int(w + 0.5), int(h + 0.5), int(d + 0.5)
    for yy in range(fy, fy + h):
        tread = (46, 52, 64) if (yy - fy) % 2 == 0 else (24, 24, 27)
        tdraw.line([(fx, yy), (fx + w - 1, yy)], fill=tread)
        tdraw.line([(fx + w + d, yy), (fx + 2 * w + d - 1, yy)], fill=tread)
    tdraw.rectangle([fx, fy, fx + w - 1, fy + h - 1], outline=(12, 12, 16), width=1)
    tdraw.rectangle([fx + w + d, fy, fx + 2 * w + d - 1, fy + h - 1], outline=(12, 12, 16), width=1)
    for side in (0, 1):
        sx = fx + (w + d) * side
        hx, hy = sx + w // 2 - 2, fy + h // 2 - 2
        tdraw.rectangle([hx, hy, hx + 3, hy + 3], fill=HUB, outline=ALT_DARK, width=1)
        tdraw.rectangle([hx + 1, hy + 1, hx + 1, hy + 1], fill=ALT_DARK)
        tdraw.rectangle([hx + 2, hy + 2, hx + 2, hy + 2], fill=ALT_DARK)
    for rx, ry, rw, rh in [(u + d, v, w, d), (u + d + w, v, w, d), (u, v + d, d, h),
                           (u + d + w, v + d, d, h), (u + d, v + d + h, w, d)]:
        tdraw.rectangle([rx, ry, rx + rw - 1, ry + rh - 1], fill=(24, 24, 27), outline=(12, 12, 16), width=1)


# chassis frame (0,0) 14x3x44 + fenders (0,48) + fifth wheel (44,48) - dark blue metal
truck_metal(0, 0, 116, 47, TRUCK_BLUE_METAL, (14, 30, 90))
truck_metal(0, 48, 42, 18, TRUCK_BLUE_METAL, (14, 30, 90))
truck_metal(44, 48, 32, 10, (72, 78, 92), (40, 44, 54))
# fuel tanks (0,68) 3.5x4x12 - chrome
truck_chrome(0, 68, 31, 16)
# cab (0,86) 18x16x15 - G1 red with silver band, door seams, Autobot marks
truck_metal(0, 86, 66, 31, TRUCK_RED, TRUCK_RED_DARK)
cfx, cfy, cfw, cfh = 15, 101, 18, 16
for lx, lw in [(0, 15), (33, 15)]:
    tdraw.rectangle([lx, cfy + 4, lx + lw - 1, cfy + 5], fill=TRUCK_SILVER)
    tdraw.line([(lx + lw // 2, cfy + 6), (lx + lw // 2, cfy + 15)], fill=TRUCK_RED_DARK, width=1)
    tdraw.rectangle([lx + lw // 2 - 1, cfy + 7, lx + lw // 2 + 1, cfy + 8], fill=TRUCK_SILVER)
    ex, ey = lx + lw // 2 - 2, cfy + 10
    tdraw.rectangle([ex, ey, ex + 3, ey + 3], fill=(226, 60, 74), outline=(120, 20, 26), width=1)
    tdraw.rectangle([ex + 1, ey + 1, ex + 1, ey + 1], fill=TRUCK_SILVER)
    tdraw.rectangle([ex + 2, ey + 2, ex + 2, ey + 2], fill=TRUCK_SILVER)
# windshields (68,0) 7x6x1 - blue gradient with white diagonal glints
truck_glass(68, 0, 16, 7)
# sun visor (68,10) - chrome
truck_chrome(68, 10, 41, 4)
# roof lights (68,15) - orange beacons
for i in range(4):
    tdraw.line([(68 + i, 15), (68 + i, 16)], fill=(255, 150, 40) if i % 2 else (255, 190, 80))
tdraw.rectangle([68, 15, 71, 16], outline=(120, 60, 10), width=1)
# radiator grille (68,22) - chrome with vertical slats
truck_chrome(68, 22, 14, 9)
gx, gy = 68 + 2, 22 + 2
for sx2 in range(gx, gx + 10, 2):
    tdraw.line([(sx2, gy), (sx2, gy + 5)], fill=(52, 56, 66), width=1)
# front bumper (76,52) - chrome with yellow headlights
truck_chrome(76, 52, 43, 6)
bfx, bfy = 76 + 3, 52 + 3
tdraw.rectangle([bfx, bfy, bfx + 3, bfy + 1], fill=HEADLIGHT)
tdraw.rectangle([bfx + 13, bfy, bfx + 16, bfy + 1], fill=HEADLIGHT)
tdraw.rectangle([bfx + 6, bfy, bfx + 10, bfy + 1], fill=(245, 248, 252))
# exhaust stacks (114,0) 2x20x2 - chrome
truck_chrome(114, 0, 8, 22)
for py2 in range(2, 20, 5):
    tdraw.line([(115, py2), (118, py2)], fill=(250, 252, 255), width=1)
# mirrors (104,0) post + (108,0) head
truck_metal(104, 0, 4, 5, (140, 146, 158), (70, 74, 84))
truck_chrome(108, 0, 6, 4)
# wheels: front (92,24) 2.5x6x6, rear (92,38) 3x6x6
truck_wheel(92, 24, 2.5, 6, 6)
truck_wheel(92, 38, 3, 6, 6)
timg.save(os.path.join(TEX_DIR, "optimus_truck.png"))

# --- starscream_jet.png (128x128) ---------------------------------------------
JET_GREY = (203, 213, 225)
JET_SEAM = (148, 163, 184)
JET_NOSE = (51, 65, 85)
JET_RED = (220, 38, 38)
JET_WHITE = (250, 250, 252)
JET_CANOPY_TOP = (245, 158, 11)
JET_CANOPY_BOT = (253, 224, 71)
JET_RAY = (168, 85, 247)
JET_RAY_HI = (217, 70, 239)

jimg = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
jdraw = ImageDraw.Draw(jimg)


def jet_metal(x, y, w, h, base=JET_GREY, dark=JET_SEAM, seams=True):
    w, h = int(w + 0.5), int(h + 0.5)
    for yy in range(y, y + h):
        t = (yy - y) / max(1, h - 1)
        f = 1.0 + 0.10 * (0.5 - abs(t - 0.5)) * 2
        col = tuple(min(255, int(ch * f)) for ch in base)
        jdraw.line([(x, yy), (x + w - 1, yy)], fill=col)
    jdraw.rectangle([x, y, x + w - 1, y + h - 1], outline=dark, width=1)
    if seams and h > 4:
        for sy in range(y + 2, y + h - 2, 4):
            jdraw.line([(x + 1, sy), (x + w - 2, sy)], fill=JET_SEAM, width=1)


def jet_glass(x, y, w, h):
    w, h = int(w + 0.5), int(h + 0.5)
    for yy in range(y, y + h):
        t = (yy - y) / max(1, h - 1)
        col = tuple(int(JET_CANOPY_TOP[i] + (JET_CANOPY_BOT[i] - JET_CANOPY_TOP[i]) * t) for i in range(3))
        jdraw.line([(x, yy), (x + w - 1, yy)], fill=col)
    for s in range(-h, w, 5):
        for k in range(h):
            px, py = x + s + k, y + k
            if x <= px < x + w and y <= py < y + h:
                jdraw.point((px, py), fill=(255, 252, 230))
    jdraw.rectangle([x, y, x + w - 1, y + h - 1], outline=(120, 80, 10), width=1)


def jet_wing(u, v, w, ln):
    jet_metal(u, v, 2 * (w + ln), 2 * ln + 14, seams=False)
    tx, ty = int(u + ln), int(v)
    if w < 4:
        jdraw.line([(tx, ty + 2), (tx + max(1, int(w)) - 1, ty + 4)], fill=JET_RED, width=1)
        return
    jdraw.rectangle([tx + 1, ty + 1, tx + w - 1, ty + ln - 1], outline=JET_SEAM, width=1)
    if w >= 5:
        jdraw.rectangle([tx + 2, ty + 2, tx + w - 2, ty + 5], fill=JET_RED)
        jdraw.rectangle([tx + 2, ty + 6, tx + w - 2, ty + 8], fill=JET_WHITE)
        jdraw.rectangle([tx + 2, ty + 9, tx + w - 2, ty + 11], fill=JET_RED)
    else:
        jdraw.rectangle([tx + 1, ty + 2, tx + w - 1, ty + 4], fill=JET_RED)
        jdraw.rectangle([tx + 1, ty + 5, tx + w - 1, ty + 6], fill=JET_WHITE)
    jdraw.line([(tx, ty), (tx + w - 1, ty + ln - 1)], fill=JET_SEAM, width=1)


# fuselage main (0,0) 12x6x26
jet_metal(0, 0, 76, 32)
# intakes (0,34)/(52,34) 3.5x6x22 - grey, dark openings on front face
for iu in (0, 52):
    jet_metal(iu, 34, 51, 28)
    jdraw.rectangle([iu + 22, 56, iu + 26, 61], fill=(30, 34, 44))
    jdraw.rectangle([iu + 2, 42, iu + 18, 44], fill=JET_RED)
# nose section 1 (0,64) 10x5x8
jet_metal(0, 64, 36, 13)
# nose section 2 (36,64) 7x4x7
jet_metal(36, 64, 28, 11)
# nose section 3 (64,64) 4x3x5
jet_metal(64, 64, 18, 8)
# needle nose (76,26) 2x2x4 - dark radome
jet_metal(76, 26, 12, 6, base=JET_NOSE, dark=(20, 30, 46), seams=False)
# pitot tube (90,118) 1x1x4
jet_metal(90, 118, 10, 5, base=(70, 76, 92), dark=(20, 30, 46), seams=False)
# cockpit canopy (84,0) 6x3.5x13 - amber glass with frame
jet_metal(84, 0, 38, 17)
jet_glass(97, 0, 6, 13)
jet_glass(84, 13, 13, 4)
jet_glass(97, 13, 6, 4)
jet_glass(110, 13, 13, 4)
jdraw.rectangle([101, 0, 103, 12], fill=(120, 80, 10))
# nozzles (84,18)/(102,18) 4x4x4 - dark metal
for nu in (84, 102):
    jet_metal(nu, 18, 16, 8, base=(100, 108, 122), dark=(40, 46, 58), seams=False)
    jdraw.rectangle([nu + 12, 22, nu + 15, 25], fill=(20, 24, 34))
# afterburner glow (118,18)/(118,24) 2x2x1.6 - blue plume
jet_metal(118, 18, 8, 4, base=(90, 140, 255), dark=(40, 80, 200), seams=False)
jet_metal(118, 24, 8, 4, base=(150, 190, 255), dark=(40, 80, 200), seams=False)
# wings: root (0,78) 10x1.2x20, step2 (60,78) 4x1.2x15, step3 (0,100) 2.5x1.2x10, tip (26,100) 1.5x1.2x7
jet_wing(0, 78, 10, 20)
jet_wing(60, 78, 4, 15)
jdraw.rectangle([24, 88, 27, 91], fill=(120, 40, 180))
jdraw.point((25, 89), fill=(200, 120, 240))
jdraw.point((26, 90), fill=(200, 120, 240))
jet_wing(0, 100, 2.5, 10)
jet_wing(26, 100, 1.5, 7)
# null rays (44,100) 1.8x1.8x12 - purple-pink
jet_metal(44, 100, 28, 14, base=JET_RAY, dark=(90, 30, 150), seams=False)
jdraw.rectangle([52, 105, 56, 109], fill=JET_RAY_HI)
# missiles (74,100) 1.2x1.2x10 - white with red tip
jet_metal(74, 100, 23, 12, base=(240, 244, 248), dark=(160, 166, 180), seams=False)
jdraw.rectangle([76, 101, 78, 103], fill=JET_RED)
# tail stabilizers (30,112) 8x1x7 - grey with red stripe
jet_metal(30, 112, 30, 8, seams=False)
jdraw.rectangle([44, 115, 48, 118], fill=JET_RED)
# tail fins: s1 (104,64) 1.2x13x9, s2 (104,87) 1.2x9x7, s3 (98,106) 1.2x5x5
jet_metal(104, 64, 21, 22)
jdraw.rectangle([106, 74, 124, 78], fill=JET_RED)
jdraw.rectangle([106, 79, 124, 83], fill=JET_WHITE)
jet_metal(104, 87, 17, 16)
jdraw.rectangle([106, 95, 120, 98], fill=JET_RED)
jet_metal(98, 106, 13, 10, base=JET_NOSE, dark=(20, 30, 46), seams=False)
# landing gear (0,118)/(9,118)/(18,118) 2x8x2 - strut with black wheel
for gu in (0, 9, 18):
    jet_metal(gu, 118, 8, 10, base=(180, 186, 198), dark=(90, 96, 110), seams=False)
    jdraw.rectangle([gu + 2, 123, gu + 5, 127], fill=(20, 20, 24))
    jdraw.point((gu + 3, 125), fill=(150, 154, 162))
jimg.save(os.path.join(TEX_DIR, "starscream_jet.png"))

# --- ratchet_van.png (128x128) -----------------------------------------------
VAN_WHITE = (248, 250, 252)
VAN_WHITE_DARK = (226, 232, 240)
MED_RED = (220, 38, 38)
VAN_GLASS_TOP = (59, 130, 246)
VAN_GLASS_BOT = (147, 197, 253)
VAN_CHROME = (203, 213, 225)
VAN_CHROME_HI = (241, 245, 249)

vimg = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
vdraw = ImageDraw.Draw(vimg)


def van_chrome(x, y, w, h, outline=(100, 116, 139)):
    for yy in range(y, y + h):
        t = (yy - y) / max(1, h - 1)
        c = int(VAN_CHROME[0] + (VAN_CHROME_HI[0] - VAN_CHROME[0]) * (0.5 - abs(t - 0.5)) * 2)
        vdraw.line([(x, yy), (x + w - 1, yy)], fill=(c, c + 4, c + 12))
    vdraw.rectangle([x, y, x + w - 1, y + h - 1], outline=outline, width=1)


def van_metal(x, y, w, h, base, dark):
    for yy in range(y, y + h):
        t = (yy - y) / max(1, h - 1)
        f = 1.0 - 0.18 * t
        col = tuple(min(255, int(ch * f)) for ch in base)
        vdraw.line([(x, yy), (x + w - 1, yy)], fill=col)
    vdraw.rectangle([x, y, x + w - 1, y + h - 1], outline=dark, width=1)


def van_glass(x, y, w, h):
    for yy in range(y, y + h):
        t = (yy - y) / max(1, h - 1)
        col = tuple(int(VAN_GLASS_TOP[i] + (VAN_GLASS_BOT[i] - VAN_GLASS_TOP[i]) * t) for i in range(3))
        vdraw.line([(x, yy), (x + w - 1, yy)], fill=col)
    for s in range(-h, w, 6):
        for k in range(h):
            px, py = x + s + k, y + k
            if x <= px < x + w and y <= py < y + h:
                vdraw.point((px, py), fill=(240, 248, 255))
    vdraw.rectangle([x, y, x + w - 1, y + h - 1], outline=(40, 50, 70), width=1)


def van_wheel(u, v, w, h, d):
    fx, fy = int(u + d), int(v + d)
    w, h, d = int(w + 0.5), int(h + 0.5), int(d + 0.5)
    for yy in range(fy, fy + h):
        tread = (46, 52, 64) if (yy - fy) % 2 == 0 else (24, 24, 27)
        vdraw.line([(fx, yy), (fx + w - 1, yy)], fill=tread)
        vdraw.line([(fx + w + d, yy), (fx + 2 * w + d - 1, yy)], fill=tread)
    vdraw.rectangle([fx, fy, fx + w - 1, fy + h - 1], outline=(12, 12, 16), width=1)
    vdraw.rectangle([fx + w + d, fy, fx + 2 * w + d - 1, fy + h - 1], outline=(12, 12, 16), width=1)
    for side in (0, 1):
        sx = fx + (w + d) * side
        hx, hy = sx + int(w) // 2 - 1, fy + h // 2 - 1
        vdraw.rectangle([hx - 1, hy - 1, hx + 2, hy + 2], fill=HUB, outline=ALT_DARK, width=1)
        vdraw.rectangle([hx, hy, hx, hy], fill=ALT_DARK)
        vdraw.rectangle([hx + 1, hy + 1, hx + 1, hy + 1], fill=ALT_DARK)
    for rx, ry, rw, rh in [(u + d, v, w, d), (u + d + w, v, w, d), (u, v + d, d, h),
                           (u + d + w, v + d, d, h), (u + d, v + d + h, w, d)]:
        vdraw.rectangle([rx, ry, rx + rw - 1, ry + rh - 1], fill=(24, 24, 27), outline=(12, 12, 16), width=1)


def medical_cross(x, y, size, color=MED_RED):
    arm = max(1, size // 3)
    vdraw.rectangle([x + size // 2 - arm // 2, y, x + size // 2 + arm // 2, y + size - 1], fill=color)
    vdraw.rectangle([x, y + size // 2 - arm // 2, x + size - 1, y + size // 2 + arm // 2], fill=color)
    vdraw.rectangle([x, y, x + size - 1, y + size - 1], outline=(150, 20, 20), width=1)


# floor (0,0) 15x2.5x36 - dark underbody
van_metal(0, 0, 102, 39, (56, 60, 70), (32, 34, 42))
# body (0,40) 16x13x36 - medical white, red stripe, crosses, seams
van_metal(0, 40, 104, 49, VAN_WHITE, VAN_WHITE_DARK)
bfx2, bfy2 = 36, 53
for lx, lw in [(0, 36), (36 + 16, 36), (36 + 32 + 16, 16)]:
    pass
body_faces = {"right": (0, 53, 36, 13), "front": (36, 53, 16, 13), "left": (52, 53, 36, 13), "back": (88, 53, 16, 13)}
for name, (fx, fy, fw, fh) in body_faces.items():
    vdraw.rectangle([fx, fy + 2, fx + fw - 1, fy + 3], fill=MED_RED)
    if name in ("right", "left"):
        vdraw.line([(fx + fw // 2, fy + 4), (fx + fw // 2, fy + 12)], fill=VAN_WHITE_DARK, width=1)
        medical_cross(fx + fw // 2 - 4, fy + 5, 8)
    if name == "front":
        vdraw.rectangle([fx + 6, fy + 6, fx + 9, fy + 8], fill=(120, 130, 145))
# windshield (0,90) 15x6x1
van_glass(0, 90, 32, 7)
# side cab windows (34,90) 0.5x5x7 (shared)
van_glass(34, 90, 15, 8)
# rear doors (0,98) 14x11x0.6 with windows
van_metal(0, 98, 30, 12, VAN_WHITE, VAN_WHITE_DARK)
vdraw.rectangle([4, 100, 8, 103], fill=(120, 170, 230), outline=(40, 50, 70), width=1)
vdraw.rectangle([17, 100, 21, 103], fill=(120, 170, 230), outline=(40, 50, 70), width=1)
vdraw.line([(15, 98), (15, 109)], fill=VAN_WHITE_DARK, width=1)
medical_cross(10, 104, 5)
# bumpers: front (32,98) with headlights, rear (32,104) with brake lights
van_chrome(32, 98, 38, 5)
vdraw.rectangle([35, 100, 38, 101], fill=HEADLIGHT)
vdraw.rectangle([58, 100, 61, 101], fill=HEADLIGHT)
van_chrome(32, 104, 38, 5)
vdraw.rectangle([35, 106, 38, 107], fill=(220, 60, 60))
vdraw.rectangle([58, 106, 58, 107], fill=(220, 60, 60))
vdraw.rectangle([61, 106, 64, 107], fill=(220, 60, 60))
# lightbar base (72,98) + lamps (62/76/87,104)
van_chrome(72, 98, 28, 4)
van_metal(62, 104, 13, 5, (239, 68, 68), (150, 30, 30))
van_chrome(76, 104, 10, 5)
van_metal(87, 104, 13, 5, (239, 68, 68), (150, 30, 30))
vdraw.rectangle([91, 105, 95, 108], fill=(37, 99, 235))
# grille (102,6) - chrome with emblem
van_chrome(102, 6, 18, 5)
vdraw.rectangle([108, 7, 111, 9], fill=MED_RED)
# mirrors (102,0)/(105,0)
van_metal(102, 0, 3, 5, (140, 146, 158), (70, 74, 84))
van_chrome(105, 0, 5, 4)
# wheels shared (102,12) 2.2x5.5x5.5
van_wheel(102, 12, 2.2, 5.5, 6.8)
vimg.save(os.path.join(TEX_DIR, "ratchet_van.png"))

# --- optimus_trailer.png (256x256) --------------------------------------------
TRAILER_SILVER = (203, 213, 225)
TRAILER_SILVER_HI = (226, 232, 240)
TRAILER_RIB = (176, 184, 198)
TRAILER_BLUE = (29, 78, 216)
TRAILER_BLUE_MID = (59, 130, 246)
TTRL_DARK = (51, 60, 76)

img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)


def trailer_metal(x, y, w, h, base=TRAILER_SILVER, dark=(120, 128, 142), ribs=False):
    w, h = int(w + 0.5), int(h + 0.5)
    for yy in range(y, y + h):
        t = (yy - y) / max(1, h - 1)
        f = 1.0 + 0.10 * (0.5 - abs(t - 0.5)) * 2
        col = tuple(min(255, int(ch * f)) for ch in base)
        draw.line([(x, yy), (x + w - 1, yy)], fill=col)
    draw.rectangle([x, y, x + w - 1, y + h - 1], outline=dark, width=1)
    if ribs:
        for rx in range(x + 2, x + w - 2, 5):
            draw.line([(rx, y + 1), (rx, y + h - 2)], fill=TRAILER_RIB, width=1)


def trailer_wheel(u, v):
    fx, fy = u + 12, v + 12
    for yy in range(fy, fy + 12):
        tread = (46, 52, 64) if (yy - fy) % 2 == 0 else (24, 24, 27)
        draw.line([(fx, yy), (fx + 4, yy)], fill=tread)
        draw.line([(fx + 17, yy), (fx + 21, yy)], fill=tread)
    draw.rectangle([fx, fy, fx + 4, fy + 11], outline=(12, 12, 16), width=1)
    draw.rectangle([fx + 17, fy, fx + 21, fy + 11], outline=(12, 12, 16), width=1)
    for side in (0, 1):
        sx = fx + 17 * side
        draw.ellipse([sx + 1, fy + 3, sx + 4, fy + 8], fill=HUB, outline=ALT_DARK, width=1)
        draw.point((sx + 2, fy + 5), fill=ALT_DARK)
        draw.point((sx + 3, fy + 6), fill=ALT_DARK)
    for rx, ry, rw, rh in [(u + 12, v, 5, 12), (u + 17, v, 5, 12), (u, v + 12, 12, 12),
                           (u + 22, v + 12, 12, 12), (u + 12, v + 24, 5, 12)]:
        draw.rectangle([rx, ry, rx + rw - 1, ry + rh - 1], fill=(24, 24, 27), outline=(12, 12, 16), width=1)


# body (0,0) 40x36x80: up (80,0,40,80), down (120,0,40,80),
# east (0,80,80,36), north (80,80,40,36), south (120,80,40,36), west (160,80,80,36)
trailer_metal(0, 0, 240, 116)
trailer_metal(120, 0, 40, 80, base=(70, 76, 90), dark=(40, 46, 58))
for sx in (0, 160):
    trailer_metal(sx, 80, 80, 36, ribs=True)
    draw.rectangle([sx, 92, sx + 79, 95], fill=TRAILER_BLUE)
    draw.rectangle([sx, 96, sx + 79, 98], fill=(255, 255, 255))
    draw.rectangle([sx, 99, sx + 79, 102], fill=TRAILER_BLUE_MID)
    bx = sx + 58
    draw.rectangle([bx, 92, bx + 9, 101], fill=(220, 38, 38), outline=(120, 20, 26), width=1)
    draw.rectangle([bx + 2, 94, bx + 3, 99], fill=(250, 250, 252))
    draw.rectangle([bx + 4, 95, bx + 7, 98], fill=(250, 250, 252))
trailer_metal(80, 80, 40, 36)
trailer_metal(120, 80, 40, 36, base=(160, 168, 182), dark=(110, 118, 132))
# fridge unit (0,110) 28x18x1.2 - dark grey with vents
trailer_metal(0, 110, 58, 20, base=(110, 118, 132), dark=(70, 76, 90))
for vx in range(4, 30, 5):
    draw.line([(vx, 114), (vx + 2, 114)], fill=(50, 56, 68), width=2)
draw.rectangle([44, 114, 52, 124], fill=(200, 205, 214), outline=(90, 96, 110), width=1)
# rear doors (64,110) 38x34x1 - silver leaves, seam, locks, marker lights
trailer_metal(64, 110, 78, 35, ribs=True)
draw.line([(102, 111), (102, 143)], fill=(110, 118, 132), width=1)
for dx in (74, 124):
    draw.rectangle([dx, 124, dx + 4, 129], fill=(216, 222, 233), outline=(90, 96, 110), width=1)
    draw.point((dx + 2, 126), fill=(60, 66, 80))
draw.rectangle([66, 111, 69, 114], fill=(220, 60, 60))
draw.rectangle([134, 111, 137, 114], fill=(220, 60, 60))
# axle bogie (132,150) 30x6x32 - dark metal
trailer_metal(132, 150, 124, 38, base=(90, 96, 110), dark=(56, 62, 76))
# kingpin (0,148) 6x4x8 - dark steel
trailer_metal(0, 148, 28, 12, base=(90, 96, 110), dark=(56, 62, 76))
# landing gear (32,148)/(48,148) 3x10x4 - grey struts
trailer_metal(32, 148, 14, 14, base=(150, 156, 168), dark=(100, 106, 120))
trailer_metal(48, 148, 14, 14, base=(150, 156, 168), dark=(100, 106, 120))
# mudflaps (64,148)/(84,148) 7x10x1.5 - black rubber
trailer_metal(64, 148, 17, 12, base=(28, 28, 34), dark=(12, 12, 16))
trailer_metal(84, 148, 17, 12, base=(28, 28, 34), dark=(12, 12, 16))
# wheels (0,170)/(36,170)/(0,196)/(36,196) 5x12x12
trailer_wheel(0, 170)
trailer_wheel(36, 170)
trailer_wheel(0, 196)
trailer_wheel(36, 196)
img.save(os.path.join(TEX_DIR, "optimus_trailer.png"))

# ---------------------------------------------------------------------------
# 5b. 2D weapon item icons (16x16) + item models
# ---------------------------------------------------------------------------
ITEM_TEX_DIR = os.path.join(BASE, "textures", "item")
ITEM_MODEL_DIR = os.path.join(BASE, "models", "item")
os.makedirs(ITEM_TEX_DIR, exist_ok=True)
os.makedirs(ITEM_MODEL_DIR, exist_ok=True)


def item_canvas():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def save_item(name, im):
    im.save(os.path.join(ITEM_TEX_DIR, name + ".png"))
    with open(os.path.join(ITEM_MODEL_DIR, name + ".json"), "w") as f:
        json.dump({"parent": "minecraft:item/generated",
                   "textures": {"layer0": "g1transformers:item/" + name}}, f, indent=2)


# energon axe: dark handle diagonal + cyan energy blade
im, d = item_canvas()
for i in range(9):
    d.rectangle([3 + i, 12 - i, 4 + i, 13 - i], fill=(96, 70, 38), outline=(60, 42, 22))
d.polygon([(8, 1), (14, 7), (11, 10), (5, 4)], fill=(90, 220, 255), outline=(30, 120, 190))
d.line([(8, 1), (14, 7)], fill=(190, 245, 255))
save_item("energon_axe", im)

# ratchet scalpel: silver handle + light blue energy blade
im, d = item_canvas()
d.rectangle([6, 9, 9, 12], fill=(210, 214, 222), outline=(110, 116, 130))
d.line([(7, 12), (7, 14)], fill=(110, 116, 130))
d.polygon([(9, 9), (13, 5), (15, 3), (12, 8)], fill=(140, 230, 255), outline=(70, 150, 200))
save_item("ratchet_scalpel", im)

# null blade: purple double-edged blade with dark hilt
im, d = item_canvas()
for i in range(9):
    d.rectangle([6 + i // 3, 10 - i, 9 + i // 3, 11 - i], fill=(120, 70, 190),
                outline=(70, 40, 110))
d.rectangle([5, 11, 7, 13], fill=(50, 40, 70), outline=(30, 24, 44))
d.point((10, 2), fill=(220, 180, 255))
save_item("null_blade", im)

# optimus blaster: blue-grey rifle with silver barrel and yellow cell
im, d = item_canvas()
d.rectangle([1, 7, 11, 10], fill=(72, 88, 150), outline=(40, 52, 100))
d.rectangle([11, 8, 15, 9], fill=(216, 222, 233), outline=(110, 116, 130))
d.rectangle([3, 10, 5, 13], fill=(60, 46, 30), outline=(36, 28, 18))
d.rectangle([6, 5, 9, 7], fill=(255, 214, 90), outline=(160, 120, 30))
save_item("optimus_blaster", im)

# ratchet tool: white medical tool with red cross and silver tip
im, d = item_canvas()
d.rectangle([1, 8, 10, 11], fill=(226, 230, 236), outline=(120, 126, 140))
d.rectangle([10, 9, 15, 10], fill=(180, 186, 198), outline=(110, 116, 130))
d.rectangle([4, 8, 7, 11], fill=(220, 38, 38))
d.rectangle([5, 7, 6, 12], fill=(220, 38, 38))
save_item("ratchet_tool", im)

# soundwave blaster: blue battery blaster with silver stripe and purple muzzle
im, d = item_canvas()
d.rectangle([1, 7, 11, 10], fill=(72, 88, 150), outline=(36, 44, 90))
d.rectangle([2, 8, 8, 9], fill=(216, 222, 233))
d.rectangle([11, 7, 15, 10], fill=(170, 60, 220), outline=(100, 30, 140))
d.rectangle([3, 10, 5, 13], fill=(50, 40, 70), outline=(30, 24, 44))
save_item("soundwave_blaster", im)

# ---------------------------------------------------------------------------
# 6. Lang
# ---------------------------------------------------------------------------
en_us = {
    "key.categories.g1transformers": "G1 Transformers",
    "key.g1transformers.transform": "Transform (R)",
    "key.g1transformers.melee": "Melee Combat Mode (G)",
    "key.g1transformers.ranged": "Ranged Combat Mode (Z)",
    "key.g1transformers.special": "Special Ability (V)",
    "character.g1transformers.none": "Human",
    "character.g1transformers.optimus": "Optimus Prime",
    "character.g1transformers.ratchet": "Ratchet",
    "character.g1transformers.starscream": "Starscream",
    "character.g1transformers.soundwave": "Soundwave",
    "itemGroup.g1transformers": "G1 Transformers",
    "item.g1transformers.energon_axe": "Energon Axe",
    "item.g1transformers.ratchet_scalpel": "Energ-Scalpel",
    "item.g1transformers.null_blade": "Null Blade",
    "item.g1transformers.optimus_blaster": "Optimus Ion Blaster",
    "item.g1transformers.ratchet_tool": "Ratchet Medical Tool",
    "item.g1transformers.soundwave_blaster": "Soundwave Blaster",
    "message.g1transformers.command_set": "Assigned %s to %s",
    "message.g1transformers.command_clear": "Transformer form cleared for %s",
    "message.g1transformers.unknown": "Unknown transformer: %s",
    "message.g1transformers.park_on": "Parking mode ON - jet hovers in place",
    "message.g1transformers.park_off": "Parking mode OFF - flying where you look (Ctrl - boost)",
    "message.g1transformers.melee_on": "Melee combat ON - LMB/RMB to strike",
    "message.g1transformers.ranged_on": "Ranged combat ON - LMB to fire",
    "message.g1transformers.combat_off": "Combat mode OFF"
}
ru_ru = {
    "key.categories.g1transformers": "G1 Трансформеры",
    "key.g1transformers.transform": "Трансформация (R)",
    "key.g1transformers.melee": "Режим ближнего боя (G)",
    "key.g1transformers.ranged": "Режим дальнего боя (Z)",
    "key.g1transformers.special": "Спецспособность (V)",
    "character.g1transformers.none": "Человек",
    "character.g1transformers.optimus": "Оптимус Прайм",
    "character.g1transformers.ratchet": "Рэтчет",
    "character.g1transformers.starscream": "Старскрим",
    "character.g1transformers.soundwave": "Саундвейв",
    "itemGroup.g1transformers": "G1 Трансформеры",
    "item.g1transformers.energon_axe": "Энерготопор",
    "item.g1transformers.ratchet_scalpel": "Энергоскальпель",
    "item.g1transformers.null_blade": "Клинок Пустоты",
    "item.g1transformers.optimus_blaster": "Ионный бластер Оптимуса",
    "item.g1transformers.ratchet_tool": "Медицинский инструмент Рэтчета",
    "item.g1transformers.soundwave_blaster": "Бластер Саундвейва",
    "message.g1transformers.command_set": "Игроку %s назначен трансформер: %s",
    "message.g1transformers.command_clear": "Форма трансформера у игрока %s сброшена",
    "message.g1transformers.unknown": "Неизвестный трансформер: %s",
    "message.g1transformers.park_on": "Режим парковки ВКЛ — истребитель зависает на месте",
    "message.g1transformers.park_off": "Режим парковки ВЫКЛ — полёт по взгляду (Ctrl — ускорение)",
    "message.g1transformers.melee_on": "Ближний бой ВКЛ — ЛКМ/ПКМ для ударов",
    "message.g1transformers.ranged_on": "Дальний бой ВКЛ — ЛКМ для стрельбы",
    "message.g1transformers.combat_off": "Режим боя ВЫКЛ"
}
with open(os.path.join(LANG_DIR, "en_us.json"), "w", encoding="utf-8") as f:
    json.dump(en_us, f, ensure_ascii=False, indent=2)
with open(os.path.join(LANG_DIR, "ru_ru.json"), "w", encoding="utf-8") as f:
    json.dump(ru_ru, f, ensure_ascii=False, indent=2)

print("OK: geo (player/alt/trailer), animations, textures, lang generated")
