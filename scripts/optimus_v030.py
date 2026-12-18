#!/usr/bin/env python3
"""Optimus Prime v0.3.0 rework: player-model proportions (x4 = 8 blocks) using the
G1 community skin as base + 3D attachments (mask, crest, ears, smokestacks,
chest windows, grill, leg wheels). Rebuilds vehicle, trailer, animations,
fp_arms UVs, and transformers.json entry."""
import json
import math
import os
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(__file__), '..',
                    'src', 'main', 'resources', 'assets', 'transformers_g1')
GEO_DIR = os.path.join(ROOT, 'geo')
ANIM_DIR = os.path.join(ROOT, 'animations')
TEX_DIR = os.path.join(ROOT, 'textures', 'entity')
DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'src', 'main', 'resources',
                        'data', 'transformers_g1')

SKIN_PATH = '/tmp/agent-files/session-uploads-87176bb1/01a2859a-31df-7621-aee1-ebd56d53a1da/G1-Optimus-Prime-The-Transformers-Season-1-C-01-Orion-Pax-Transformers-Primax-1984-on-planetminecraft-com.png'
TEX = 512

# ---------------------------------------------------------------- packing


class Guillotine:
    def __init__(self):
        self.free = [(0, 0, TEX, TEX)]

    def carve(self, x, y, w, h):
        result = []
        for fx, fy, fw, fh in self.free:
            if x + w <= fx or fx + fw <= x or y + h <= fy or fy + fh <= y:
                result.append((fx, fy, fw, fh))
                continue
            if fx < x:
                result.append((fx, fy, x - fx, fh))
            if x + w < fx + fw:
                result.append((x + w, fy, fx + fw - x - w, fh))
            mid_x, mid_x2 = max(fx, x), min(fx + fw, x + w)
            if mid_x2 > mid_x:
                if fy < y:
                    result.append((mid_x, fy, mid_x2 - mid_x, y - fy))
                if y + h < fy + fh:
                    result.append((mid_x, y + h, mid_x2 - mid_x, fy + fh - y - h))
        self.free = result

    def alloc(self, w, h):
        w, h = max(4, math.ceil(w)), max(4, math.ceil(h))
        best = None
        for fx, fy, fw, fh in self.free:
            if fw >= w and fh >= h:
                waste = fw * fh - w * h
                if best is None or waste < best[0]:
                    best = (waste, fx, fy, fw, fh)
        if best is None:
            raise RuntimeError('no UV space for %dx%d' % (w, h))
        _, x, y, fw, fh = best
        self.free.remove((x, y, fw, fh))
        if fw - w > 0:
            self.free.append((x + w, y, fw - w, h))
        if fh - h > 0:
            self.free.append((x, y + h, fw, fh - h))
        return (x, y)


def box_rect(u, v, w, h, d):
    return (u, v, 2 * (w + d), d + h)


def cube(origin, size, uv, rotation=None, mirror=False):
    c = {'origin': list(origin), 'size': list(size), 'uv': [uv[0], uv[1]]}
    if rotation is not None:
        c['rotation'] = list(rotation)
    if mirror:
        c['mirror'] = True
    return c


def bone(name, parent, pivot, cubes=None):
    b = {'name': name}
    if parent:
        b['parent'] = parent
    b['pivot'] = list(pivot)
    if cubes:
        b['cubes'] = cubes
    return b


# ---------------------------------------------------------------- painting


def gradient(dr, rx, ry, rw, rh, base, dark, light):
    for y in range(max(0, ry), max(0, ry) + max(0, rh)):
        t = (y - ry) / max(1, rh - 1)
        k = 1.10 - 0.22 * t
        c = tuple(min(255, max(0, int(ch * k))) for ch in base) + (255,)
        dr.line([(rx, y), (rx + rw - 1, y)], fill=c)
    if rw >= 2 and rh >= 2:
        dr.rectangle([rx, ry, rx + rw - 1, ry + rh - 1], outline=dark + (255,), width=1)
        dr.line([(rx + 1, ry + 1), (rx + rw - 2, ry + 1)], fill=light + (255,))


def paint_box(dr, u, v, w, h, d, front, top, side, back=None):
    bottom = tuple(int(ch * 0.5) for ch in top)
    paint = [
        (u + d, v, w, d, top),
        (u + d + w, v, w, d, bottom),
        (u, v + d, d, h, side),
        (u + d, v + d, w, h, front),
        (u + d + w, v + d, d, h, side),
        (u + 2 * d + w, v + d, w, h, back or tuple(int(ch * 0.8) for ch in front)),
    ]
    for rx, ry, rw, rh, col in paint:
        gradient(dr, rx, ry, rw, rh, col,
                 tuple(int(ch * 0.62) for ch in col),
                 tuple(min(255, int(ch * 1.18)) for ch in col))


# ---------------------------------------------------------------- textures

img = Image.new('RGBA', (TEX, TEX), (0, 0, 0, 0))
skin = Image.open(SKIN_PATH).convert('RGBA')
img.paste(skin.resize((256, 256), Image.NEAREST), (0, 0))
dr = ImageDraw.Draw(img)

pack = Guillotine()
BASE_RECTS = [
    (0, 0, 128, 64),      # head
    (64, 64, 96, 64),     # body
    (160, 64, 64, 64),    # right arm
    (0, 64, 64, 64),      # right leg
    (128, 192, 64, 64),   # left arm
    (64, 192, 64, 64),    # left leg
]
for r in BASE_RECTS:
    pack.carve(*r)

# ---------------------------------------------------------------- robot geo

SILVER = (216, 222, 232)
SILVER_D = (150, 156, 168)
GLASS_BLUE = (86, 150, 232)
GLASS_D = (44, 84, 160)
GUNMETAL = (66, 70, 82)
GUNMETAL_L = (108, 114, 128)
TIRE = (30, 30, 34)
TIRE_L = (70, 70, 78)
HUB = (168, 172, 182)
RED = (198, 40, 44)
RED_L = (240, 110, 100)

extra_uvs = {}


def alloc_extra(key, w, h, d):
    x, y = pack.alloc(2 * (w + d), d + h)
    extra_uvs[key] = (x, y)
    return (x, y)


alloc_extra('belt', 34, 5, 18)
alloc_extra('window_r', 12, 14, 2)
alloc_extra('window_l', 12, 14, 2)
alloc_extra('grill', 12, 14, 2)
alloc_extra('crest', 8, 5, 26)
alloc_extra('mask', 22, 10, 3)
alloc_extra('ear', 3, 14, 20)
alloc_extra('pad', 20, 6, 20)
alloc_extra('stack', 6, 56, 6)
alloc_extra('cap', 8, 4, 8)
alloc_extra('wheel', 5, 20, 22)
alloc_extra('fore', 16, 24, 16)
alloc_extra('hand', 14, 6, 18)

robot_geo = {
    'format_version': '1.12.0',
    'minecraft:geometry': [{
        'description': {
            'identifier': 'geometry.optimus_prime',
            'texture_width': TEX,
            'texture_height': TEX,
            'visible_bounds_width': 5.0,
            'visible_bounds_height': 9.0,
            'visible_bounds_offset': [0, 4.0, 0],
        },
        'bones': [
            bone('root', None, [0, 0, 0]),
            bone('body', 'root', [0, 96, 0], [
                cube((-16, 48, -8), (32, 48, 16), (64, 64)),
                cube((-17, 46, -9), (34, 5, 18), extra_uvs['belt']),
                cube((-14, 76, -11), (12, 14, 2), extra_uvs['window_r']),
                cube((2, 76, -11), (12, 14, 2), extra_uvs['window_l']),
                cube((-6, 60, -11), (12, 14, 2), extra_uvs['grill']),
            ]),
            bone('head', 'body', [0, 96, 0], [
                cube((-16, 96, -16), (32, 32, 32), (0, 0)),
            ]),
            bone('head_crest', 'head', [0, 128, 0], [
                cube((-4, 127, -13), (8, 5, 26), extra_uvs['crest']),
            ]),
            bone('mask', 'head', [0, 104, 0], [
                cube((-11, 100, -19), (22, 10, 3), extra_uvs['mask']),
            ]),
            bone('ear_right', 'head', [-16, 112, 0], [
                cube((-19, 104, -10), (3, 14, 20), extra_uvs['ear']),
            ]),
            bone('ear_left', 'head', [16, 112, 0], [
                cube((16, 104, -10), (3, 14, 20), extra_uvs['ear'], mirror=True),
            ]),
            bone('smokestack_right', 'body', [-24, 64, 0], [
                cube((-27, 60, 2), (6, 56, 6), extra_uvs['stack']),
                cube((-28, 116, 1), (8, 4, 8), extra_uvs['cap']),
            ]),
            bone('smokestack_left', 'body', [24, 64, 0], [
                cube((21, 60, 2), (6, 56, 6), extra_uvs['stack'], mirror=True),
                cube((20, 116, 1), (8, 4, 8), extra_uvs['cap'], mirror=True),
            ]),
            bone('right_arm', 'body', [-24, 88, 0], [
                cube((-32, 72, -8), (16, 24, 16), (160, 64)),
                cube((-34, 94, -10), (20, 6, 20), extra_uvs['pad']),
            ]),
            bone('right_forearm', 'right_arm', [-24, 72, 0], [
                cube((-32, 48, -8), (16, 24, 16), extra_uvs['fore']),
                cube((-31, 42, -9), (14, 6, 18), extra_uvs['hand']),
            ]),
            bone('left_arm', 'body', [24, 88, 0], [
                cube((16, 72, -8), (16, 24, 16), (128, 192), mirror=True),
                cube((14, 94, -10), (20, 6, 20), extra_uvs['pad'], mirror=True),
            ]),
            bone('left_forearm', 'left_arm', [24, 72, 0], [
                cube((16, 48, -8), (16, 24, 16), extra_uvs['fore'], mirror=True),
                cube((17, 42, -9), (14, 6, 18), extra_uvs['hand'], mirror=True),
            ]),
            bone('right_leg', 'body', [-8, 48, 0], [
                cube((-16, 0, -8), (16, 48, 16), (0, 64)),
                cube((-21, 10, -11), (5, 20, 22), extra_uvs['wheel']),
            ]),
            bone('left_leg', 'body', [8, 48, 0], [
                cube((0, 0, -8), (16, 48, 16), (64, 192), mirror=True),
                cube((16, 10, -11), (5, 20, 22), extra_uvs['wheel'], mirror=True),
            ]),
        ],
    }],
}

with open(os.path.join(GEO_DIR, 'optimus_prime.geo.json'), 'w', encoding='utf-8') as f:
    json.dump(robot_geo, f, indent=2, ensure_ascii=False)
    f.write('\n')

# paint extras
BLUE = (44, 50, 96)
BLUE_L = (78, 88, 150)


def paint_detail(key, front, top, side):
    u, v = extra_uvs[key]
    w, h, d = {
        'belt': (34, 5, 18), 'window_r': (12, 14, 2), 'window_l': (12, 14, 2),
        'grill': (12, 14, 2), 'crest': (8, 5, 26), 'mask': (22, 10, 3),
        'ear': (3, 14, 20), 'pad': (20, 6, 20), 'stack': (6, 56, 6),
        'cap': (8, 4, 8), 'wheel': (5, 20, 22), 'fore': (16, 24, 16),
        'hand': (14, 6, 18),
    }[key]
    paint_box(dr, u, v, w, h, d, front, top, side)


paint_detail('belt', (54, 58, 76), (70, 74, 94), (40, 44, 58))
paint_detail('window_r', GLASS_BLUE, GLASS_D, GLASS_D)
paint_detail('window_l', GLASS_BLUE, GLASS_D, GLASS_D)
paint_detail('grill', SILVER, SILVER_D, SILVER_D)
paint_detail('crest', BLUE, BLUE, BLUE_L)
paint_detail('mask', SILVER, SILVER, SILVER_D)
paint_detail('ear', SILVER, SILVER_D, SILVER_D)
paint_detail('pad', RED, RED, RED_L)
paint_detail('stack', GUNMETAL, GUNMETAL_L, (52, 56, 66))
paint_detail('cap', GUNMETAL_L, (130, 136, 150), GUNMETAL)
paint_detail('wheel', TIRE, TIRE, TIRE_L)
paint_detail('fore', BLUE, BLUE_L, (36, 40, 78))
paint_detail('hand', (150, 154, 164), (188, 192, 200), (110, 114, 124))

# window shine + grill bars + mask seam + wheel hubs
for key in ('window_r', 'window_l'):
    u, v = extra_uvs[key]
    fx, fy = u + 2, v + 2
    dr.line([(fx + 1, fy + 12), (fx + 10, fy + 2)], fill=(190, 226, 255, 255), width=1)
    dr.rectangle([fx - 1, fy - 1, fx + 12, fy + 13], outline=(230, 236, 244, 255), width=1)
u, v = extra_uvs['grill']
fx, fy = u + 2, v + 2
for i in range(4):
    dr.line([(fx + 2 + i * 3, fy), (fx + 2 + i * 3, fy + 13)], fill=(120, 126, 138, 255), width=1)
u, v = extra_uvs['mask']
fx, fy = u + 3, v + 3
dr.line([(fx, fy + 7), (fx + 20, fy + 7)], fill=(150, 156, 168, 255), width=1)
for key in ('wheel',):
    u, v = extra_uvs[key]
    for (rx, ry) in [(u, v + 22), (u + 27, v + 22)]:
        dr.rectangle([rx + 1, ry + 6, rx + 4, ry + 14], fill=HUB + (255,))
        dr.rectangle([rx + 2, ry + 8, rx + 3, ry + 12], fill=TIRE + (255,))

img.save(os.path.join(TEX_DIR, 'optimus_prime.png'))

# emissive: eyes from the skin's face region
face = img.crop((32, 32, 64, 64))
em = Image.new('RGBA', (TEX, TEX), (0, 0, 0, 0))
ep = em.load()
fp_ = face.load()
for y in range(32):
    for x in range(32):
        r, g, b, a = fp_[x, y]
        if a > 0 and b > 120 and b > r + 25 and b > g + 15:
            ep[32 + x, 32 + y] = (255, 255, 255, 255)
em.save(os.path.join(TEX_DIR, 'optimus_prime_emissive.png'))

# ---------------------------------------------------------------- fp arms

fp_geo_path = os.path.join(GEO_DIR, 'fp_arms_optimus_prime.geo.json')
with open(fp_geo_path, encoding='utf-8') as f:
    fp_geo = json.load(f)
fp_geo['minecraft:geometry'][0]['description']['texture_width'] = TEX
fp_geo['minecraft:geometry'][0]['description']['texture_height'] = TEX
fp_uv = []
for entry in fp_geo['minecraft:geometry']:
    for b in entry['bones']:
        for c in b.get('cubes', []):
            w, h, d = [max(1, math.ceil(abs(x))) for x in c['size']]
            u, v = pack.alloc(2 * (w + d), d + h)
            c['uv'] = [u, v]
            fp_uv.append((u, v, w, h, d))
with open(fp_geo_path, 'w', encoding='utf-8') as f:
    json.dump(fp_geo, f, indent=2, ensure_ascii=False)
    f.write('\n')

FP_BLUE = (46, 52, 118)
FP_SILVER = (170, 176, 188)
FP_RED = (198, 40, 44)
for (u, v, w, h, d) in fp_uv:
    if (w, h, d) == (13, 21, 14):
        paint_box(dr, u, v, w, h, d, FP_BLUE, BLUE_L, (36, 40, 92))
        fx, fy = u + d, v + d
        dr.line([(fx + 1, fy + 3), (fx + w - 2, fy + 3)], fill=FP_RED + (255,), width=1)
    elif (w, h, d) == (9, 9, 10):
        paint_box(dr, u, v, w, h, d, FP_SILVER, (200, 206, 216), (128, 134, 146))
    elif (w, h, d) == (14, 3, 14) or (w, h, d) == (14, 2, 14):
        paint_box(dr, u, v, w, h, d, FP_RED, RED_L, (150, 28, 32))
    else:
        paint_box(dr, u, v, w, h, d, FP_SILVER, (200, 206, 216), (128, 134, 146))

# ---------------------------------------------------------------- vehicle

img_v = Image.new('RGBA', (TEX, TEX), (0, 0, 0, 0))
drv = ImageDraw.Draw(img_v)
pack_v = Guillotine()
vu = {}


def valloc(key, w, h, d):
    x, y = pack_v.alloc(2 * (w + d), d + h)
    vu[key] = (x, y)


CAB = (196, 44, 44)
CAB_L = (238, 108, 96)
CAB_D = (140, 24, 28)
CHASSIS = (52, 54, 62)
CHASSIS_L = (86, 90, 102)
GLASS_V = (40, 68, 120)
GLASS_V_L = (110, 160, 226)
CHROME = (206, 212, 222)
CHROME_L = (238, 242, 248)
STACKV = (70, 74, 84)
TANK = (122, 128, 140)
VTIRE = (26, 26, 30)
VHUB = (160, 164, 174)

valloc('frame', 32, 4, 80)
valloc('tank', 4, 10, 22)
valloc('cab', 40, 32, 28)
valloc('roof', 36, 3, 24)
valloc('windshield', 32, 12, 2)
valloc('side_window', 2, 10, 14)
valloc('grill_v', 26, 10, 3)
valloc('bumper', 38, 5, 4)
valloc('headlight', 6, 4, 2)
valloc('fender', 4, 4, 18)
valloc('stack_v', 5, 34, 5)
valloc('cap_v', 7, 3, 7)
valloc('vtire', 5, 14, 14)
valloc('taillight', 4, 3, 2)

vehicle_geo = {
    'format_version': '1.12.0',
    'minecraft:geometry': [{
        'description': {
            'identifier': 'geometry.optimus_prime_vehicle',
            'texture_width': TEX,
            'texture_height': TEX,
            'visible_bounds_width': 6.0,
            'visible_bounds_height': 3.0,
            'visible_bounds_offset': [0, 1.3, 0],
        },
        'bones': [
            bone('root', None, [0, 0, 0]),
            bone('truck_chassis', 'root', [0, 8, 0], [
                cube((-16, 2, -40), (32, 4, 80), vu['frame']),
                cube((-18, 8, -12), (4, 10, 22), vu['tank']),
                cube((14, 8, -12), (4, 10, 22), vu['tank'], mirror=True),
                cube((-14, 3, 40), (28, 4, 2), vu['taillight']),
                cube((-12, 8, 40), (5, 3, 2), vu['taillight']),
                cube((7, 8, 40), (5, 3, 2), vu['taillight']),
            ]),
            bone('truck_cab', 'root', [0, 8, -30], [
                cube((-20, 6, -40), (40, 32, 28), vu['cab']),
                cube((-18, 38, -38), (36, 3, 24), vu['roof']),
                cube((-16, 26, -43), (32, 12, 2), vu['windshield']),
                cube((-23, 26, -38), (2, 10, 14), vu['side_window']),
                cube((21, 26, -38), (2, 10, 14), vu['side_window'], mirror=True),
                cube((-13, 12, -43), (26, 10, 3), vu['grill_v']),
                cube((-19, 1, -45), (38, 5, 4), vu['bumper']),
                cube((-18, 13, -44), (6, 4, 2), vu['headlight']),
                cube((12, 13, -44), (6, 4, 2), vu['headlight']),
                cube((-22, 14, -42), (4, 4, 18), vu['fender']),
                cube((18, 14, -42), (4, 4, 18), vu['fender'], mirror=True),
            ]),
            bone('truck_smokestack_right', 'truck_cab', [17, 8, -16], [
                cube((15, 6, -19), (5, 34, 5), vu['stack_v']),
                cube((14, 40, -20), (7, 3, 7), vu['cap_v']),
            ]),
            bone('truck_smokestack_left', 'truck_cab', [-17, 8, -16], [
                cube((-20, 6, -19), (5, 34, 5), vu['stack_v'], mirror=True),
                cube((-21, 40, -20), (7, 3, 7), vu['cap_v'], mirror=True),
            ]),
            bone('wheel_front_right', 'root', [18, 7, -31], [
                cube((16, 0, -38), (5, 14, 14), vu['vtire']),
            ]),
            bone('wheel_front_left', 'root', [-18, 7, -31], [
                cube((-21, 0, -38), (5, 14, 14), vu['vtire'], mirror=True),
            ]),
            bone('wheel_mid_right', 'root', [18, 7, -1], [
                cube((16, 0, -8), (5, 14, 14), vu['vtire']),
            ]),
            bone('wheel_mid_left', 'root', [-18, 7, -1], [
                cube((-21, 0, -8), (5, 14, 14), vu['vtire'], mirror=True),
            ]),
            bone('wheel_rear_right', 'root', [18, 7, 29], [
                cube((16, 0, 22), (5, 14, 14), vu['vtire']),
            ]),
            bone('wheel_rear_left', 'root', [-18, 7, 29], [
                cube((-21, 0, 22), (5, 14, 14), vu['vtire'], mirror=True),
            ]),
        ],
    }],
}

with open(os.path.join(GEO_DIR, 'optimus_prime_vehicle.geo.json'), 'w', encoding='utf-8') as f:
    json.dump(vehicle_geo, f, indent=2, ensure_ascii=False)
    f.write('\n')


def vpaint(key, front, top, side):
    u, v = vu[key]
    w, h, d = {
        'frame': (32, 4, 80), 'tank': (4, 10, 22), 'cab': (40, 32, 28),
        'roof': (36, 3, 24), 'windshield': (32, 12, 2), 'side_window': (2, 10, 14),
        'grill_v': (26, 10, 3), 'bumper': (38, 5, 4), 'headlight': (6, 4, 2),
        'fender': (4, 4, 18), 'stack_v': (5, 34, 5), 'cap_v': (7, 3, 7),
        'vtire': (5, 14, 14), 'taillight': (4, 3, 2),
    }[key]
    paint_box(drv, u, v, w, h, d, front, top, side)


vpaint('frame', CHASSIS, CHASSIS_L, (40, 42, 50))
vpaint('tank', TANK, (150, 156, 168), (92, 98, 110))
vpaint('cab', CAB, CAB_L, CAB_D)
vpaint('roof', CAB_D, CAB, (110, 20, 24))
vpaint('windshield', GLASS_V, GLASS_V_L, (28, 48, 88))
vpaint('side_window', GLASS_V, GLASS_V_L, (28, 48, 88))
vpaint('grill_v', CHROME, CHROME_L, (150, 156, 168))
vpaint('bumper', CHROME, CHROME_L, (150, 156, 168))
vpaint('headlight', (255, 240, 170), (255, 250, 210), (200, 180, 110))
vpaint('fender', CAB, CAB_L, CAB_D)
vpaint('stack_v', STACKV, (104, 110, 122), (52, 56, 66))
vpaint('cap_v', (104, 110, 122), (130, 136, 148), STACKV)
vpaint('vtire', VTIRE, VTIRE, (48, 48, 56))
vpaint('taillight', (255, 40, 40), (255, 110, 100), (170, 20, 20))

# grill bars + windshield shine + cab stripe + wheel hubs
u, v = vu['grill_v']
fx, fy = u + 3, v + 3
for i in range(5):
    dr_line = drv.line([(fx + i * 4, fy), (fx + i * 4, fy + 9)], fill=(120, 126, 138, 255), width=1)
u, v = vu['windshield']
fx, fy = u + 2, v + 2
drv.line([(fx + 2, fy + 10), (fx + 24, fy)], fill=GLASS_V_L + (255,), width=2)
u, v = vu['cab']
fx, fy = u + 28, v + 28
drv.line([(fx, fy + 1), (fx + 40, fy + 1)], fill=(230, 226, 210, 255), width=2)
for key in ('vtire',):
    u, v = vu[key]
    for (rx, ry) in [(u, v + 14), (u + 19, v + 14)]:
        drv.rectangle([rx + 1, ry + 4, rx + 4, ry + 10], fill=VHUB + (255,))

img_v.save(os.path.join(TEX_DIR, 'optimus_prime_vehicle.png'))

em_v = Image.new('RGBA', (TEX, TEX), (0, 0, 0, 0))
evp = em_v.load()
ivp = img_v.load()
for y in range(TEX):
    for x in range(TEX):
        r, g, b, a = ivp[x, y]
        if a > 0 and ((r > 230 and g > 210 and b < 200) or (r > 230 and g < 90 and b < 90)):
            evp[x, y] = (255, 255, 255, 255)
em_v.save(os.path.join(TEX_DIR, 'optimus_prime_vehicle_emissive.png'))

# ---------------------------------------------------------------- trailer

img_t = Image.new('RGBA', (TEX, TEX), (0, 0, 0, 0))
drt = ImageDraw.Draw(img_t)
pack_t = Guillotine()
tu = {}


def talloc(key, w, h, d):
    x, y = pack_t.alloc(2 * (w + d), d + h)
    tu[key] = (x, y)


TBODY = (216, 220, 226)
TBODY_L = (238, 240, 244)
TBODY_D = (150, 156, 166)
TSTRIPE = (36, 52, 132)
TRIB = (128, 134, 146)
TFRAME = (58, 60, 68)
TTIRE = (28, 28, 32)

talloc('tbody', 42, 38, 152)
talloc('door', 30, 22, 6)
talloc('under', 36, 6, 144)
talloc('rib', 2, 34, 4)
talloc('roof_rib', 38, 2, 8)
talloc('gear', 4, 12, 4)
talloc('ttire', 7, 14, 14)
talloc('mudflap', 8, 10, 2)
talloc('front_plate', 30, 6, 3)

trailer_geo = {
    'format_version': '1.12.0',
    'minecraft:geometry': [{
        'description': {
            'identifier': 'geometry.trailer',
            'texture_width': TEX,
            'texture_height': TEX,
            'visible_bounds_width': 12.0,
            'visible_bounds_height': 4.0,
            'visible_bounds_offset': [0, 1.6, 0],
        },
        'bones': [
            bone('root', None, [0, 0, 0]),
            bone('trailer_body', 'root', [0, 33, 0], [
                cube((-21, 14, -76), (42, 38, 152), tu['tbody']),
                cube((-15, 26, -81), (30, 22, 6), tu['door']),
                cube((-18, 8, -72), (36, 6, 144), tu['under']),
                cube((-17, 14, -79), (30, 6, 3), tu['front_plate']),
            ]),
            bone('rib_rear', 'trailer_body', [0, 33, 70], [
                cube((-23, 16, 68), (2, 34, 4), tu['rib']),
                cube((21, 16, 68), (2, 34, 4), tu['rib'], mirror=True),
            ]),
            bone('rib_mid', 'trailer_body', [0, 33, 0], [
                cube((-23, 16, -2), (2, 34, 4), tu['rib']),
                cube((21, 16, -2), (2, 34, 4), tu['rib'], mirror=True),
            ]),
            bone('rib_front', 'trailer_body', [0, 33, -60], [
                cube((-23, 16, -62), (2, 34, 4), tu['rib']),
                cube((21, 16, -62), (2, 34, 4), tu['rib'], mirror=True),
            ]),
            bone('roof_rib_rear', 'trailer_body', [0, 54, 40], [
                cube((-19, 52, 36), (38, 2, 8), tu['roof_rib']),
            ]),
            bone('roof_rib_front', 'trailer_body', [0, 54, -40], [
                cube((-19, 52, -44), (38, 2, 8), tu['roof_rib']),
            ]),
            bone('landing_gear_right', 'trailer_body', [-15, 6, -56], [
                cube((-17, 0, -56), (4, 12, 4), tu['gear']),
            ]),
            bone('landing_gear_left', 'trailer_body', [15, 6, -56], [
                cube((13, 0, -56), (4, 12, 4), tu['gear']),
            ]),
            bone('mudflap_right', 'trailer_body', [-13, 5, 62], [
                cube((-19, 0, 62), (8, 10, 2), tu['mudflap']),
            ]),
            bone('mudflap_left', 'trailer_body', [13, 5, 62], [
                cube((11, 0, 62), (8, 10, 2), tu['mudflap'], mirror=True),
            ]),
            bone('trailer_wheel_front_right', 'trailer_body', [-19, 7, 35], [
                cube((-23, 0, 35), (7, 14, 14), tu['ttire']),
            ]),
            bone('trailer_wheel_front_left', 'trailer_body', [19, 7, 35], [
                cube((16, 0, 35), (7, 14, 14), tu['ttire'], mirror=True),
            ]),
            bone('trailer_wheel_rear_right', 'trailer_body', [-19, 7, 53], [
                cube((-23, 0, 53), (7, 14, 14), tu['ttire']),
            ]),
            bone('trailer_wheel_rear_left', 'trailer_body', [19, 7, 53], [
                cube((16, 0, 53), (7, 14, 14), tu['ttire'], mirror=True),
            ]),
        ],
    }],
}

with open(os.path.join(GEO_DIR, 'trailer.geo.json'), 'w', encoding='utf-8') as f:
    json.dump(trailer_geo, f, indent=2, ensure_ascii=False)
    f.write('\n')


def tpaint(key, front, top, side):
    u, v = tu[key]
    w, h, d = {
        'tbody': (42, 38, 152), 'door': (30, 22, 6), 'under': (36, 6, 144),
        'rib': (2, 34, 4), 'roof_rib': (38, 2, 8), 'gear': (4, 12, 4),
        'ttire': (7, 14, 14), 'mudflap': (8, 10, 2), 'front_plate': (30, 6, 3),
    }[key]
    paint_box(drt, u, v, w, h, d, front, top, side)


tpaint('tbody', TBODY, TBODY_L, TBODY_D)
tpaint('door', TBODY_D, TBODY, (120, 126, 136))
tpaint('under', TFRAME, (78, 80, 90), (44, 46, 54))
tpaint('rib', TRIB, (160, 166, 176), (100, 106, 116))
tpaint('roof_rib', TRIB, (160, 166, 176), (100, 106, 116))
tpaint('gear', TFRAME, (80, 82, 92), (44, 46, 54))
tpaint('ttire', TTIRE, TTIRE, (50, 50, 58))
tpaint('mudflap', (24, 24, 26), (40, 40, 44), (16, 16, 18))
tpaint('front_plate', TFRAME, (80, 82, 92), (44, 46, 54))

u, v = tu['tbody']
fx, fy = u + 152, v + 152
drt.line([(fx, fy + 6), (fx + 42, fy + 6)], fill=TSTRIPE + (255,), width=4)
drt.line([(fx, fy + 32), (fx + 42, fy + 32)], fill=TSTRIPE + (255,), width=2)
u, v = tu['door']
fx, fy = u + 6, v + 6
drt.rectangle([fx, fy, fx + 29, fy + 21], outline=(110, 116, 128, 255), width=1)
drt.line([(fx + 14, fy), (fx + 14, fy + 21)], fill=(110, 116, 128, 255), width=1)

img_t.save(os.path.join(TEX_DIR, 'trailer.png'))

# ---------------------------------------------------------------- animations


def kfs(pts):
    return {str(t): {'vector': list(v), 'lerp_mode': 'catmullrom'} for t, v in pts}


anim = {
    'format_version': '1.8.0',
    'animations': {
        'transform_to_vehicle': {
            'loop': 'hold_on_last_frame',
            'animation_length': 1.6,
            'bones': {
                'root': {
                    'scale': kfs([(0.0, (1, 1, 1)), (0.7, (0.6, 0.6, 0.6)), (1.6, (0.35, 0.35, 0.35))]),
                    'position': kfs([(0.0, (0, 0, 0)), (1.6, (0, -10, 0))]),
                },
                'head': {
                    'position': kfs([(0.0, (0, 0, 0)), (0.6, (0, -34, 0))]),
                },
                'right_arm': {'rotation': kfs([(0.0, (0, 0, 0)), (0.8, (-170, 0, 0))])},
                'left_arm': {'rotation': kfs([(0.0, (0, 0, 0)), (0.8, (-170, 0, 0))])},
                'right_forearm': {'rotation': kfs([(0.0, (0, 0, 0)), (1.0, (-60, 0, 0))])},
                'left_forearm': {'rotation': kfs([(0.0, (0, 0, 0)), (1.0, (-60, 0, 0))])},
                'right_leg': {
                    'rotation': kfs([(0.0, (0, 0, 0)), (1.0, (-160, 0, 0))]),
                    'position': kfs([(0.0, (0, 0, 0)), (1.0, (0, 20, 6))]),
                },
                'left_leg': {
                    'rotation': kfs([(0.0, (0, 0, 0)), (1.0, (-160, 0, 0))]),
                    'position': kfs([(0.0, (0, 0, 0)), (1.0, (0, 20, 6))]),
                },
            },
        },
        'transform_to_robot': {
            'loop': 'hold_on_last_frame',
            'animation_length': 1.6,
            'bones': {
                'root': {
                    'scale': kfs([(0.0, (0.35, 0.35, 0.35)), (0.9, (0.6, 0.6, 0.6)), (1.6, (1, 1, 1))]),
                    'position': kfs([(0.0, (0, -10, 0)), (1.6, (0, 0, 0))]),
                },
                'head': {'position': kfs([(0.0, (0, -34, 0)), (1.3, (0, 0, 0))])},
                'right_arm': {'rotation': kfs([(0.0, (-170, 0, 0)), (1.2, (0, 0, 0))])},
                'left_arm': {'rotation': kfs([(0.0, (-170, 0, 0)), (1.2, (0, 0, 0))])},
                'right_forearm': {'rotation': kfs([(0.0, (-60, 0, 0)), (1.2, (0, 0, 0))])},
                'left_forearm': {'rotation': kfs([(0.0, (-60, 0, 0)), (1.2, (0, 0, 0))])},
                'right_leg': {
                    'rotation': kfs([(0.0, (-160, 0, 0)), (1.2, (0, 0, 0))]),
                    'position': kfs([(0.0, (0, 20, 6)), (1.2, (0, 0, 0))]),
                },
                'left_leg': {
                    'rotation': kfs([(0.0, (-160, 0, 0)), (1.2, (0, 0, 0))]),
                    'position': kfs([(0.0, (0, 20, 6)), (1.2, (0, 0, 0))]),
                },
            },
        },
        'idle': {
            'loop': True,
            'animation_length': 3.2,
            'bones': {
                'body': {'position': kfs([(0.0, (0, 0, 0)), (1.6, (0, 0.8, 0)), (3.2, (0, 0, 0))])},
                'right_arm': {'rotation': kfs([(0.0, (0, 0, -1.5)), (1.6, (0, 0, -2.5)), (3.2, (0, 0, -1.5))])},
                'left_arm': {'rotation': kfs([(0.0, (0, 0, 1.5)), (1.6, (0, 0, 2.5)), (3.2, (0, 0, 1.5))])},
            },
        },
        'walk': {
            'loop': True,
            'animation_length': 1.0,
            'bones': {
                'body': {'position': kfs([(0.0, (0, 0, 0)), (0.25, (0, -1.2, 0)), (0.5, (0, 0, 0)),
                                          (0.75, (0, -1.2, 0)), (1.0, (0, 0, 0))])},
                'right_leg': {'rotation': kfs([(0.0, (-28, 0, 0)), (0.5, (28, 0, 0)), (1.0, (-28, 0, 0))])},
                'left_leg': {'rotation': kfs([(0.0, (28, 0, 0)), (0.5, (-28, 0, 0)), (1.0, (28, 0, 0))])},
                'right_arm': {'rotation': kfs([(0.0, (20, 0, -1)), (0.5, (-20, 0, -1)), (1.0, (20, 0, -1))])},
                'left_arm': {'rotation': kfs([(0.0, (-20, 0, 1)), (0.5, (20, 0, 1)), (1.0, (-20, 0, 1))])},
                'head': {'rotation': kfs([(0.0, (2, 0, 0)), (0.5, (-2, 0, 0)), (1.0, (2, 0, 0))])},
            },
        },
        'attack_right': {
            'loop': False,
            'animation_length': 0.6,
            'bones': {
                'body': {'rotation': kfs([(0.0, (0, 0, 0)), (0.15, (0, -18, 0)), (0.3, (0, 22, 0)), (0.6, (0, 0, 0))])},
                'right_arm': {'rotation': kfs([(0.0, (0, 0, 0)), (0.15, (30, 0, -10)), (0.3, (-95, 0, -5)), (0.6, (0, 0, 0))])},
                'right_forearm': {'rotation': kfs([(0.0, (0, 0, 0)), (0.15, (-45, 0, 0)), (0.3, (-8, 0, 0)), (0.6, (0, 0, 0))])},
            },
        },
        'attack_left': {
            'loop': False,
            'animation_length': 0.6,
            'bones': {
                'body': {'rotation': kfs([(0.0, (0, 0, 0)), (0.15, (0, 18, 0)), (0.3, (0, -22, 0)), (0.6, (0, 0, 0))])},
                'left_arm': {'rotation': kfs([(0.0, (0, 0, 0)), (0.15, (30, 0, 10)), (0.3, (-95, 0, 5)), (0.6, (0, 0, 0))])},
                'left_forearm': {'rotation': kfs([(0.0, (0, 0, 0)), (0.15, (-45, 0, 0)), (0.3, (-8, 0, 0)), (0.6, (0, 0, 0))])},
            },
        },
        'stance_melee': {
            'loop': True,
            'animation_length': 1.0,
            'bones': {
                'right_arm': {'rotation': kfs([(0.0, (-70, 0, -10)), (0.5, (-66, 0, -12)), (1.0, (-70, 0, -10))])},
                'left_arm': {'rotation': kfs([(0.0, (-70, 0, 10)), (0.5, (-66, 0, 12)), (1.0, (-70, 0, 10))])},
                'right_forearm': {'rotation': kfs([(0.0, (-50, 0, 0)), (0.5, (-46, 0, 0)), (1.0, (-50, 0, 0))])},
                'left_forearm': {'rotation': kfs([(0.0, (-50, 0, 0)), (0.5, (-46, 0, 0)), (1.0, (-50, 0, 0))])},
                'right_leg': {'rotation': kfs([(0.0, (-8, 0, 0))])},
                'left_leg': {'rotation': kfs([(0.0, (8, 0, 0))])},
            },
        },
        'stance_ranged': {
            'loop': True,
            'animation_length': 1.0,
            'bones': {
                'right_arm': {'rotation': kfs([(0.0, (-88, 0, -4)), (0.5, (-85, 0, -6)), (1.0, (-88, 0, -4))])},
                'right_forearm': {'rotation': kfs([(0.0, (-8, 0, 0))])},
                'left_arm': {'rotation': kfs([(0.0, (0, 0, 6))])},
            },
        },
        'shoot': {
            'loop': False,
            'animation_length': 0.4,
            'bones': {
                'right_forearm': {'rotation': kfs([(0.0, (0, 0, 0)), (0.1, (14, 0, 0)), (0.4, (0, 0, 0))])},
                'right_arm': {'rotation': kfs([(0.0, (0, 0, 0)), (0.1, (6, 0, 0)), (0.4, (0, 0, 0))])},
            },
        },
    },
}

with open(os.path.join(ANIM_DIR, 'optimus_prime.animation.json'), 'w', encoding='utf-8') as f:
    json.dump(anim, f, indent=2, ensure_ascii=False)
    f.write('\n')

# ---------------------------------------------------------------- data

data_path = os.path.join(DATA_DIR, 'transformers.json')
with open(data_path, encoding='utf-8') as f:
    data = json.load(f)
for entry in data:
    if entry['name'] == 'optimus_prime':
        entry['robotWidth'] = 2.2
        entry['robotHeight'] = 8.0
        entry['robotEyeHeight'] = 7.3
with open(data_path, 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
    f.write('\n')

print('DONE: optimus v0.3.0 rework')
