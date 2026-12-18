import os
import json
from PIL import Image, ImageDraw

BASE_DIR = "src/main/resources/assets/transformers_g1"
GEO_DIR = os.path.join(BASE_DIR, "geo")
ANIM_DIR = os.path.join(BASE_DIR, "animations")
ITEM_TEX_DIR = os.path.join(BASE_DIR, "textures", "item")
ENT_TEX_DIR = os.path.join(BASE_DIR, "textures", "entity")

for d in (GEO_DIR, ANIM_DIR, ITEM_TEX_DIR, ENT_TEX_DIR):
    os.makedirs(d, exist_ok=True)

def cube(origin, size, uv, rotation=None, mirror=False):
    c = {"origin": list(origin), "size": list(size), "uv": list(uv)}
    if rotation is not None:
        c["rotation"] = list(rotation)
    if mirror:
        c["mirror"] = True
    return c

soundwave_blaster_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [
        {
            "description": {
                "identifier": "geometry.soundwave_blaster",
                "texture_width": 256,
                "texture_height": 256,
                "visible_bounds_width": 2.8,
                "visible_bounds_height": 2.0,
                "visible_bounds_offset": [0.0, 0.4, -0.5]
            },
            "bones": [
                {"name": "root", "pivot": [0, 0, 0]},
                {
                    "name": "soundwave_gun_body",
                    "parent": "root",
                    "pivot": [0, 0, 0],
                    "cubes": [
                        cube((-1.5, -4.8, -1.2), (3.0, 6.8, 3.8), (0, 0), rotation=(12, 0, 0)),
                        cube((-1.7, -5.2, -1.6), (3.4, 1.2, 4.6), (18, 0)),
                        cube((-0.7, -0.2, -4.0), (1.4, 2.2, 3.0), (38, 0)),

                        cube((-2.3, 1.8, -12.0), (4.6, 5.6, 18.0), (0, 18)),
                        cube((-2.0, 7.2, -11.0), (4.0, 1.4, 16.0), (48, 18)),

                        cube((-1.8, 3.2, 6.0), (3.6, 3.6, 7.5), (90, 18)),
                        cube((-2.1, 1.8, 13.0), (4.2, 6.2, 1.8), (114, 18)),

                        cube((-2.8, 2.8, -10.0), (0.6, 3.4, 12.0), (0, 48)),
                        cube((2.2, 2.8, -10.0), (0.6, 3.4, 12.0), (0, 48), mirror=True),
                        cube((-3.0, 3.8, -8.2), (0.3, 1.5, 8.0), (28, 48)),
                        cube((2.7, 3.8, -8.2), (0.3, 1.5, 8.0), (28, 48), mirror=True),

                        cube((-1.0, 8.6, -6.5), (2.0, 1.8, 6.5), (48, 48)),

                        cube((-1.7, 2.6, -20.0), (3.4, 3.8, 8.0), (0, 70)),
                        cube((-1.2, 3.2, -27.5), (2.4, 2.6, 7.5), (26, 70)),
                        cube((-1.5, 2.9, -30.5), (3.0, 3.2, 3.0), (48, 70)),
                        cube((-0.8, 3.6, -30.8), (1.6, 1.8, 0.8), (62, 70))
                    ]
                }
            ]
        }
    ]
}

with open(os.path.join(GEO_DIR, "soundwave_blaster.geo.json"), "w", encoding="utf-8") as f:
    json.dump(soundwave_blaster_geo, f, indent=2)

soundwave_anim = {
    "format_version": "1.8.0",
    "animations": {
        "idle": {
            "loop": True,
            "animation_length": 2.0,
            "bones": {
                "soundwave_gun_body": {
                    "position": {
                        "0.0": {"vector": [0, 0, 0]},
                        "1.0": {"vector": [0, 0.25, 0]},
                        "2.0": {"vector": [0, 0, 0]}
                    }
                }
            }
        }
    }
}

with open(os.path.join(ANIM_DIR, "soundwave_blaster.animation.json"), "w", encoding="utf-8") as f:
    json.dump(soundwave_anim, f, indent=2)

img = Image.new("RGBA", (256, 256), (28, 44, 96, 255))
draw = ImageDraw.Draw(img)

def paint_box(u, v, dx, dy, dz, pal, accent=None):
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
        if rw > 2 and rh > 2:
            draw.rectangle([rx, ry, rx + rw - 1, ry + rh - 1], outline=(16, 22, 42, 255), width=1)
            draw.line([(rx + 1, ry + 1), (rx + rw - 2, ry + 1)], fill=light)

    if accent == "glow_red":
        for rx, ry, rw, rh, _ in regions:
            draw.rectangle([rx, ry, rx + rw - 1, ry + rh - 1], fill=(245, 42, 55, 255))
            if rw > 2 and rh > 1:
                draw.line([(rx + 1, ry), (rx + rw - 2, ry)], fill=(255, 165, 175, 255))
    elif accent == "gold_trim":
        for rx, ry, rw, rh, _ in regions:
            if rw > 2 and rh > 1:
                draw.line([(rx, ry + rh - 1), (rx + rw - 1, ry + rh - 1)], fill=(235, 190, 45, 255))
    elif accent == "vents":
        for side_u in (u, u + dz + dx):
            for vx in range(side_u + 1, side_u + dz - 1, 2):
                draw.line([(vx, v + dz + 1), (vx, v + dz + dy - 2)], fill=(42, 48, 60, 255), width=1)
    elif accent == "lens_red" and dx > 4 and dy > 4:
        fx, fy = u + dz, v + dz
        draw.rectangle([fx + 1, fy + 1, fx + dx - 2, fy + dy - 2], fill=(235, 38, 50, 255))

BLUE   = ((28, 52, 128),   (16, 30, 78),    (62, 98, 195))
DARK   = ((40, 46, 58),    (22, 26, 34),    (74, 84, 100))
SILVER = ((188, 198, 214), (128, 136, 150), (236, 244, 255))
RED    = ((235, 38, 50),   (165, 20, 28),   (255, 125, 135))

paint_box(0, 0, 3, 7, 4, DARK)
paint_box(18, 0, 4, 2, 5, SILVER)
paint_box(38, 0, 2, 3, 3, DARK)

paint_box(0, 18, 5, 6, 18, BLUE)
paint_box(48, 18, 4, 2, 16, SILVER, accent="gold_trim")

paint_box(90, 18, 4, 4, 8, SILVER)
paint_box(114, 18, 5, 7, 2, DARK)

paint_box(0, 48, 1, 4, 12, DARK)
paint_box(28, 48, 1, 2, 8, RED, accent="glow_red")
paint_box(48, 48, 2, 2, 7, DARK, accent="lens_red")

paint_box(0, 70, 4, 4, 8, SILVER, accent="vents")
paint_box(26, 70, 3, 3, 8, SILVER)
paint_box(48, 70, 3, 4, 3, DARK)
paint_box(62, 70, 2, 2, 1, RED, accent="glow_red")

img.save(os.path.join(ITEM_TEX_DIR, "soundwave_blaster.png"))
img.save(os.path.join(ENT_TEX_DIR, "soundwave_blaster.png"))
print("OK: soundwave_blaster geo + animation + texture (256x256)")
