#!/usr/bin/env python3
"""One-off setup: Optimus chest windows + Ratchet blaster 3D model & textures."""
import json
import os
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(__file__), '..', 'src', 'main', 'resources', 'assets', 'transformers_g1')


def paint_box_uv(img, u, v, w, h, d, front, top, side, bottom=None):
    """Paint a Minecraft-style box UV footprint at (u, v) for a w x h x d cube."""
    bottom = bottom or top
    def rect(x0, y0, x1, y1, color):
        img.rectangle([u + x0, v + y0, u + x1 - 1, v + y1 - 1], fill=color)
    rect(0, 0, 2 * (w + d), d, top)              # top strip
    rect(d + w, 0, d + 2 * w, d, bottom)         # bottom face
    rect(0, d, d, d + h, side)                   # left
    rect(d, d, d + w, d + h, front)              # front
    rect(d + w, d, d + w + d, d + h, side)       # right
    rect(d + w + d, d, d + 2 * w + 2 * d, d + h, side)  # back


def shade(c, f):
    return (max(0, min(255, int(c[0] * f))),
            max(0, min(255, int(c[1] * f))),
            max(0, min(255, int(c[2] * f))),
            255)


def glass_front(dr, x0, y0, w, h, frame, glass):
    dr.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=frame)
    dr.rectangle([x0 + 2, y0 + 2, x0 + w - 3, y0 + h - 3], fill=glass)
    for i in range(w + h):
        x = x0 + 2 + i
        y = y0 + 2 + i // 2
        if x0 + 2 <= x <= x0 + w - 3 and y0 + 2 <= y <= y0 + h - 3:
            dr.point((x, y), fill=(235, 250, 255))


# ---------------------------------------------------------------- windows
GEO_OPTIMUS = os.path.join(ROOT, 'geo', 'optimus_prime.geo.json')
TEX_OPTIMUS = os.path.join(ROOT, 'textures', 'entity', 'optimus_prime.png')
WIN_UV = [(448, 448), (512, 448)]
WIN_SIZE = (13, 11, 2)

with open(GEO_OPTIMUS, encoding='utf-8') as f:
    geo = json.load(f)
g0 = geo['minecraft:geometry'][0]
torso = next(b for b in g0['bones'] if b['name'] == 'torso')
torso['cubes'] = [c for c in torso.get('cubes', []) if c.get('origin') not in (
    [-16.5, 95, -13], [3.5, 95, -13])]
for (ox, uv) in ((-16.5, WIN_UV[0]), (3.5, WIN_UV[1])):
    torso['cubes'].append({
        'origin': [ox, 95, -13],
        'size': list(WIN_SIZE),
        'uv': list(uv),
    })
with open(GEO_OPTIMUS, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(geo, f, indent=2, ensure_ascii=False)
    f.write('\n')

tex = Image.open(TEX_OPTIMUS).convert('RGBA')
dr = ImageDraw.Draw(tex)
frame = (22, 35, 63, 255)
glass = (140, 214, 238, 255)
for (u, v) in WIN_UV:
    w, h, d = WIN_SIZE
    # whole footprint = frame, then glass panel inset on the front cell
    dr.rectangle([u, v, u + 2 * (w + d) - 1, v + d + h - 1], fill=frame)
    glass_front(dr, u + d, v + d, w, h, frame, glass)
tex.save(TEX_OPTIMUS)
print('optimus_prime: chest windows added, texture painted')

# ---------------------------------------------------------- ratchet blaster
GEO_BLASTER = os.path.join(ROOT, 'geo', 'ratchet_blaster.geo.json')
TEX_BLASTER = os.path.join(ROOT, 'textures', 'item', 'ratchet_blaster.png')
ANIM_BLASTER = os.path.join(ROOT, 'animations', 'ratchet_blaster.animation.json')

WHITE = (232, 236, 239, 255)
RED = (200, 53, 46, 255)
DARK = (58, 63, 68, 255)
GLOW = (255, 140, 26, 255)

CUBES = {
    'blaster_body': [
        ([-2.5, 3, -6], [5, 6, 14], [0, 0]),
        ([-3, 4, -2], [1, 3, 7], [48, 0]),
        ([2, 4, -2], [1, 3, 7], [48, 0]),
        ([-1.5, 9, -2], [3, 2, 6], [70, 0]),
    ],
    'blaster_barrel': [
        ([-1.5, 5, -15], [3, 3, 9], [0, 26]),
        ([-1, 5.5, -17], [2, 2, 2], [30, 26]),
        ([-2, 4, -13], [4, 1, 2], [48, 26]),
        ([-2, 8, -13], [4, 1, 2], [48, 32]),
    ],
    'blaster_grip': [
        ([-2, -1, -3], [4, 5, 3], [0, 42]),
        ([-2.5, 0, -1], [5, 2, 2], [20, 42]),
    ],
    'blaster_sight': [
        ([-1, 11, -4], [2, 3, 4], [40, 42]),
        ([-0.5, 14, -3], [1, 1.5, 2], [60, 42]),
    ],
}

geo_blaster = {
    'format_version': '1.12.0',
    'minecraft:geometry': [{
        'description': {
            'identifier': 'geometry.ratchet_blaster',
            'texture_width': 256,
            'texture_height': 256,
            'visible_bounds_width': 3,
            'visible_bounds_height': 2.5,
            'visible_bounds_offset': [0, 0.75, 0],
        },
        'bones': [
            {'name': 'root', 'pivot': [0, 0, 0]},
        ],
    }],
}
bones = geo_blaster['minecraft:geometry'][0]['bones']
for name, cubes in CUBES.items():
    bone = {'name': name, 'parent': 'root', 'pivot': [0, 6, -6] if name == 'blaster_barrel' else [0, 3, 0]}
    bone['cubes'] = [{'origin': o, 'size': s, 'uv': list(uv)} for (o, s, uv) in cubes]
    bones.append(bone)
with open(GEO_BLASTER, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(geo_blaster, f, indent=2, ensure_ascii=False)
    f.write('\n')

btex = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
bdr = ImageDraw.Draw(btex)
for bone_name, cubes in CUBES.items():
    for (o, s, (u, v)) in cubes:
        w, h, d = s
        if bone_name == 'blaster_barrel' and s == [2, 2, 2]:
            paint_box_uv(bdr, u, v, w, h, d, GLOW, shade(GLOW, 1.2), shade(GLOW, 0.8))
        elif bone_name == 'blaster_grip':
            paint_box_uv(bdr, u, v, w, h, d, DARK, shade(DARK, 1.3), DARK, shade(DARK, 0.6))
        else:
            front = (WHITE, RED, DARK)
            paint_box_uv(bdr, u, v, w, h, d, WHITE, shade(WHITE, 0.85), shade(WHITE, 0.7), shade(WHITE, 0.5))
            # red stripe down the middle of the front face
            if h >= 4:
                fw = u + d + w // 2
                bdr.rectangle([fw, v + d + 1, fw + 1, v + d + h - 2], fill=RED)
btex.save(TEX_BLASTER)

if not os.path.exists(ANIM_BLASTER):
    with open(ANIM_BLASTER, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'format_version': '1.8.0', 'animations': {}}, f, indent=2)
        f.write('\n')
print('ratchet_blaster: geo + texture + animation stub written')
