"""Builds per-part atlases from real Roblox classic shirt/pants templates (585x559).
Atlas cells (256px, 3x2): [front, back, right(-X)] / [left(+X), top, bottom]."""
import os, json
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(D, "tex")
MAN = json.load(open(os.path.join(D, "..", "rbx", "out", "manifest.json")))
SKIN = (234, 184, 146, 255); C = 256
TORSO = dict(F=(231, 74, 128, 128), B=(427, 74, 128, 128), R=(165, 74, 64, 128), L=(361, 74, 64, 128), U=(231, 8, 128, 64), D=(231, 204, 128, 64))
LIMB_R = dict(F=(151, 355, 64, 128), B=(85, 355, 64, 128), R=(19, 355, 64, 128), L=(217, 355, 64, 128), U=(217, 289, 64, 64), D=(217, 485, 64, 64))
LIMB_L = dict(F=(308, 355, 64, 128), B=(440, 355, 64, 128), R=(506, 355, 64, 128), L=(374, 355, 64, 128), U=(308, 289, 64, 64), D=(308, 485, 64, 64))
ORDER = ["F", "B", "R", "L", "U", "D"]

def cell(layers, regions, k):
    out = Image.new("RGBA", (C, C), SKIN)
    for im in layers:
        x, y, w, h = regions[k]
        out.alpha_composite(im.crop((x, y, x + w, y + h)).resize((C, C), Image.LANCZOS))
    return out

def atlas(layers, regions):
    im = Image.new("RGBA", (C * 3, C * 2))
    for i, k in enumerate(ORDER):
        im.paste(cell(layers, regions, k), ((i % 3) * C, (i // 3) * C))
    return im.convert("RGB")

for name, m in MAN.items():
    shirt = Image.open(m["shirt"]).convert("RGBA").resize((585, 559)); pants = Image.open(m["pants"]).convert("RGBA").resize((585, 559))
    atlas([pants, shirt], TORSO).save(os.path.join(TEX, f"{name}_torso.png"))
    atlas([shirt], LIMB_R).save(os.path.join(TEX, f"{name}_armR.png")); atlas([shirt], LIMB_L).save(os.path.join(TEX, f"{name}_armL.png"))
    atlas([pants], LIMB_R).save(os.path.join(TEX, f"{name}_legR.png")); atlas([pants], LIMB_L).save(os.path.join(TEX, f"{name}_legL.png"))
print("template atlases ok")
