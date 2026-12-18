#!/usr/bin/env python3
"""Megatron G1 assets: high-detail robot (144 units) with built-in fusion cannon,
Cybertronian tank alt mode with treads and turret, animations (catmullrom)
and the red Decepticon laser bolt."""
import json
import os
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(__file__), '..', 'src', 'main', 'resources', 'assets', 'transformers_g1')

SILVER = (186, 191, 198, 255)
LIGHT = (214, 219, 226, 255)
MIDGRAY = (148, 154, 162, 255)
GUNMETAL = (76, 80, 90, 255)
CHARCOAL = (54, 58, 66, 255)
DARK = (40, 43, 50, 255)
RED = (198, 40, 46, 255)
DARKRED = (140, 28, 34, 255)
PURPLE = (150, 58, 172, 255)
EYE = (255, 64, 52, 255)
STEEL = (120, 126, 134, 255)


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


def metal_gradient(dr, u, v, w, h):
    for i in range(h):
        f = 1.10 - 0.35 * (i / max(1, h - 1))
        dr.line([(u, v + i), (u + w - 1, v + i)], fill=shade(SILVER, f))


def decepticon_emblem(dr, cx, cy, r):
    dr.polygon([(cx, cy - r), (cx + r, cy - r // 3), (cx + r // 2, cy + r),
                (cx - r // 2, cy + r), (cx - r, cy - r // 3)], fill=PURPLE)
    dr.polygon([(cx, cy - r // 2), (cx + r // 2, cy), (cx, cy + r // 2), (cx - r // 2, cy)], fill=shade(PURPLE, 0.6))


def build(name, identifier, tw, th, bones_spec, cubes_spec, paint_extra=None):
    pack = UVPack(tw, th)
    img = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    bones = []
    for (bname, parent, pivot) in bones_spec:
        bone = {'name': bname, **({'parent': parent} if parent else {}), 'pivot': pivot, 'cubes': []}
        for entry in cubes_spec.get(bname, []):
            origin, size, color = entry[0], entry[1], entry[2]
            w, h, d = (int(round(x)) for x in size)
            u, v = pack.alloc(2 * (w + d) + 2, d + h + 2)
            paint_box(dr, u, v, w, h, d, color, shade(color, 1.1), shade(color, 0.74))
            if color in (SILVER, LIGHT):
                metal_gradient(dr, u + d, v + d, int(w), int(h))
            custom = entry[3] if len(entry) > 3 else None
            if custom == 'emblem':
                decepticon_emblem(dr, u + d + int(w) // 2, v + d + int(h) // 2, min(w, h) // 4)
            if custom == 'eyes':
                di = d
                dr.rectangle([u + di + 1, v + di + 2, u + di + w - 2, v + di + 4], fill=EYE)
            if custom == 'slats':
                for sx in range(u + d, u + d + w, 2):
                    dr.line([(sx, v + d), (sx, v + d + h - 1)], fill=shade(color, 0.55))
            bone['cubes'].append({'origin': origin, 'size': size, 'uv': [u, v]})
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
                'visible_bounds_width': 9,
                'visible_bounds_height': 9,
                'visible_bounds_offset': [0, 4.5, 0],
            },
            'bones': bones,
        }],
    }
    with open(os.path.join(ROOT, 'geo', name + '.geo.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(geo, f, indent=2, ensure_ascii=False)
        f.write('\n')
    img.save(os.path.join(ROOT, 'textures', 'entity', name + '.png'))
    print('written', name)


# ----------------------------------------------------------------- robot
ROBOT_BONES = [
    ('root', None, [0, 0, 0]),
    ('body', 'root', [0, 66, 0]),
    ('pelvis', 'body', [0, 66, 0]),
    ('waist_belt', 'pelvis', [0, 74, 0]),
    ('abdomen', 'pelvis', [0, 78, 0]),
    ('torso', 'abdomen', [0, 94, 0]),
    ('chest_plate', 'torso', [0, 104, -9]),
    ('head', 'torso', [0, 120, 0]),
    ('faceplate', 'head', [0, 124, -7]),
    ('head_ears', 'head', [0, 126, 0]),
    ('right_arm', 'torso', [-23, 114, 0]),
    ('right_forearm', 'right_arm', [-26, 88, 0]),
    ('fusion_cannon', 'right_forearm', [-26, 86, 0]),
    ('left_arm', 'torso', [23, 114, 0]),
    ('left_forearm', 'left_arm', [26, 88, 0]),
    ('right_leg', 'body', [-9, 62, 0]),
    ('right_shin', 'right_leg', [-9, 32, 0]),
    ('left_leg', 'body', [9, 62, 0]),
    ('left_shin', 'left_leg', [9, 32, 0]),
]

ROBOT_CUBES = {
    'pelvis': [
        ([-12, 62, -7], [24, 8, 14], GUNMETAL),
        ([-3, 64, -8], [6, 4, 16], DARK),
    ],
    'waist_belt': [
        ([-11.5, 70, -6.5], [23, 4, 13], CHARCOAL),
    ],
    'abdomen': [
        ([-10.5, 74, -6.5], [21, 12, 13], SILVER),
        ([-12, 76, -3], [1.5, 8, 7], MIDGRAY),
        ([10.5, 76, -3], [1.5, 8, 7], MIDGRAY),
        ([-4, 78, -7.2], [8, 3, 2], DARKRED),
    ],
    'torso': [
        ([-14, 86, -8], [28, 22, 16], SILVER),
        ([-15.5, 88, -4], [1.5, 17, 9], STEEL),
        ([14, 88, -4], [1.5, 17, 9], STEEL),
        ([-10, 104, -8.5], [20, 4, 17], LIGHT),
        ([-15.8, 100, -6.5], [1.6, 8, 13], RED),
        ([14.2, 100, -6.5], [1.6, 8, 13], RED),
        ([-9, 86, 7.5], [18, 20, 2], MIDGRAY),
    ],
    'chest_plate': [
        ([-9.5, 92, -10.2], [19, 12, 2.5], LIGHT, 'emblem'),
        ([-11, 103, -10], [22, 2.5, 2.5], RED),
        ([-11, 91, -10], [22, 2.5, 2.5], RED),
    ],
    'head': [
        ([-6.5, 120, -6.5], [13, 14, 13], LIGHT),
        ([-5, 133, -5.5], [10, 3, 11], MIDGRAY),
    ],
    'faceplate': [
        ([-4, 121, -8.4], [8, 6, 2], SILVER),
        ([-2.5, 126.5, -8.2], [5, 1.6, 1.6], DARK, 'eyes'),
    ],
    'head_ears': [
        ([-8.8, 124, -4], [2.6, 9, 8], MIDGRAY, 'slats'),
        ([6.2, 124, -4], [2.6, 9, 8], MIDGRAY, 'slats'),
        ([-6, 120, 5.8], [12, 5, 2], GUNMETAL),
        ([-1.5, 136, -4.5], [3, 4, 7], SILVER),
    ],
    'right_arm': [
        ([-19, 110, -6], [8, 10, 12], SILVER),
        ([-20.5, 116, -6.5], [9, 5, 13], RED),
        ([-17.5, 100, -3], [5, 10, 7], MIDGRAY),
    ],
    'right_forearm': [
        ([-18.5, 76, -4], [6.5, 12, 8], GUNMETAL),
        ([-18, 70, -3.5], [5.5, 6, 7], CHARCOAL),
        ([-17.5, 64, -3.5], [4.5, 6, 7], DARK),
    ],
    'fusion_cannon': [
        ([-31.5, 52, -4.5], [7.5, 34, 9], GUNMETAL),
        ([-33, 56, -5.5], [10, 6, 11], CHARCOAL),
        ([-33, 80, -5.5], [10, 5, 11], CHARCOAL),
        ([-30.5, 48, -3.5], [5, 4, 7], MIDGRAY),
    ],
    'left_arm': [
        ([11, 110, -6], [8, 10, 12], SILVER),
        ([11.5, 116, -6.5], [9, 5, 13], RED),
        ([12.5, 100, -3], [5, 10, 7], MIDGRAY),
    ],
    'left_forearm': [
        ([12, 76, -4], [6.5, 12, 8], GUNMETAL),
        ([12.5, 70, -3.5], [5.5, 6, 7], CHARCOAL),
        ([13, 64, -3.5], [4.5, 6, 7], DARK),
    ],
    'right_leg': [
        ([-14, 46, -5.5], [10, 16, 11], SILVER),
        ([-13, 60, -6], [8, 3, 12], LIGHT),
    ],
    'right_shin': [
        ([-14.5, 40, -5.5], [11, 5, 11], STEEL),
        ([-13.5, 22, -5], [9, 18, 10], CHARCOAL),
        ([-14, 12, -6.5], [10, 10, 13], GUNMETAL),
        ([-15, 0, -7.5], [12, 5, 15], DARK),
    ],
    'left_leg': [
        ([4, 46, -5.5], [10, 16, 11], SILVER),
        ([5, 60, -6], [8, 3, 12], LIGHT),
    ],
    'left_shin': [
        ([3.5, 40, -5.5], [11, 5, 11], STEEL),
        ([4.5, 22, -5], [9, 18, 10], CHARCOAL),
        ([4, 12, -6.5], [10, 10, 13], GUNMETAL),
        ([3, 0, -7.5], [12, 5, 15], DARK),
    ],
}

build('megatron', 'geometry.megatron', 1024, 1024, ROBOT_BONES, ROBOT_CUBES)

# ----------------------------------------------------------------- tank
TANK_BONES = [
    ('root', None, [0, 0, 0]),
    ('hull', 'root', [0, 12, 0]),
    ('tread_right', 'root', [-19, 8, 18]),
    ('tread_left', 'root', [19, 8, 18]),
    ('tread_right_front', 'tread_right', [-19, 6, -26]),
    ('tread_right_rear', 'tread_right', [-19, 6, 26]),
    ('tread_left_front', 'tread_left', [19, 6, -26]),
    ('tread_left_rear', 'tread_left', [19, 6, 26]),
    ('turret', 'hull', [0, 26, 2]),
    ('turret_barrel', 'turret', [0, 34, -10]),
]

TANK_CUBES = {
    'hull': [
        ([-15, 10, -36], [30, 12, 68], SILVER),
        ([-15, 20, -30], [30, 4, 30], LIGHT),
        ([-15, 22, -34], [30, 2, 6], RED),
        ([-15, 20, -36], [30, 2, 4], MIDGRAY),
        ([-15, 20, 22], [30, 4, 10], GUNMETAL),
        ([-15, 10, 30], [30, 8, 4], CHARCOAL),
    ],
    'tread_right': [
        ([-23, 0, -34], [8, 16, 72], DARK),
        ([-22, 2, -32], [6, 12, 68], CHARCOAL),
    ],
    'tread_left': [
        ([15, 0, -34], [8, 16, 72], DARK),
        ([16, 2, -32], [6, 12, 68], CHARCOAL),
    ],
    'tread_right_front': [([-22.5, 0, -31], [7, 12, 10], GUNMETAL)],
    'tread_right_rear': [([-22.5, 0, 21], [7, 12, 10], GUNMETAL)],
    'tread_left_front': [([15.5, 0, -31], [7, 12, 10], GUNMETAL)],
    'tread_left_rear': [([15.5, 0, 21], [7, 12, 10], GUNMETAL)],
    'turret': [
        ([-9, 24, -16], [18, 10, 26], LIGHT),
        ([-9, 24, -16], [18, 2, 6], RED),
        ([-9.8, 25, -4], [1.4, 7, 14], MIDGRAY),
        ([8.4, 25, -4], [1.4, 7, 14], MIDGRAY),
        ([-9, 24, 8], [18, 8, 2], STEEL),
        ([-3.5, 26, -16.8], [7, 6, 2], PURPLE),
    ],
    'turret_barrel': [
        ([-2.5, 31, -56], [5, 5, 46], GUNMETAL),
        ([-3.5, 30, -18], [7, 7, 10], MIDGRAY),
        ([-3, 30.5, -60], [6, 6, 6], CHARCOAL),
        ([-2, 32.5, -50], [4, 2, 20], DARKRED),
    ],
}

build('megatron_vehicle', 'geometry.megatron_vehicle', 1024, 1024, TANK_BONES, TANK_CUBES)


def kf(t, vec):
    return {str(t): {'vector': vec, 'lerp_mode': 'catmullrom'}}


def rot_track(points):
    return {'rotation': {str(t): {'vector': v, 'lerp_mode': 'catmullrom'} for t, v in points}}


def pos_track(points):
    return {'position': {str(t): {'vector': v, 'lerp_mode': 'catmullrom'} for t, v in points}}


ANIMATIONS = {
    'transform_to_vehicle': {
        'loop': 'hold_on_last_frame', 'animation_length': 1.4,
        'bones': {
            'body': pos_track([(0.0, [0, 0, 0]), (0.7, [0, -34, 0]), (1.4, [0, -34, 0])]),
            'torso': rot_track([(0.0, [0, 0, 0]), (0.7, [40, 0, 0]), (1.4, [40, 0, 0])]),
            'head': rot_track([(0.0, [0, 0, 0]), (0.7, [-30, 0, 0]), (1.4, [-30, 0, 0])]),
            'right_arm': rot_track([(0.0, [0, 0, 0]), (0.7, [0, 0, -70]), (1.4, [0, 0, -70])]),
            'left_arm': rot_track([(0.0, [0, 0, 0]), (0.7, [0, 0, 70]), (1.4, [0, 0, 70])]),
            'right_leg': rot_track([(0.0, [0, 0, 0]), (0.7, [-85, 0, 0]), (1.4, [-85, 0, 0])]),
            'left_leg': rot_track([(0.0, [0, 0, 0]), (0.7, [-85, 0, 0]), (1.4, [-85, 0, 0])]),
            'fusion_cannon': rot_track([(0.0, [0, 0, 0]), (0.7, [180, 0, 0]), (1.4, [180, 0, 0])]),
        },
    },
    'transform_to_robot': {
        'loop': 'hold_on_last_frame', 'animation_length': 1.4,
        'bones': {
            'body': pos_track([(0.0, [0, -34, 0]), (0.7, [0, 0, 0]), (1.4, [0, 0, 0])]),
            'torso': rot_track([(0.0, [40, 0, 0]), (0.7, [0, 0, 0]), (1.4, [0, 0, 0])]),
            'head': rot_track([(0.0, [-30, 0, 0]), (0.7, [0, 0, 0]), (1.4, [0, 0, 0])]),
            'right_arm': rot_track([(0.0, [0, 0, -70]), (0.7, [0, 0, 0]), (1.4, [0, 0, 0])]),
            'left_arm': rot_track([(0.0, [0, 0, 70]), (0.7, [0, 0, 0]), (1.4, [0, 0, 0])]),
            'right_leg': rot_track([(0.0, [-85, 0, 0]), (0.7, [0, 0, 0]), (1.4, [0, 0, 0])]),
            'left_leg': rot_track([(0.0, [-85, 0, 0]), (0.7, [0, 0, 0]), (1.4, [0, 0, 0])]),
            'fusion_cannon': rot_track([(0.0, [180, 0, 0]), (0.7, [0, 0, 0]), (1.4, [0, 0, 0])]),
        },
    },
    'idle': {
        'loop': True, 'animation_length': 3.2,
        'bones': {
            'torso': pos_track([(0.0, [0, 0, 0]), (1.6, [0, 1.4, 0]), (3.2, [0, 0, 0])]),
            'right_arm': rot_track([(0.0, [0, 0, 2.5]), (1.6, [0, 0, 4.5]), (3.2, [0, 0, 2.5])]),
            'left_arm': rot_track([(0.0, [0, 0, -2.5]), (1.6, [0, 0, -4.5]), (3.2, [0, 0, -2.5])]),
        },
    },
    'walk': {
        'loop': True, 'animation_length': 1.6,
        'bones': {
            'body': pos_track([(0.0, [0, 0, 0]), (0.4, [0, -2.4, 0]), (0.8, [0, 0, 0]),
                               (1.2, [0, -2.4, 0]), (1.6, [0, 0, 0])]),
            'torso': rot_track([(0.0, [0, -5, 0]), (0.8, [0, 5, 0]), (1.6, [0, -5, 0])]),
            'right_leg': rot_track([(0.0, [-32, 0, 0]), (0.4, [0, 0, 0]), (0.8, [30, 0, 0]),
                                    (1.2, [0, 0, 0]), (1.6, [-32, 0, 0])]),
            'right_shin': rot_track([(0.0, [10, 0, 0]), (0.4, [4, 0, 0]), (0.8, [26, 0, 0]),
                                     (1.2, [4, 0, 0]), (1.6, [10, 0, 0])]),
            'left_leg': rot_track([(0.0, [30, 0, 0]), (0.4, [0, 0, 0]), (0.8, [-32, 0, 0]),
                                   (1.2, [0, 0, 0]), (1.6, [30, 0, 0])]),
            'left_shin': rot_track([(0.0, [26, 0, 0]), (0.4, [4, 0, 0]), (0.8, [10, 0, 0]),
                                    (1.2, [4, 0, 0]), (1.6, [26, 0, 0])]),
            'right_arm': rot_track([(0.0, [22, 0, 2]), (0.8, [-24, 0, 2]), (1.6, [22, 0, 2])]),
            'left_arm': rot_track([(0.0, [-24, 0, -2]), (0.8, [22, 0, -2]), (1.6, [-24, 0, -2])]),
        },
    },
    'attack_right': {
        'loop': False, 'animation_length': 0.72,
        'bones': {
            'body': rot_track([(0.0, [0, 0, 0]), (0.2, [0, 14, 0]), (0.38, [0, -10, 0]), (0.72, [0, 0, 0])]),
            'right_arm': rot_track([(0.0, [0, 0, 0]), (0.2, [38, -20, 15]), (0.38, [-98, 15, -10]),
                                    (0.72, [0, 0, 0])]),
            'right_forearm': rot_track([(0.0, [0, 0, 0]), (0.2, [-30, 0, 0]), (0.38, [-15, 0, 0]),
                                        (0.72, [0, 0, 0])]),
        },
    },
    'attack_left': {
        'loop': False, 'animation_length': 0.72,
        'bones': {
            'body': rot_track([(0.0, [0, 0, 0]), (0.2, [0, -14, 0]), (0.38, [0, 10, 0]), (0.72, [0, 0, 0])]),
            'left_arm': rot_track([(0.0, [0, 0, 0]), (0.2, [38, 20, -15]), (0.38, [-98, -15, 10]),
                                   (0.72, [0, 0, 0])]),
            'left_forearm': rot_track([(0.0, [0, 0, 0]), (0.2, [-30, 0, 0]), (0.38, [-15, 0, 0]),
                                       (0.72, [0, 0, 0])]),
        },
    },
    'stance_melee': {
        'loop': True, 'animation_length': 1.0,
        'bones': {
            'torso': rot_track([(0.0, [6, 0, 0]), (0.5, [8, 0, 0]), (1.0, [6, 0, 0])]),
            'right_arm': rot_track([(0.0, [-95, -25, -20]), (0.5, [-92, -28, -22]), (1.0, [-95, -25, -20])]),
            'right_forearm': rot_track([(0.0, [-95, 0, 0]), (0.5, [-90, 0, 0]), (1.0, [-95, 0, 0])]),
            'left_arm': rot_track([(0.0, [-95, 25, 20]), (0.5, [-92, 28, 22]), (1.0, [-95, 25, 20])]),
            'left_forearm': rot_track([(0.0, [-95, 0, 0]), (0.5, [-90, 0, 0]), (1.0, [-95, 0, 0])]),
        },
    },
    'stance_ranged': {
        'loop': True, 'animation_length': 1.0,
        'bones': {
            'torso': rot_track([(0.0, [0, -8, 0]), (0.5, [0, -6, 0]), (1.0, [0, -8, 0])]),
            'right_arm': rot_track([(0.0, [-92, -6, 0]), (0.5, [-90, -6, 0]), (1.0, [-92, -6, 0])]),
            'right_forearm': rot_track([(0.0, [-8, 0, 0]), (0.5, [-6, 0, 0]), (1.0, [-8, 0, 0])]),
            'left_arm': rot_track([(0.0, [-30, 20, 18]), (0.5, [-28, 22, 20]), (1.0, [-30, 20, 18])]),
            'left_forearm': rot_track([(0.0, [-60, 0, 0]), (0.5, [-58, 0, 0]), (1.0, [-60, 0, 0])]),
        },
    },
    'shoot': {
        'loop': False, 'animation_length': 0.5,
        'bones': {
            'right_arm': rot_track([(0.0, [-92, -6, 0]), (0.12, [-72, -6, 0]), (0.5, [-92, -6, 0])]),
            'right_forearm': rot_track([(0.0, [-8, 0, 0]), (0.12, [-4, 0, 0]), (0.5, [-8, 0, 0])]),
        },
    },
}

with open(os.path.join(ROOT, 'animations', 'megatron.animation.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump({'format_version': '1.8.0', 'animations': ANIMATIONS}, f, indent=2, ensure_ascii=False)
    f.write('\n')
print('written megatron.animation.json')

# ----------------------------------------------------------------- laser_red
laser_blue = json.load(open(os.path.join(ROOT, 'geo', 'laser_blue.geo.json'), encoding='utf-8'))
with open(os.path.join(ROOT, 'geo', 'laser_red.geo.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(laser_blue, f, indent=2, ensure_ascii=False)
    f.write('\n')

img = Image.open(os.path.join(ROOT, 'textures', 'entity', 'laser_blue.png')).convert('RGBA')
px = img.load()
for y in range(img.height):
    for x in range(img.width):
        r, g, b, a = px[x, y]
        if a == 0:
            continue
        lum = max(r, g, b) / 255.0
        px[x, y] = (min(255, int(90 + 165 * lum)), int(18 * lum), int(24 * lum + 30 * (1 - lum)), a)
img.save(os.path.join(ROOT, 'textures', 'entity', 'laser_red.png'))
print('written laser_red')
