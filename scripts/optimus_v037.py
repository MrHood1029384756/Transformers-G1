#!/usr/bin/env python3
"""Optimus v0.3.2: minimalist pure player-model robot (new 64x64 G1 skin, no 3D
attachments), truck + trailer repainted in the same flat pixel-art style."""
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

SKIN_PATH = '/tmp/agent-files/session-uploads-87176bb1/01a285a4-bff0-7385-b0df-065cf4746060/Optimus-Prime-on-planetminecraft-com.png'
TEX = 512

# skin palette
RED = (206, 44, 39)
RED_D = (150, 32, 29)
RED_L = (232, 96, 88)
BLUE = (48, 80, 156)
BLUE_D = (36, 60, 117)
BLUE_L = (53, 88, 172)
SILVER = (204, 204, 204)
SILVER_D = (148, 148, 148)
SILVER_L = (228, 228, 232)
DARK = (30, 30, 32)
GLASS = (36, 60, 117)
GLASS_L = (96, 150, 220)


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


def shade(c, k):
    return tuple(min(255, max(0, int(ch * k))) for ch in c) + (255,)


def flat_box(dr, u, v, w, h, d, front, top, side, back=None):
    faces = [
        (u + d, v, w, d, top),
        (u + d + w, v, w, d, shade(top, 0.55)[:3]),
        (u, v + d, d, h, side),
        (u + d, v + d, w, h, front),
        (u + d + w, v + d, d, h, side),
        (u + 2 * d + w, v + d, w, h, back or shade(front, 0.8)[:3]),
    ]
    for rx, ry, rw, rh, col in faces:
        dr.rectangle([rx, ry, rx + rw - 1, ry + rh - 1], fill=col)
        dr.rectangle([rx, ry, rx + rw - 1, ry + rh - 1], outline=shade(col, 0.6)[:3] + (255,), width=1)
        if rw > 2 and rh > 2:
            dr.line([(rx + 1, ry + 1), (rx + rw - 2, ry + 1)], fill=shade(col, 1.15)[:3])


# ================================================================ robot

img = Image.new('RGBA', (TEX, TEX), (0, 0, 0, 0))
skin = Image.open(SKIN_PATH).convert('RGBA')
img.paste(skin.resize((256, 256), Image.NEAREST), (0, 0))
dr = ImageDraw.Draw(img)

pack = Guillotine()
for r in [(0, 0, 128, 64), (64, 64, 96, 64), (160, 64, 64, 64),
          (0, 64, 64, 64), (128, 192, 64, 64), (64, 192, 64, 64)]:
    pack.carve(*r)

fore_uv = pack.alloc(2 * (16 + 16), 16 + 24)
hand_uv = pack.alloc(2 * (14 + 18), 18 + 6)
rwheel_uv = pack.alloc(2 * (5 + 14), 14 + 14)
fwheel_uv = pack.alloc(2 * (5 + 14), 14 + 14)
stack_uv = pack.alloc(2 * (4 + 5), 5 + 38)
bumper_uv = pack.alloc(2 * (28 + 8), 8 + 8)


def ocube(origin, size, uv, mirror=False):
    c = cube(origin, size, uv, mirror=mirror)
    c['inflate'] = 1
    return c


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
            bone('root', None, [0, 48, 0]),
            bone('body', 'root', [0, 96, 0], [
                cube((-16, 48, -8), (32, 48, 16), (64, 64)),
            ]),
            bone('jacket', 'body', [0, 96, 0], [
                ocube((-16, 48, -8), (32, 48, 16), (64, 128)),
            ]),
            bone('head', 'body', [0, 96, 0], [
                cube((-16, 96, -16), (32, 32, 32), (0, 0)),
            ]),
            bone('hat', 'head', [0, 96, 0], [
                ocube((-16, 96, -16), (32, 32, 32), (128, 0)),
            ]),
            bone('smokestack_right', 'body', [8, 96, 10], [
                cube((6, 92, 8), (4, 38, 5), stack_uv),
            ]),
            bone('smokestack_left', 'body', [-8, 96, 10], [
                cube((-10, 92, 8), (4, 38, 5), stack_uv, mirror=True),
            ]),
            bone('alt_bumper', 'root', [0, -4, 8], [
                cube((-14, -8, 4), (28, 8, 8), bumper_uv),
            ]),
            bone('wheel_front_right', 'root', [-13, 11, 9], [
                cube((-16, 4, 2), (5, 14, 14), fwheel_uv),
            ]),
            bone('wheel_front_left', 'root', [13, 11, 9], [
                cube((11, 4, 2), (5, 14, 14), fwheel_uv, mirror=True),
            ]),
            bone('right_arm', 'body', [-24, 88, 0], [
                cube((-32, 72, -8), (16, 24, 16), (160, 64)),
            ]),
            bone('sleeve_right', 'right_arm', [-24, 88, 0], [
                ocube((-32, 72, -8), (16, 24, 16), (160, 128)),
            ]),
            bone('right_forearm', 'right_arm', [-24, 72, 0], [
                cube((-32, 48, -8), (16, 24, 16), fore_uv),
                cube((-31, 42, -9), (14, 6, 18), hand_uv),
                ocube((-32, 48, -8), (16, 24, 16), (160, 152)),
            ]),
            bone('left_arm', 'body', [24, 88, 0], [
                cube((16, 72, -8), (16, 24, 16), (128, 192), mirror=True),
            ]),
            bone('sleeve_left', 'left_arm', [24, 88, 0], [
                ocube((16, 72, -8), (16, 24, 16), (192, 192), mirror=True),
            ]),
            bone('left_forearm', 'left_arm', [24, 72, 0], [
                cube((16, 48, -8), (16, 24, 16), fore_uv, mirror=True),
                cube((17, 42, -9), (14, 6, 18), hand_uv, mirror=True),
                ocube((16, 48, -8), (16, 24, 16), (192, 216), mirror=True),
            ]),
            bone('right_leg', 'body', [-8, 48, 0], [
                cube((-16, 24, -8), (16, 24, 16), (0, 64)),
            ]),
            bone('pants_right', 'right_leg', [-8, 48, 0], [
                ocube((-16, 24, -8), (16, 24, 16), (0, 128)),
            ]),
            bone('right_shin', 'right_leg', [-8, 24, 0], [
                cube((-16, 0, -8), (16, 24, 16), (0, 88)),
            ]),
            bone('wheel_rear_right', 'root', [-18, 85, 7], [
                cube((-21, 78, 0), (5, 14, 14), rwheel_uv),
            ]),
            bone('left_leg', 'body', [8, 48, 0], [
                cube((0, 24, -8), (16, 24, 16), (64, 192), mirror=True),
            ]),
            bone('pants_left', 'left_leg', [8, 48, 0], [
                ocube((0, 24, -8), (16, 24, 16), (0, 192), mirror=True),
            ]),
            bone('left_shin', 'left_leg', [8, 24, 0], [
                cube((0, 0, -8), (16, 24, 16), (64, 216), mirror=True),
            ]),
            bone('wheel_rear_left', 'root', [18, 85, 7], [
                cube((16, 78, 0), (5, 14, 14), rwheel_uv, mirror=True),
            ]),
        ],
    }],
}

with open(os.path.join(GEO_DIR, 'optimus_prime.geo.json'), 'w', encoding='utf-8') as f:
    json.dump(robot_geo, f, indent=2, ensure_ascii=False)
    f.write('\n')

# forearm: red sleeve like the skin's arm with silver wrist band
u, v = fore_uv
flat_box(dr, u, v, 16, 24, 16, RED, RED_L, RED_D)
fx, fy = u + 16, v + 16
dr.rectangle([fx, fy + 4, fx + 15, fy + 7], fill=SILVER + (255,))
dr.rectangle([fx, fy + 4, fx + 15, fy + 7], outline=SILVER_D + (255,), width=1)
# hand: silver
u, v = hand_uv
flat_box(dr, u, v, 14, 6, 18, SILVER, SILVER_L, SILVER_D)
# truck wheels: dark tire, silver hub, blue center
def paint_wheel(uv):
    u, v = uv
    flat_box(dr, u, v, 5, 14, 14, DARK, (46, 46, 50), DARK)
    for (rx, ry) in [(u, v + 14), (u + 19, v + 14)]:
        dr.rectangle([rx + 1, ry + 4, rx + 4, ry + 10], fill=SILVER_D + (255,))
        dr.rectangle([rx + 2, ry + 6, rx + 3, ry + 8], fill=BLUE + (255,))

paint_wheel(rwheel_uv)
paint_wheel(fwheel_uv)
# front bumper: silver bar with yellow headlights (hidden under the floor in robot form)
u, v = bumper_uv
flat_box(dr, u, v, 28, 8, 8, SILVER, SILVER_L, SILVER_D)
fx, fy = u + 8, v + 8
dr.rectangle([fx + 2, fy + 2, fx + 6, fy + 5], fill=(250, 230, 150) + (255,))
dr.rectangle([fx + 20, fy + 2, fx + 24, fy + 5], fill=(250, 230, 150) + (255,))
# smokestacks: silver with blue stripe and dark cap
u, v = stack_uv
flat_box(dr, u, v, 4, 38, 5, SILVER_D, SILVER, (110, 110, 114))
fx, fy = u + 5, v + 5
dr.rectangle([fx, fy + 2, fx + 3, fy + 5], fill=BLUE + (255,))
dr.rectangle([fx, fy + 34, fx + 3, fy + 37], fill=DARK + (255,))

img.save(os.path.join(TEX_DIR, 'optimus_prime.png'))

# emissive: cyan eyes from the face region (32,32)-(64,64)
em = Image.new('RGBA', (TEX, TEX), (0, 0, 0, 0))
ep = em.load()
ip = img.load()
for y in range(64):
    for x in range(64):
        r, g, b, a = ip[32 + x, 32 + y]
        if a > 0 and g > 140 and b > 140 and r < 130:
            ep[32 + x, 32 + y] = (255, 255, 255, 255)
em.save(os.path.join(TEX_DIR, 'optimus_prime_emissive.png'))

# ================================================================ fp arms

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

for (u, v, w, h, d) in fp_uv:
    if (w, h, d) == (13, 21, 14):
        flat_box(dr, u, v, w, h, d, RED, RED_L, RED_D)
        fx, fy = u + d, v + d
        dr.rectangle([fx, fy + 3, fx + w - 1, fy + 6], fill=SILVER + (255,))
    elif (w, h, d) == (9, 9, 10):
        flat_box(dr, u, v, w, h, d, SILVER, SILVER_L, SILVER_D)
    elif h <= 3:
        flat_box(dr, u, v, w, h, d, BLUE, BLUE_L, BLUE_D)
    else:
        flat_box(dr, u, v, w, h, d, SILVER, SILVER_L, SILVER_D)

# ================================================================ vehicle

img_v = Image.new('RGBA', (TEX, TEX), (0, 0, 0, 0))
drv = ImageDraw.Draw(img_v)
pack_v = Guillotine()
vu = {}


def valloc(key, w, h, d):
    x, y = pack_v.alloc(2 * (w + d), d + h)
    vu[key] = (x, y)


for key, (w, h, d) in {
    'frame': (24, 4, 80), 'cab': (24, 32, 28),
    'roof': (20, 3, 24), 'windshield': (20, 12, 2),
    'grill_v': (16, 10, 3), 'bumper': (22, 5, 4), 'headlight': (5, 4, 2),
    'fender': (7, 4, 18), 'stack_v': (4, 34, 5), 'cap_v': (6, 3, 6),
    'vtire': (5, 14, 14), 'taillight': (18, 4, 2), 'taillight_s': (4, 3, 2),
}.items():
    valloc(key, w, h, d)

vehicle_geo = {
    'format_version': '1.12.0',
    'minecraft:geometry': [{
        'description': {
            'identifier': 'geometry.optimus_prime_vehicle',
            'texture_width': TEX,
            'texture_height': TEX,
            'visible_bounds_width': 4.0,
            'visible_bounds_height': 3.0,
            'visible_bounds_offset': [0, 1.3, 0],
        },
        'bones': [
            bone('root', None, [0, 48, 0]),
            bone('truck_chassis', 'root', [0, 8, 0], [
                cube((-12, 2, -40), (24, 4, 80), vu['frame']),
                cube((-9, 3, 40), (18, 4, 2), vu['taillight']),
                cube((-7, 8, 40), (4, 3, 2), vu['taillight_s']),
                cube((3, 8, 40), (4, 3, 2), vu['taillight_s']),
            ]),
            bone('truck_cab', 'root', [0, 8, -30], [
                cube((-12, 6, -40), (24, 32, 28), vu['cab']),
                cube((-10, 38, -38), (20, 3, 24), vu['roof']),
                cube((-10, 26, -43), (20, 12, 2), vu['windshield']),
                cube((-8, 12, -43), (16, 10, 3), vu['grill_v']),
                cube((-11, 1, -45), (22, 5, 4), vu['bumper']),
                cube((-10, 13, -44), (5, 4, 2), vu['headlight']),
                cube((5, 13, -44), (5, 4, 2), vu['headlight']),
                cube((-12, 12, -42), (7, 4, 18), vu['fender']),
                cube((5, 12, -42), (7, 4, 18), vu['fender'], mirror=True),
            ]),
            bone('truck_smokestack_right', 'truck_cab', [9, 8, -16], [
                cube((7, 6, -19), (4, 34, 5), vu['stack_v']),
                cube((6, 40, -20), (6, 3, 6), vu['cap_v']),
            ]),
            bone('truck_smokestack_left', 'truck_cab', [-9, 8, -16], [
                cube((-11, 6, -19), (4, 34, 5), vu['stack_v'], mirror=True),
                cube((-12, 40, -20), (6, 3, 6), vu['cap_v'], mirror=True),
            ]),
            bone('wheel_front_right', 'root', [8, 7, -31], [
                cube((6, 0, -38), (5, 14, 14), vu['vtire']),
            ]),
            bone('wheel_front_left', 'root', [-8, 7, -31], [
                cube((-11, 0, -38), (5, 14, 14), vu['vtire'], mirror=True),
            ]),
            bone('wheel_mid_right', 'root', [8, 7, -1], [
                cube((6, 0, -8), (5, 14, 14), vu['vtire']),
            ]),
            bone('wheel_mid_left', 'root', [-8, 7, -1], [
                cube((-11, 0, -8), (5, 14, 14), vu['vtire'], mirror=True),
            ]),
            bone('wheel_rear_right', 'root', [8, 7, 29], [
                cube((6, 0, 22), (5, 14, 14), vu['vtire']),
            ]),
            bone('wheel_rear_left', 'root', [-8, 7, 29], [
                cube((-11, 0, 22), (5, 14, 14), vu['vtire'], mirror=True),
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
        'frame': (24, 4, 80), 'cab': (24, 32, 28),
        'roof': (20, 3, 24), 'windshield': (20, 12, 2),
        'grill_v': (16, 10, 3), 'bumper': (22, 5, 4), 'headlight': (5, 4, 2),
        'fender': (7, 4, 18), 'stack_v': (4, 34, 5), 'cap_v': (6, 3, 6),
        'vtire': (5, 14, 14), 'taillight': (18, 4, 2), 'taillight_s': (4, 3, 2),
    }[key]
    flat_box(drv, u, v, w, h, d, front, top, side)


vpaint('frame', BLUE_D, BLUE, (28, 46, 92))
vpaint('cab', RED, RED_L, RED_D)
vpaint('roof', RED_D, RED, RED_D)
vpaint('windshield', GLASS, GLASS_L, (24, 40, 80))
vpaint('grill_v', SILVER, SILVER_L, SILVER_D)
vpaint('bumper', SILVER, SILVER_L, SILVER_D)
vpaint('headlight', (250, 230, 150), (255, 246, 200), (190, 170, 100))
vpaint('fender', RED, RED_L, RED_D)
vpaint('stack_v', SILVER_D, SILVER, (110, 110, 114))
vpaint('cap_v', SILVER, SILVER_L, SILVER_D)
vpaint('vtire', DARK, DARK, (46, 46, 50))
vpaint('taillight', (230, 40, 36), (255, 110, 100), (160, 24, 22))
vpaint('taillight_s', (230, 40, 36), (255, 110, 100), (160, 24, 22))

# cab front face = the skin's chest pattern (silver panel, windows, waist dots)
u, v = vu['cab']
fx, fy = u + 28, v + 28
drv.rectangle([fx, fy, fx + 23, fy + 31], fill=RED + (255,))
drv.rectangle([fx + 6, fy + 3, fx + 17, fy + 28], fill=SILVER + (255,))
drv.rectangle([fx + 6, fy + 3, fx + 17, fy + 28], outline=RED_D + (255,), width=1)
drv.rectangle([fx + 8, fy + 5, fx + 11, fy + 11], fill=GLASS_L + (255,))
drv.rectangle([fx + 12, fy + 5, fx + 15, fy + 11], fill=GLASS_L + (255,))
drv.rectangle([fx + 8, fy + 5, fx + 11, fy + 11], outline=BLUE_D + (255,), width=1)
drv.rectangle([fx + 12, fy + 5, fx + 15, fy + 11], outline=BLUE_D + (255,), width=1)
drv.rectangle([fx + 8, fy + 23, fx + 10, fy + 25], fill=(240, 200, 60) + (255,))
drv.rectangle([fx + 13, fy + 23, fx + 15, fy + 25], fill=(240, 200, 60) + (255,))
# cab sides: painted side windows + silver band like the skin's arms
for sx in (u, u + 28 + 24):
    drv.rectangle([sx + 6, fy + 4, sx + 17, fy + 12], fill=GLASS + (255,))
    drv.rectangle([sx + 8, fy + 6, sx + 12, fy + 10], fill=GLASS_L + (255,))
    drv.rectangle([sx, fy + 18, sx + 23, fy + 21], fill=SILVER + (255,))
    drv.rectangle([sx, fy + 22, sx + 23, fy + 23], fill=BLUE + (255,))

# flat pixel details
u, v = vu['grill_v']
fx, fy = u + 3, v + 3
for i in range(3):
    drv.rectangle([fx + i * 5, fy, fx + i * 5 + 1, fy + 9], fill=SILVER_D + (255,))
u, v = vu['windshield']
fx, fy = u + 2, v + 2
drv.rectangle([fx + 2, fy + 8, fx + 10, fy + 9], fill=GLASS_L + (255,))
u, v = vu['vtire']
for (rx, ry) in [(u, v + 14), (u + 19, v + 14)]:
    drv.rectangle([rx + 1, ry + 4, rx + 4, ry + 10], fill=SILVER_D + (255,))
    drv.rectangle([rx + 2, ry + 6, rx + 3, ry + 8], fill=BLUE + (255,))
# stacks: blue stripe near the cap like the robot's smokestacks
u, v = vu['stack_v']
fx, fy = u + 4, v + 4
drv.rectangle([fx, fy + 2, fx + 3, fy + 5], fill=BLUE + (255,))

img_v.save(os.path.join(TEX_DIR, 'optimus_prime_vehicle.png'))

em_v = Image.new('RGBA', (TEX, TEX), (0, 0, 0, 0))
evp = em_v.load()
ivp = img_v.load()
for y in range(TEX):
    for x in range(TEX):
        r, g, b, a = ivp[x, y]
        if a > 0 and ((r > 220 and g > 190 and b < 190) or (r > 200 and g < 90 and b < 90)):
            evp[x, y] = (255, 255, 255, 255)
em_v.save(os.path.join(TEX_DIR, 'optimus_prime_vehicle_emissive.png'))

# ================================================================ trailer

img_t = Image.new('RGBA', (TEX, TEX), (0, 0, 0, 0))
drt = ImageDraw.Draw(img_t)
pack_t = Guillotine()
tu = {}


def talloc(key, w, h, d):
    x, y = pack_t.alloc(2 * (w + d), d + h)
    tu[key] = (x, y)


for key, (w, h, d) in {
    'tbody': (24, 38, 152), 'door': (18, 22, 6), 'under': (20, 6, 144),
    'roof_rib': (16, 2, 8), 'gear': (4, 12, 4),
    'ttire': (5, 14, 14), 'mudflap': (6, 10, 2), 'front_plate': (20, 6, 3),
}.items():
    talloc(key, w, h, d)

trailer_geo = {
    'format_version': '1.12.0',
    'minecraft:geometry': [{
        'description': {
            'identifier': 'geometry.trailer',
            'texture_width': TEX,
            'texture_height': TEX,
            'visible_bounds_width': 10.0,
            'visible_bounds_height': 4.0,
            'visible_bounds_offset': [0, 1.6, 0],
        },
        'bones': [
            bone('root', None, [0, 48, 0]),
            bone('trailer_body', 'root', [0, 33, 0], [
                cube((-12, 14, -76), (24, 38, 152), tu['tbody']),
                cube((-9, 26, -81), (18, 22, 6), tu['door']),
                cube((-10, 8, -72), (20, 6, 144), tu['under']),
                cube((-10, 14, -79), (20, 6, 3), tu['front_plate']),
            ]),
            bone('roof_rib_rear', 'trailer_body', [0, 54, 40], [
                cube((-8, 52, 36), (16, 2, 8), tu['roof_rib']),
            ]),
            bone('roof_rib_front', 'trailer_body', [0, 54, -40], [
                cube((-8, 52, -44), (16, 2, 8), tu['roof_rib']),
            ]),
            bone('landing_gear_right', 'trailer_body', [-6, 6, -56], [
                cube((-8, 0, -56), (4, 12, 4), tu['gear']),
            ]),
            bone('landing_gear_left', 'trailer_body', [6, 6, -56], [
                cube((4, 0, -56), (4, 12, 4), tu['gear']),
            ]),
            bone('mudflap_right', 'trailer_body', [-5, 5, 62], [
                cube((-8, 0, 62), (6, 10, 2), tu['mudflap']),
            ]),
            bone('mudflap_left', 'trailer_body', [5, 5, 62], [
                cube((2, 0, 62), (6, 10, 2), tu['mudflap'], mirror=True),
            ]),
            bone('trailer_wheel_front_right', 'trailer_body', [9, 7, 35], [
                cube((7, 0, 35), (5, 14, 14), tu['ttire']),
            ]),
            bone('trailer_wheel_front_left', 'trailer_body', [-9, 7, 35], [
                cube((-12, 0, 35), (5, 14, 14), tu['ttire'], mirror=True),
            ]),
            bone('trailer_wheel_rear_right', 'trailer_body', [9, 7, 53], [
                cube((7, 0, 53), (5, 14, 14), tu['ttire']),
            ]),
            bone('trailer_wheel_rear_left', 'trailer_body', [-9, 7, 53], [
                cube((-12, 0, 53), (5, 14, 14), tu['ttire'], mirror=True),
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
        'tbody': (24, 38, 152), 'door': (18, 22, 6), 'under': (20, 6, 144),
        'roof_rib': (16, 2, 8), 'gear': (4, 12, 4),
        'ttire': (5, 14, 14), 'mudflap': (6, 10, 2), 'front_plate': (20, 6, 3),
    }[key]
    flat_box(drt, u, v, w, h, d, front, top, side)


tpaint('tbody', SILVER_L, (240, 240, 244), SILVER)
tpaint('door', SILVER, SILVER_L, SILVER_D)
tpaint('under', BLUE_D, BLUE, (28, 46, 92))
tpaint('roof_rib', SILVER_D, SILVER, (120, 120, 124))
tpaint('gear', BLUE_D, BLUE, (28, 46, 92))
tpaint('ttire', DARK, DARK, (46, 46, 50))
tpaint('mudflap', DARK, (46, 46, 50), (20, 20, 22))
tpaint('front_plate', BLUE_D, BLUE, (28, 46, 92))

u, v = tu['tbody']
fx, fy = u + 152, v + 152
drt.rectangle([fx, fy + 4, fx + 23, fy + 9], fill=RED + (255,))
drt.rectangle([fx, fy + 10, fx + 23, fy + 13], fill=BLUE + (255,))
drt.rectangle([fx, fy + 28, fx + 23, fy + 31], fill=BLUE + (255,))
for sx in (u, u + 152 + 24):
    for i in range(6):
        drt.rectangle([sx + i * 24, fy + 2, sx + i * 24, fy + 35], fill=SILVER_D + (255,))
    drt.rectangle([sx, fy + 8, sx + 23, fy + 11], fill=BLUE + (255,))
u, v = tu['door']
fx, fy = u + 6, v + 6
drt.rectangle([fx, fy, fx + 17, fy + 21], outline=SILVER_D + (255,), width=1)
drt.rectangle([fx + 8, fy, fx + 9, fy + 21], fill=SILVER_D + (255,))
drt.rectangle([fx + 3, fy + 16, fx + 6, fy + 17], fill=RED + (255,))

img_t.save(os.path.join(TEX_DIR, 'trailer.png'))

# ================================================================ animations


def kfs(pts):
    return {str(t): {'vector': list(v), 'lerp_mode': 'catmullrom'} for t, v in pts}


anim = {
    'format_version': '1.8.0',
    'animations': {
        # Optimus folds HIMSELF into the truck: torso = cab, arms hug the sides,
        # head retracts into the body, legs fold back into the rear axle, wheels deploy.
        # tip-over fold: the whole robot pivots +90 at the hips (root), legs swing
        # forward as the front section, torso lies back as the cab, arms rise at the
        # rear, head hides, stacks stay vertical; wheels and bumper are pre-placed
        # in the geo and ride the fold into position.
        'transform_to_vehicle': {
            'loop': 'hold_on_last_frame',
            'animation_length': 1.4,
            'bones': {
                'root': {
                    'rotation': kfs([(0.0, (0, 0, 0)), (0.4, (30, 0, 0)), (1.0, (90, 0, 0))]),
                    'position': kfs([(0.0, (0, 0, 0)), (0.5, (0, -8, 0)), (1.0, (0, -34, 0))]),
                },
                'head': {
                    'position': kfs([(0.0, (0, 0, 0)), (0.5, (0, -16, 0))]),
                    'scale': kfs([(0.5, (1, 1, 1)), (0.75, (0.01, 0.01, 0.01))]),
                },
                'right_arm': {
                    'rotation': kfs([(0.0, (0, 0, 0)), (0.4, (30, 0, -6)), (1.0, (90, 0, -8))]),
                },
                'right_forearm': {'rotation': kfs([(0.6, (0, 0, 0)), (1.0, (-140, 0, 0))])},
                'left_arm': {
                    'rotation': kfs([(0.0, (0, 0, 0)), (0.4, (30, 0, 6)), (1.0, (90, 0, 8))]),
                },
                'left_forearm': {'rotation': kfs([(0.6, (0, 0, 0)), (1.0, (-140, 0, 0))])},
                'smokestack_right': {'rotation': kfs([(0.0, (0, 0, 0)), (1.0, (-90, 0, 0))])},
                'smokestack_left': {'rotation': kfs([(0.0, (0, 0, 0)), (1.0, (-90, 0, 0))])},
            },
        },
        'transform_to_robot': {
            'loop': 'hold_on_last_frame',
            'animation_length': 1.4,
            'bones': {
                'root': {
                    'rotation': kfs([(0.0, (90, 0, 0)), (0.7, (30, 0, 0)), (1.3, (0, 0, 0))]),
                    'position': kfs([(0.0, (0, -34, 0)), (0.6, (0, -8, 0)), (1.3, (0, 0, 0))]),
                },
                'head': {
                    'position': kfs([(0.0, (0, -16, 0)), (0.8, (0, 0, 0))]),
                    'scale': kfs([(0.0, (0.01, 0.01, 0.01)), (0.5, (1, 1, 1))]),
                },
                'right_arm': {
                    'rotation': kfs([(0.0, (90, 0, -8)), (0.5, (30, 0, -6)), (1.2, (0, 0, 0))]),
                },
                'right_forearm': {'rotation': kfs([(0.0, (-140, 0, 0)), (0.7, (0, 0, 0))])},
                'left_arm': {
                    'rotation': kfs([(0.0, (90, 0, 8)), (0.5, (30, 0, 6)), (1.2, (0, 0, 0))]),
                },
                'left_forearm': {'rotation': kfs([(0.0, (-140, 0, 0)), (0.7, (0, 0, 0))])},
                'smokestack_right': {'rotation': kfs([(0.0, (-90, 0, 0)), (1.0, (0, 0, 0))])},
                'smokestack_left': {'rotation': kfs([(0.0, (-90, 0, 0)), (1.0, (0, 0, 0))])},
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
        # regular player gait: thigh swing + knee bend, arm counterswing, body bob
        'walk': {
            'loop': True,
            'animation_length': 1.0,
            'bones': {
                'body': {'position': kfs([(0.0, (0, 0, 0)), (0.25, (0, -1.4, 0)), (0.5, (0, 0, 0)),
                                          (0.75, (0, -1.4, 0)), (1.0, (0, 0, 0))])},
                'right_leg': {'rotation': kfs([(0.0, (-30, 0, 0)), (0.5, (30, 0, 0)), (1.0, (-30, 0, 0))])},
                'right_shin': {'rotation': kfs([(0.0, (-8, 0, 0)), (0.5, (-8, 0, 0)), (0.75, (-42, 0, 0)), (1.0, (-8, 0, 0))])},
                'left_leg': {'rotation': kfs([(0.0, (30, 0, 0)), (0.5, (-30, 0, 0)), (1.0, (30, 0, 0))])},
                'left_shin': {'rotation': kfs([(0.0, (-8, 0, 0)), (0.25, (-42, 0, 0)), (0.5, (-8, 0, 0)), (1.0, (-8, 0, 0))])},
                'right_arm': {'rotation': kfs([(0.0, (22, 0, -2)), (0.5, (-22, 0, -2)), (1.0, (22, 0, -2))])},
                'left_arm': {'rotation': kfs([(0.0, (-22, 0, 2)), (0.5, (22, 0, 2)), (1.0, (-22, 0, 2))])},
                'head': {'rotation': kfs([(0.0, (0, 3, 0)), (0.5, (0, -3, 0)), (1.0, (0, 3, 0))])},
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

data_path = os.path.join(DATA_DIR, 'transformers.json')
with open(data_path, encoding='utf-8') as f:
    data = json.load(f)
for entry in data:
    if entry['name'] == 'optimus_prime':
        entry['robotWidth'] = 2.0
        entry['robotHeight'] = 8.0
        entry['robotEyeHeight'] = 7.3
        entry['vehicleWidth'] = 2.4
        entry['vehicleHeight'] = 4.0
        entry['vehicleEyeHeight'] = 2.4
with open(data_path, 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
    f.write('\n')

print('DONE: optimus v0.3.7 tip-over fold (root pivot pattern)')
