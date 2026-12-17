#!/usr/bin/env python3
"""Detailed 32x32 G1-style 2D blaster sprites (used as full item models)."""
import os
from PIL import Image, ImageDraw

ITEM_DIR = os.path.join(os.path.dirname(__file__), '..',
                        'src', 'main', 'resources', 'assets', 'transformers_g1', 'textures', 'item')
os.makedirs(ITEM_DIR, exist_ok=True)


def outline(dr, pts, fill, width=1):
    dr.line(pts, fill=fill, width=width)


def weapon(name, palette, accents):
    """palette: (body, dark, light, grip); accents: dict of colored zones."""
    img = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    body, dark, light, grip = palette

    # Barrel (points right)
    dr.rectangle([14, 10, 30, 14], fill=body)
    dr.rectangle([14, 13, 30, 14], fill=dark)
    dr.line([(14, 10), (30, 10)], fill=light)
    # Muzzle
    dr.rectangle([28, 9, 30, 15], fill=dark)
    dr.rectangle([29, 10, 30, 14], fill=(20, 20, 24, 255))

    # Receiver
    dr.rectangle([8, 9, 14, 17], fill=body)
    dr.line([(8, 9), (14, 9)], fill=light)
    dr.rectangle([8, 15, 14, 17], fill=dark)

    # Grip (diagonal down-left)
    for i in range(6):
        dr.line([(9 + i, 17 + i), (13, 17 + i)], fill=grip)
    dr.line([(9, 17), (13, 17)], fill=dark)
    dr.line([(9, 22), (12, 22)], fill=dark)

    # Stock
    dr.rectangle([4, 10, 8, 15], fill=dark)
    dr.rectangle([4, 10, 8, 11], fill=body)

    # Trigger guard
    dr.line([(13, 18), (16, 18), (16, 15)], fill=dark)

    # Scope rail
    dr.rectangle([10, 7, 18, 9], fill=dark)
    dr.rectangle([12, 6, 16, 7], fill=(30, 32, 40, 255))
    dr.point((13, 6), fill=accents.get('scope', light))

    # Accents
    for (x0, y0, x1, y1, col) in accents.get('zones', []):
        dr.rectangle([x0, y0, x1, y1], fill=col)

    # Glow cell
    for (x0, y0, x1, y1, col, glow) in accents.get('glow', []):
        dr.rectangle([x0, y0, x1, y1], fill=col)
        dr.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=glow)

    # Outline pass
    for pts in [[(14, 9), (30, 9)], [(30, 9), (30, 15)], [(30, 15), (14, 15)],
                [(8, 8), (8, 17)], [(4, 9), (4, 16)], [(4, 16), (8, 16)]]:
        dr.line(pts, fill=(12, 12, 16, 255))

    img.save(os.path.join(ITEM_DIR, name + '_icon.png'))
    print('written', name)


IRON = ((96, 104, 118), (52, 58, 70), (168, 178, 194), (44, 40, 44))

weapon('ion_blaster',
       ((58, 70, 110), (34, 42, 72), (110, 130, 190), (60, 48, 40)),
       {'zones': [(8, 12, 13, 14, (226, 120, 52, 255))],
        'glow': [(18, 11, 22, 13, (200, 110, 50, 255), (255, 190, 120, 255))],
        'scope': (255, 170, 90, 255)})

weapon('ratchet_blaster',
       ((214, 218, 226), (150, 156, 168), (245, 248, 252), (70, 70, 78)),
       {'zones': [(8, 12, 13, 14, (206, 42, 48, 255))],
        'glow': [(18, 11, 22, 13, (200, 60, 60, 255), (255, 200, 200, 255))],
        'scope': (255, 120, 120, 255)})

weapon('soundwave_blaster',
       ((36, 52, 120), (20, 30, 78), (70, 100, 190), (30, 34, 52)),
       {'zones': [(8, 12, 13, 14, (150, 70, 190, 255))],
        'glow': [(18, 11, 22, 13, (170, 80, 220, 255), (235, 180, 255, 255))],
        'scope': (220, 140, 255, 255)})

print('DONE: 32x32 blaster sprites')
