import json
import os
import sys

from PIL import Image

BASE = os.path.join("src", "main", "resources", "assets", "transformers_g1")

PAIRS = {
    "ratchet": ("geo/ratchet.geo.json", "textures/entity/ratchet.png"),
    "ratchet_vehicle": ("geo/ratchet_vehicle.geo.json", "textures/entity/ratchet_vehicle.png"),
    "ratchet_armor": ("geo/ratchet_armor.geo.json", "textures/entity/ratchet_armor.png"),
}

EPSILON = 0.51
errors = []
checked = 0

for name, (geo_rel, tex_rel) in PAIRS.items():
    geo_path = os.path.join(BASE, geo_rel)
    tex_path = os.path.join(BASE, tex_rel)
    if not os.path.exists(geo_path) or not os.path.exists(tex_path):
        errors.append(f"{name}: missing file(s) {geo_rel} / {tex_rel}")
        continue

    with open(geo_path, encoding="utf-8") as f:
        geo = json.load(f)
    tex = Image.open(tex_path)
    tw, th = tex.size

    desc = geo["minecraft:geometry"][0]["description"]
    gw, gh = desc["texture_width"], desc["texture_height"]
    if (gw, gh) != (tw, th):
        errors.append(
            f"{name}: texture resolution {tw}x{th} does not match geo.json texture {gw}x{gh}"
        )

    for bone in geo["minecraft:geometry"][0]["bones"]:
        for cube in bone.get("cubes", []):
            u, v = cube["uv"]
            w, h, d = cube["size"]
            need_w = 2 * (w + d)
            need_h = d + h
            if u + need_w > tw + EPSILON or v + need_h > th + EPSILON:
                errors.append(
                    f"{name}/{bone['name']}: uv ({u}, {v}) + box-uv {need_w}x{need_h} "
                    f"exceeds texture {tw}x{th}"
                )
            checked += 1

print(f"Проверено кубов: {checked}")
if errors:
    print("ОШИБКИ UV/текстур:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("ГОТОВО: разрешения текстур и UV-координаты совпадают, сдвигов нет.")
