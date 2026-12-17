import os
import json
from PIL import Image, ImageDraw

BASE_DIR = "src/main/resources/assets/transformers_g1"
GEO_DIR = os.path.join(BASE_DIR, "geo")
ANIM_DIR = os.path.join(BASE_DIR, "animations")
ITEM_TEX_DIR = os.path.join(BASE_DIR, "textures", "item")
ENT_TEX_DIR = os.path.join(BASE_DIR, "textures", "entity")
ITEM_MODEL_DIR = os.path.join(BASE_DIR, "models", "item")

for d in (GEO_DIR, ANIM_DIR, ITEM_TEX_DIR, ENT_TEX_DIR, ITEM_MODEL_DIR):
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

matrix_geo = {
    "format_version": "1.12.0",
    "minecraft:geometry": [
        {
            "description": {
                "identifier": "geometry.matrix_of_leadership",
                "texture_width": 256,
                "texture_height": 256,
                "visible_bounds_width": 3.0,
                "visible_bounds_height": 2.0,
                "visible_bounds_offset": [0.0, 0.4, 0.0]
            },
            "bones": [
                {"name": "root", "pivot": [0, 0, 0]},
                bone("outer_ring", "root", [0, 5, 0], [
                    cube((-15.0, 3.8, -3.5), (2.4, 2.4, 7.0), (0, 0)),
                    cube((12.6, 3.8, -3.5), (2.4, 2.4, 7.0), (0, 0), mirror=True),
                    cube((-13.2, 4.0, -5.5), (3.5, 2.0, 2.2), (22, 0), rotation=(0, 25, 0)),
                    cube((-13.2, 4.0, 3.3), (3.5, 2.0, 2.2), (22, 0), rotation=(0, -25, 0)),
                    cube((9.7, 4.0, -5.5), (3.5, 2.0, 2.2), (22, 0), rotation=(0, -25, 0), mirror=True),
                    cube((9.7, 4.0, 3.3), (3.5, 2.0, 2.2), (22, 0), rotation=(0, 25, 0), mirror=True),
                    cube((-10.5, 4.0, -7.8), (6.5, 2.0, 2.2), (38, 0), rotation=(0, 14, 0)),
                    cube((4.0, 4.0, -7.8), (6.5, 2.0, 2.2), (38, 0), rotation=(0, -14, 0), mirror=True),
                    cube((-4.5, 4.0, -8.6), (9.0, 2.0, 2.4), (58, 0)),
                    cube((-10.5, 4.0, 5.6), (6.5, 2.0, 2.2), (38, 0), rotation=(0, -14, 0)),
                    cube((4.0, 4.0, 5.6), (6.5, 2.0, 2.2), (38, 0), rotation=(0, 14, 0), mirror=True),
                    cube((-4.5, 4.0, 6.2), (9.0, 2.0, 2.4), (58, 0)),
                    cube((-7.8, 3.6, -1.2), (2.5, 2.6, 2.4), (84, 0)),
                    cube((5.3, 3.6, -1.2), (2.5, 2.6, 2.4), (84, 0), mirror=True)
                ]),
                bone("matrix_shell_base", "root", [0, 5, 0], [
                    cube((-5.2, 0.2, -5.2), (10.4, 3.5, 10.4), (0, 18)),
                    cube((-6.4, 2.8, -2.5), (1.4, 4.4, 5.0), (44, 18)),
                    cube((5.0, 2.8, -2.5), (1.4, 4.4, 5.0), (44, 18), mirror=True),
                    cube((-7.4, 4.2, -1.0), (1.2, 1.6, 2.0), (62, 18)),
                    cube((6.2, 4.2, -1.0), (1.2, 1.6, 2.0), (62, 18), mirror=True)
                ]),
                bone("petal_left", "matrix_shell_base", [-2.5, 5, 0], [
                    cube((-5.8, 3.2, -4.8), (4.6, 5.6, 9.6), (0, 38), rotation=(0, 0, -8)),
                    cube((-4.8, 7.6, -4.0), (3.8, 2.2, 8.0), (32, 38), rotation=(0, 0, -24))
                ]),
                bone("petal_right", "matrix_shell_base", [2.5, 5, 0], [
                    cube((1.2, 3.2, -4.8), (4.6, 5.6, 9.6), (0, 38), rotation=(0, 0, 8), mirror=True),
                    cube((1.0, 7.6, -4.0), (3.8, 2.2, 8.0), (32, 38), rotation=(0, 0, 24), mirror=True)
                ]),
                bone("matrix_crystal", "matrix_shell_base", [0, 5.2, 0], [
                    cube((-3.2, 2.2, -3.2), (6.4, 6.4, 6.4), (0, 62)),
                    cube((-2.6, 2.6, -2.6), (5.2, 5.6, 5.2), (28, 62), rotation=(45, 0, 0)),
                    cube((-2.6, 2.6, -2.6), (5.2, 5.6, 5.2), (28, 62), rotation=(0, 45, 45)),
                    cube((-1.8, 3.4, -1.8), (3.6, 4.0, 3.6), (52, 62))
                ])
            ]
        }
    ]
}

with open(os.path.join(GEO_DIR, "matrix_of_leadership.geo.json"), "w", encoding="utf-8") as f:
    json.dump(matrix_geo, f, indent=2)

matrix_anim = {
    "format_version": "1.8.0",
    "animations": {
        "idle": {
            "loop": True,
            "animation_length": 2.4,
            "bones": {
                "matrix_crystal": {
                    "rotation": kfs([(0.0, (0, 0, 0)), (1.2, (0, 180, 0)), (2.4, (0, 360, 0))]),
                    "scale": kfs([(0.0, (1.0, 1.0, 1.0)), (1.2, (1.08, 1.08, 1.08)), (2.4, (1.0, 1.0, 1.0))])
                }
            }
        },
        "open": {
            "loop": "hold_on_last_frame",
            "animation_length": 1.0,
            "bones": {
                "petal_left": {
                    "position": kfs([(0.0, (0, 0, 0)), (1.0, (-2.8, 0.5, 0))]),
                    "rotation": kfs([(0.0, (0, 0, 0)), (1.0, (0, 0, -28))])
                },
                "petal_right": {
                    "position": kfs([(0.0, (0, 0, 0)), (1.0, (2.8, 0.5, 0))]),
                    "rotation": kfs([(0.0, (0, 0, 0)), (1.0, (0, 0, 28))])
                },
                "matrix_crystal": {
                    "scale": kfs([(0.0, (1.0, 1.0, 1.0)), (1.0, (1.28, 1.28, 1.28))]),
                    "rotation": kfs([(0.0, (0, 0, 0)), (1.0, (0, 360, 0))])
                }
            }
        }
    }
}

with open(os.path.join(ANIM_DIR, "matrix_of_leadership.animation.json"), "w", encoding="utf-8") as f:
    json.dump(matrix_anim, f, indent=2)

def paint_box(draw, u, v, dx, dy, dz, pal, detail=None):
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
            c = tuple(min(255, int(ch * (1.08 - 0.14 * t))) for ch in col) + (255,)
            draw.line([(rx, y), (rx + rw - 1, y)], fill=c)

        if detail == "crystal":
            draw.rectangle([rx, ry, rx + rw - 1, ry + rh - 1], outline=(215, 252, 255, 255), width=1)
            if rw > 3 and rh > 3:
                draw.line([(rx + 1, ry + 1), (rx + rw - 2, ry + rh - 2)], fill=(255, 255, 255, 255), width=1)
                draw.line([(rx + rw - 2, ry + 1), (rx + 1, ry + rh - 2)], fill=(130, 242, 255, 255), width=1)
                draw.point((rx + rw // 2, ry + rh // 2), fill=(255, 255, 255, 255))
        else:
            if rw > 2 and rh > 2:
                draw.rectangle([rx, ry, rx + rw - 1, ry + rh - 1], outline=(38, 34, 32, 255), width=1)
                draw.line([(rx + 1, ry + 1), (rx + rw - 2, ry + 1)], fill=light)
            if detail == "rim" and rw >= 5 and rh >= 2:
                draw.point((rx + 1, ry + rh // 2), fill=(65, 72, 85, 255))
                draw.point((rx + rw - 2, ry + rh // 2), fill=(65, 72, 85, 255))
            elif detail == "petal" and rw >= 4 and rh >= 4:
                draw.line([(rx + 1, ry + rh - 2), (rx + rw - 2, ry + rh - 2)], fill=(155, 65, 20, 255), width=1)

SILVER  = ((202, 208, 218), (138, 145, 158), (242, 247, 255))
DARK    = ((62, 68, 80),    (36, 40, 48),    (102, 110, 126))
ORANGE  = ((222, 112, 48),  (164, 72, 24),   (252, 158, 88))
GOLD    = ((238, 180, 44),  (178, 124, 20),  (255, 222, 98))
CRYSTAL = ((35, 215, 255),  (15, 175, 245),  (185, 248, 255))
CORE    = ((205, 252, 255), (125, 238, 255), (255, 255, 255))

main_img = Image.new("RGBA", (256, 256), (202, 208, 218, 255))
d_main = ImageDraw.Draw(main_img)

paint_box(d_main, 0, 0, 3, 3, 7, SILVER, detail="rim")
paint_box(d_main, 22, 0, 4, 2, 3, SILVER, detail="rim")
paint_box(d_main, 38, 0, 7, 2, 3, SILVER, detail="rim")
paint_box(d_main, 58, 0, 9, 2, 3, SILVER, detail="rim")
paint_box(d_main, 84, 0, 3, 3, 3, DARK)

paint_box(d_main, 0, 18, 11, 4, 11, ORANGE, detail="petal")
paint_box(d_main, 44, 18, 2, 5, 5, DARK)
paint_box(d_main, 62, 18, 2, 2, 2, GOLD)
paint_box(d_main, 0, 38, 5, 6, 10, ORANGE, detail="petal")
paint_box(d_main, 32, 38, 4, 3, 8, ORANGE, detail="petal")

paint_box(d_main, 0, 62, 7, 7, 7, CRYSTAL, detail="crystal")
paint_box(d_main, 28, 62, 6, 6, 6, CRYSTAL, detail="crystal")
paint_box(d_main, 52, 62, 4, 4, 4, CORE, detail="crystal")

main_img.save(os.path.join(ITEM_TEX_DIR, "matrix_of_leadership.png"))
main_img.save(os.path.join(ENT_TEX_DIR, "matrix_of_leadership.png"))

emissive_img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
d_em = ImageDraw.Draw(emissive_img)
paint_box(d_em, 0, 62, 7, 7, 7, CRYSTAL, detail="crystal")
paint_box(d_em, 28, 62, 6, 6, 6, CRYSTAL, detail="crystal")
paint_box(d_em, 52, 62, 4, 4, 4, CORE, detail="crystal")
emissive_img.save(os.path.join(ITEM_TEX_DIR, "matrix_of_leadership_emissive.png"))
emissive_img.save(os.path.join(ENT_TEX_DIR, "matrix_of_leadership_emissive.png"))

item_model = {
    "parent": "minecraft:item/handheld",
    "textures": {
        "layer0": "transformers_g1:item/matrix_of_leadership"
    },
    "display": {
        "thirdperson_righthand": {"rotation": [0, -90, 35], "translation": [0, 3, 1], "scale": [1, 1, 1]}
    }
}
with open(os.path.join(ITEM_MODEL_DIR, "matrix_of_leadership.json"), "w", encoding="utf-8") as f:
    json.dump(item_model, f, indent=2)

print("OK: matrix_of_leadership geo + animations + textures + item model")
