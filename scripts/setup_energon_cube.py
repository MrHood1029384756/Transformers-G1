#!/usr/bin/env python3
"""Energon cube assets: empty/full 3D models + textures, blockstate, item models,
idle animation stub, and morph activation item icons/models."""
import json
import os
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(__file__), '..', 'src', 'main', 'resources', 'assets', 'transformers_g1')
DATA = os.path.join(os.path.dirname(__file__), '..', 'src', 'main', 'resources', 'data', 'transformers_g1')

METAL = (198, 202, 208, 255)
DARK_METAL = (104, 110, 120, 255)
LIGHT_METAL = (232, 234, 240, 255)
GLASS = (170, 214, 240, 66)
GLASS_EDGE = (222, 242, 252, 130)
CORE_PINK = (222, 104, 240, 255)
CORE_DEEP = (142, 52, 200, 255)
CORE_GLOW = (244, 214, 255, 255)


def shade(c, f):
    return (max(0, min(255, int(c[0] * f))), max(0, min(255, int(c[1] * f))),
            max(0, min(255, int(c[2] * f))), c[3])


class UVPack:
    def __init__(self, w=128, h=128, pad=2):
        self.w, self.h, self.pad = w, h, pad
        self.x, self.y, self.row = 2, 2, 0

    def alloc(self, fw, fh):
        if self.x + fw + self.pad > self.w:
            self.x = 2
            self.y += self.row + self.pad
            self.row = 0
        u, v = self.x, self.y
        self.x += fw + self.pad
        self.row = max(self.row, fh)
        return (u, v)


def paint_box(dr, u, v, w, h, d, front, top, side):
    bottom = shade(top, 0.55)
    back = shade(front, 0.8)
    dr.rectangle([u, v, u + 2 * (w + d) - 1, v + d - 1], fill=top)
    dr.rectangle([u + d + w, v, u + d + 2 * w - 1, v + d - 1], fill=bottom)
    dr.rectangle([u, v + d, u + d - 1, v + d + h - 1], fill=side)
    dr.rectangle([u + d, v + d, u + d + w - 1, v + d + h - 1], fill=front)
    dr.rectangle([u + d + w, v + d, u + d + w + d - 1, v + d + h - 1], fill=side)
    dr.rectangle([u + d + w + d, v + d, u + 2 * (w + d) - 1, v + d + h - 1], fill=back)


def glass_panel(dr, x0, y0, w, h):
    if w < 4 or h < 4:
        dr.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=GLASS)
        return
    dr.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=GLASS_EDGE)
    dr.rectangle([x0 + 1, y0 + 1, x0 + w - 2, y0 + h - 2], fill=GLASS)
    for i in range(min(w, h)):
        x, y = x0 + 1 + i, y0 + 1 + i
        if x0 + 1 <= x <= x0 + w - 2 and y0 + 1 <= y <= y0 + h - 2:
            dr.point((x, y), fill=(240, 252, 255, 170))


def core_panel(dr, x0, y0, w, h):
    cx, cy = x0 + w // 2, y0 + h // 2
    r = min(w, h) // 2
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            dist = max(abs(x - cx), abs(y - cy)) / max(1, r)
            if dist < 0.34:
                col = CORE_GLOW
            elif dist < 0.72:
                col = CORE_PINK
            else:
                col = CORE_DEEP
            dr.point((x, y), fill=col)


def build_geo(name, identifier, bones_spec, cubes_spec, tw=128, th=128):
    pack = UVPack(tw, th)
    img = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    bones = []
    for (bname, parent, pivot) in bones_spec:
        bone = {'name': bname, **({'parent': parent} if parent else {}), 'pivot': pivot, 'cubes': []}
        for (origin, size, painter) in cubes_spec.get(bname, []):
            w, h, d = (max(1, int(round(x))) for x in size)
            u, v = pack.alloc(2 * (w + d) + 2, d + h + 2)
            if painter == 'glass':
                paint_box(dr, u, v, w, h, d, GLASS, GLASS_EDGE, GLASS)
                glass_panel(dr, u + d, v + d, w, h)
            elif painter == 'core':
                paint_box(dr, u, v, w, h, d, CORE_PINK, CORE_GLOW, CORE_DEEP)
                core_panel(dr, u + d, v + d, w, h)
            else:
                paint_box(dr, u, v, w, h, d, painter, shade(painter, 1.12), shade(painter, 0.72))
            bone['cubes'].append({'origin': origin, 'size': size, 'uv': [u, v]})
        bones.append(bone)
    geo = {
        'format_version': '1.12.0',
        'minecraft:geometry': [{
            'description': {
                'identifier': identifier,
                'texture_width': tw,
                'texture_height': th,
                'visible_bounds_width': 3,
                'visible_bounds_height': 3,
                'visible_bounds_offset': [0, 0.5, 0],
            },
            'bones': bones,
        }],
    }
    with open(os.path.join(ROOT, 'geo', name + '.geo.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(geo, f, indent=2, ensure_ascii=False)
        f.write('\n')
    tex_dir = os.path.join(ROOT, 'textures', 'block')
    os.makedirs(tex_dir, exist_ok=True)
    img.save(os.path.join(tex_dir, name + '.png'))
    print('written', name)


FRAME_T = 2.0
HALF = 8.0


def frame_cubes():
    t = FRAME_T
    lo, hi = -HALF, HALF
    cubes = []
    for (x, z) in ((lo, lo), (hi - t, lo), (lo, hi - t), (hi - t, hi - t)):
        cubes.append(([x, lo, z], [t, 16.0, t], DARK_METAL))
        cubes.append(([x, lo, z], [t, t, t], METAL))
    for z in (lo, hi - t):
        cubes.append(([lo + t, lo, z], [16.0 - 2 * t, t, t], METAL))
    for x in (lo, hi - t):
        cubes.append(([x, lo, lo + t], [t, t, 16.0 - 2 * t], METAL))
    for z in (lo, hi - t):
        cubes.append(([lo + t, hi - t, z], [16.0 - 2 * t, t, t], LIGHT_METAL))
    for x in (lo, hi - t):
        cubes.append(([x, hi - t, lo + t], [t, t, 16.0 - 2 * t], LIGHT_METAL))
    return cubes


WALL_T = 0.8
GLASS_CUBES = [
    ([-HALF + WALL_T, WALL_T, -HALF], [16.0 - 2 * WALL_T, 16.0 - 2 * WALL_T, WALL_T], 'glass'),
    ([-HALF + WALL_T, WALL_T, HALF - WALL_T], [16.0 - 2 * WALL_T, 16.0 - 2 * WALL_T, WALL_T], 'glass'),
    ([-HALF + WALL_T, WALL_T, -HALF + WALL_T], [WALL_T, 16.0 - 2 * WALL_T, 16.0 - 2 * WALL_T], 'glass'),
    ([HALF - 2 * WALL_T, WALL_T, -HALF + WALL_T], [WALL_T, 16.0 - 2 * WALL_T, 16.0 - 2 * WALL_T], 'glass'),
    ([-HALF + 2, HALF - 2, -HALF + WALL_T], [12.0, WALL_T, 16.0 - 2 * WALL_T], 'glass'),
    ([-HALF + 2, WALL_T, -HALF + WALL_T], [12.0, WALL_T, 16.0 - 2 * WALL_T], 'glass'),
]

BASE_BONES = [
    ('root', None, [0, 0, 0]),
    ('frame', 'root', [0, 8, 0]),
    ('glass', 'frame', [0, 8, 0]),
]

build_geo('energon_cube_empty', 'geometry.energon_cube_empty',
          BASE_BONES,
          {
              'frame': frame_cubes(),
              'glass': GLASS_CUBES,
          })

build_geo('energon_cube_full', 'geometry.energon_cube_full',
          BASE_BONES + [('energon_core', 'root', [0, 8, 0])],
          {
              'frame': frame_cubes(),
              'glass': GLASS_CUBES,
              'energon_core': [([-4.2, 3.8, -4.2], [8.4, 8.4, 8.4], 'core')],
          })

with open(os.path.join(ROOT, 'animations', 'energon_cube.animation.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump({'format_version': '1.8.0', 'animations': {}}, f, indent=2)
    f.write('\n')
print('energon_cube animation stub written')

variants = {}
for i in range(6):
    variants['charge=%d' % i] = {'model': 'transformers_g1:block/energon_cube'}
with open(os.path.join(ROOT, 'blockstates', 'energon_cube.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump({'variants': variants}, f, indent=2)
    f.write('\n')

with open(os.path.join(ROOT, 'models', 'block', 'energon_cube.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump({
        'textures': {'particle': 'transformers_g1:block/energon_cube_empty'},
        'elements': [],
        'display': {
            'head': {'translation': [0, 14.25, 0], 'scale': [1.6, 1.6, 1.6]},
        },
    }, f, indent=2)
    f.write('\n')

with open(os.path.join(ROOT, 'models', 'item', 'energon_cube.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump({
        'parent': 'builtin/entity',
        'display': {
            'gui': {'rotation': [30, 225, 0], 'translation': [0, 1, 0], 'scale': [0.8, 0.8, 0.8]},
            'ground': {'scale': [0.4, 0.4, 0.4], 'translation': [0, 2, 0]},
            'fixed': {'scale': [0.8, 0.8, 0.8]},
            'thirdperson_righthand': {'rotation': [75, 45, 0], 'translation': [0, 2.5, 0], 'scale': [0.5, 0.5, 0.5]},
            'thirdperson_lefthand': {'rotation': [75, 45, 0], 'translation': [0, 2.5, 0], 'scale': [0.5, 0.5, 0.5]},
            'firstperson_righthand': {'rotation': [0, 45, 0], 'scale': [0.5, 0.5, 0.5]},
            'firstperson_lefthand': {'rotation': [0, 225, 0], 'scale': [0.5, 0.5, 0.5]},
        },
    }, f, indent=2)
    f.write('\n')

MORPH_COLORS = {
    'optimus_prime': ((36, 42, 58, 255), (196, 44, 44, 255), (72, 108, 200, 255)),
    'ratchet': ((240, 240, 240, 255), (206, 42, 48, 255), (236, 240, 244, 255)),
    'megatron': ((70, 70, 78, 255), (140, 140, 150, 255), (120, 60, 150, 255)),
    'soundwave': ((40, 46, 66, 255), (70, 110, 200, 255), (150, 70, 170, 255)),
}
for morph, (bg, main, accent) in MORPH_COLORS.items():
    img = Image.new('RGBA', (16, 16), (24, 24, 30, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([2, 5, 13, 14], fill=bg)
    dr.rectangle([4, 1, 11, 5], fill=main)
    dr.rectangle([5, 2, 6, 3], fill=accent)
    dr.rectangle([9, 2, 10, 3], fill=accent)
    dr.rectangle([2, 5, 13, 6], fill=shade(main, 0.7))
    dr.rectangle([3, 8, 12, 10], fill=shade(main, 0.85))
    img.save(os.path.join(ROOT, 'textures', 'item', 'morph_%s.png' % morph))
    with open(os.path.join(ROOT, 'models', 'item', 'morph_%s.json' % morph), 'w',
              encoding='utf-8', newline='\n') as f:
        json.dump({
            'parent': 'minecraft:item/generated',
            'textures': {'layer0': 'transformers_g1:item/morph_%s' % morph},
        }, f, indent=2)
        f.write('\n')
    print('morph item', morph)

# recipe: 3x3, corners iron, edges glass, center empty
recipe = {
    'type': 'minecraft:crafting_shaped',
    'category': 'misc',
    'pattern': ['IGI', 'G G', 'IGI'],
    'key': {
        'I': {'item': 'minecraft:iron_ingot'},
        'G': {'item': 'minecraft:glass'},
    },
    'result': {'id': 'transformers_g1:energon_cube', 'count': 1},
}
os.makedirs(os.path.join(DATA, 'recipe'), exist_ok=True)
with open(os.path.join(DATA, 'recipe', 'energon_cube.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(recipe, f, indent=2)
    f.write('\n')
print('recipe written')
