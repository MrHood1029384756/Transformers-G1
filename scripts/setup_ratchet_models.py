#!/usr/bin/env python3
"""Ratchet model rework (robot + ambulance) and medical station assets.

Keeps all bone names/parents/pivots so existing animations keep working.
Paints G1-style textures (white body, red accents, blue glass).
"""
import json
import os
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(__file__), '..', 'src', 'main', 'resources', 'assets', 'transformers_g1')

WHITE = (232, 236, 239, 255)
SILVER = (204, 210, 216, 255)
GRAY = (150, 157, 164, 255)
DARK = (72, 78, 84, 255)
RED = (204, 42, 48, 255)
DARKRED = (150, 30, 34, 255)
GLASS = (140, 214, 238, 255)
FRAME = (35, 48, 70, 255)
HEADLIGHT = (250, 240, 150, 255)
EYE = (90, 200, 235, 255)


def shade(c, f):
    return (max(0, min(255, int(c[0] * f))), max(0, min(255, int(c[1] * f))),
            max(0, min(255, int(c[2] * f))), 255)


class UVPack:
    def __init__(self, w=1024, h=1024, pad=2):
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
    dr.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=FRAME)
    dr.rectangle([x0 + 1, y0 + 1, x0 + w - 2, y0 + h - 2], fill=GLASS)
    for i in range(min(w, h) // 2 + 2):
        x, y = x0 + 1 + i, y0 + 1 + i // 2
        if x0 + 1 <= x <= x0 + w - 2 and y0 + 1 <= y <= y0 + h - 2:
            dr.point((x, y), fill=(236, 251, 255))


def red_cross(dr, cx, cy, r, color=RED):
    dr.rectangle([cx - r, cy - r // 3 - 1, cx + r, cy + r // 3], fill=color)
    dr.rectangle([cx - r // 3 - 1, cy - r, cx + r // 3, cy + r], fill=color)


def build(name, identifier, tw, th, bones_spec, cubes_spec, paint_extra):
    """bones_spec: [(name, parent, pivot)]; cubes_spec: {bone: [(origin, size, color)]}."""
    pack = UVPack(tw, th)
    img = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    bones = []
    for (bname, parent, pivot) in bones_spec:
        bone = {'name': bname, **({'parent': parent} if parent else {}), 'pivot': pivot, 'cubes': []}
        for (origin, size, color) in cubes_spec.get(bname, []):
            w, h, d = size
            u, v = pack.alloc(int(2 * (w + d)) + 2, int(d + h) + 2)
            paint_box(dr, u, v, w, h, d, color, shade(color, 1.08), shade(color, 0.78))
            cu = {'origin': origin, 'size': size, 'uv': [u, v]}
            if bname in ('chest_windshield_right', 'chest_windshield_left'):
                glass_panel(dr, u + int(d), v + int(d), int(w), int(h))
            if bname == 'head' and size == [9, 11.5, 9]:
                di = int(d)
                dr.rectangle([u + di + 2, v + di + 2, u + di + w - 3, v + di + 4], fill=EYE)
                dr.rectangle([u + di + 1, v + di + 5, u + di + w - 2, v + di + h - 2], fill=SILVER)
            if bname == 'abdomen' and size == [19, 11, 12]:
                red_cross(dr, u + int(d) + w // 2, v + int(d) + h // 2, 4)
            bone['cubes'].append(cu)
        bones.append(bone)
    if paint_extra:
        paint_extra(dr)
    geo = {
        'format_version': '1.12.0',
        'minecraft:geometry': [{
            'description': {
                'identifier': identifier,
                'texture_width': tw,
                'texture_height': th,
                'visible_bounds_width': 8,
                'visible_bounds_height': 8,
                'visible_bounds_offset': [0, 3, 0],
            },
            'bones': bones,
        }],
    }
    with open(os.path.join(ROOT, 'geo', name + '.geo.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(geo, f, indent=2, ensure_ascii=False)
        f.write('\n')
    img.save(os.path.join(ROOT, 'textures', 'entity', name + '.png'))
    print('written', name)


ROBOT_BONES = [
    ('root', None, [0, 0, 0]),
    ('body', 'root', [0, 44, 0]),
    ('pelvis', 'body', [0, 44, 0]),
    ('waist_belt', 'pelvis', [0, 49, 0]),
    ('abdomen', 'pelvis', [0, 50, 0]),
    ('torso', 'abdomen', [0, 61, 0]),
    ('chest_windshield_right', 'torso', [-6.8, 72, -8.5]),
    ('chest_windshield_left', 'torso', [6.8, 72, -8.5]),
    ('back_lightbar', 'torso', [0, 80, 5]),
    ('head', 'torso', [0, 79, 0]),
    ('head_crest', 'head', [0, 91, -2]),
    ('head_ears', 'head', [0, 86, 0]),
    ('right_arm', 'torso', [-16.5, 76, 0]),
    ('right_forearm', 'right_arm', [-19.5, 61, 0]),
    ('left_arm', 'torso', [16.5, 76, 0]),
    ('left_forearm', 'left_arm', [19.5, 61, 0]),
    ('right_leg', 'body', [-6.5, 41, 0]),
    ('right_shin', 'right_leg', [-6.5, 22, 0]),
    ('left_leg', 'body', [6.5, 41, 0]),
    ('left_shin', 'left_leg', [6.5, 22, 0]),
]

ROBOT_CUBES = {
    'pelvis': [
        ([-9, 41, -5.5], [18, 9, 11], RED),
        ([-3, 43, -6], [6, 5, 12], DARKRED),
    ],
    'waist_belt': [
        ([-8.5, 48.5, -5.5], [17, 3.5, 11], DARK),
    ],
    'abdomen': [
        ([-9.5, 51, -6], [19, 11, 12], WHITE),
        ([-10.8, 52, -3], [1.3, 9, 6], GRAY),
        ([9.5, 52, -3], [1.3, 9, 6], GRAY),
    ],
    'torso': [
        ([-11.5, 61, -7], [23, 19, 14], WHITE),
        ([-12.8, 63, -4], [1.3, 15, 8], SILVER),
        ([11.5, 63, -4], [1.3, 15, 8], SILVER),
        ([-8, 77, -7.5], [16, 3, 15], SILVER),
    ],
    'chest_windshield_right': [([-13, 66.5, -9.8], [11, 10, 1.8], GLASS)],
    'chest_windshield_left': [([2, 66.5, -9.8], [11, 10, 1.8], GLASS)],
    'back_lightbar': [
        ([-4.5, 76, 6.5], [9, 4, 2], GRAY),
        ([-2.5, 79.5, 7], [5, 3.5, 3], RED),
        ([-1, 83, 7.5], [2, 1.5, 2], HEADLIGHT),
    ],
    'head': [
        ([-4.5, 79.5, -4.5], [9, 11.5, 9], WHITE),
        ([-3, 82, -5.5], [6, 2.5, 1.5], SILVER),
    ],
    'head_crest': [
        ([-1.5, 91, -4], [3, 6, 5], RED),
        ([-4.5, 91, -3.5], [3, 4.5, 3.5], DARKRED),
        ([1.5, 91, -3.5], [3, 4.5, 3.5], DARKRED),
    ],
    'head_ears': [
        ([-7.2, 83.5, -2], [2.7, 6, 4], SILVER),
        ([4.5, 83.5, -2], [2.7, 6, 4], SILVER),
        ([-4, 79.5, 4.5], [8, 4, 2], GRAY),
    ],
    'right_arm': [
        ([-18.5, 73.5, -5], [6.5, 7, 10], WHITE),
        ([-15.8, 65.5, -3], [5, 9, 6], GRAY),
    ],
    'right_forearm': [
        ([-16.8, 56.5, -3.5], [5.5, 9.5, 7], WHITE),
        ([-16.2, 51.5, -3], [4.5, 5.5, 6], RED),
    ],
    'left_arm': [
        ([12, 73.5, -5], [6.5, 7, 10], WHITE),
        ([10.8, 65.5, -3], [5, 9, 6], GRAY),
    ],
    'left_forearm': [
        ([11.3, 56.5, -3.5], [5.5, 9.5, 7], WHITE),
        ([11.7, 51.5, -3], [4.5, 5.5, 6], RED),
    ],
    'right_leg': [
        ([-9.8, 32.5, -4], [6.5, 9.5, 8], WHITE),
        ([-9, 29, -4.5], [5, 4, 9], GRAY),
    ],
    'right_shin': [
        ([-10, 17.5, -4.5], [6.5, 4, 9], SILVER),
        ([-9.5, 13, -3.5], [5.5, 10.5, 7], WHITE),
        ([-10, 0, -6.5], [6.5, 4.5, 13], DARKRED),
    ],
    'left_leg': [
        ([3.3, 32.5, -4], [6.5, 9.5, 8], WHITE),
        ([4, 29, -4.5], [5, 4, 9], GRAY),
    ],
    'left_shin': [
        ([3.5, 17.5, -4.5], [6.5, 4, 9], SILVER),
        ([4, 13, -3.5], [5.5, 10.5, 7], WHITE),
        ([3.5, 0, -6.5], [6.5, 4.5, 13], DARKRED),
    ],
}

VEHICLE_BONES = [
    ('root', None, [0, 0, 0]),
    ('ambulance_body', 'root', [0, 14, 0]),
    ('wheel_front_right', 'ambulance_body', [-17.5, 6, -24]),
    ('wheel_front_left', 'ambulance_body', [17.5, 6, -24]),
    ('wheel_rear_right', 'ambulance_body', [-17.5, 6, 22]),
    ('wheel_rear_left', 'ambulance_body', [17.5, 6, 22]),
]

VEHICLE_CUBES = {
    'ambulance_body': [
        ([-17, 8, -30], [34, 22, 56], WHITE),
        ([-15.5, 30, -28], [31, 3, 52], shade(WHITE, 1.05)),
        ([-16, 8, -34], [32, 9, 5], SILVER),
        ([-14, 23, -31.5], [28, 6, 2], GLASS),
        ([-17.6, 23, -18], [1.6, 6, 22], GLASS),
        ([16, 23, -18], [1.6, 6, 22], GLASS),
        ([-17.9, 13, -26], [1.2, 3.5, 46], RED),
        ([16.7, 13, -26], [1.2, 3.5, 46], RED),
        ([-16.5, 33, -21], [7, 3.5, 7], RED),
        ([-14.5, 8, -36], [4, 3, 2], HEADLIGHT),
        ([10.5, 8, -36], [4, 3, 2], HEADLIGHT),
        ([-16, 30.5, -30], [32, 1.5, 3], DARK),
    ],
    'wheel_front_right': [([-19.5, 0, -30], [4, 12, 12], DARK)],
    'wheel_front_left': [([15.5, 0, -30], [4, 12, 12], DARK)],
    'wheel_rear_right': [([-19.5, 0, 16], [4, 12, 12], DARK)],
    'wheel_rear_left': [([15.5, 0, 16], [4, 12, 12], DARK)],
}


def paint_vehicle(dr):
    pass


build('ratchet', 'geometry.ratchet', 1024, 1024, ROBOT_BONES, ROBOT_CUBES, None)
build('ratchet_vehicle', 'geometry.ratchet_vehicle', 1024, 1024, VEHICLE_BONES, VEHICLE_CUBES, None)

# ------------------------------------------------------------- med station
MED_BONES = [
    ('root', None, [0, 0, 0]),
    ('station_base', 'root', [0, 3, 0]),
    ('station_body', 'root', [0, 10, 0]),
    ('station_screen', 'root', [0, 12, -8]),
    ('station_cross', 'root', [0, 18, 0]),
    ('station_antenna', 'root', [0, 24, 0]),
]

MED_CUBES = {
    'station_base': [
        ([-11, 0, -11], [22, 3, 22], DARK),
        ([-9.5, 3, -9.5], [19, 1, 19], SILVER),
    ],
    'station_body': [
        ([-8, 4, -8], [16, 14, 16], WHITE),
        ([-10, 5, -4], [2, 9, 8], GRAY),
        ([8, 5, -4], [2, 9, 8], GRAY),
    ],
    'station_screen': [([-5.5, 7, -9.8], [11, 7, 2], GLASS)],
    'station_cross': [
        ([-1.5, 18, -3], [3, 6, 6], RED),
        ([-4.5, 20, -3], [9, 2, 6], RED),
    ],
    'station_antenna': [
        ([-0.5, 24, -0.5], [1, 6, 1], SILVER),
        ([-1.5, 30, -1.5], [3, 2, 3], RED),
    ],
}

build('med_station', 'geometry.med_station', 256, 256, MED_BONES, MED_CUBES, None)

anim_path = os.path.join(ROOT, 'animations', 'med_station.animation.json')
if not os.path.exists(anim_path):
    with open(anim_path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'format_version': '1.8.0', 'animations': {}}, f, indent=2)
        f.write('\n')
print('med_station animation stub written')
