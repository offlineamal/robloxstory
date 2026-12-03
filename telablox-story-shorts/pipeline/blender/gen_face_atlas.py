"""Face atlas only (body atlases come from gen_from_templates.py)."""
import os
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
# ---------------- face atlas: 5 cols x 5 rows ----------------
FACES = ["neutral", "blank", "worried", "terrified", "crying", "shocked", "laughcry", "laughbig",
         "holding", "twitch", "stern", "smile", "talk", "tremble", "squint", "evilgrin",
         "hearts", "derp", "tongue", "smug", "kawaii", "grin", "cheeky", "dizzy", "zany"]
src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "faces", "set")
CELL = 512
def clean_face(im):
    """Premultiplied upscale (no dark fringe), crisp alpha, RGB bled into transparent area."""
    from PIL import ImageFilter, ImageChops
    im = im.convert("RGBA").convert("RGBa").resize((CELL, CELL), Image.LANCZOS).convert("RGBA")
    r, g, b, a = im.split()
    a = a.point(lambda v: 0 if v < 40 else 255 if v > 215 else int((v - 40) / 175 * 255))  # crisper edge
    rgb = Image.merge("RGB", (r, g, b)); solid = a.point(lambda v: 255 if v > 0 else 0)
    fill = rgb.copy()
    for _ in range(12):  # dilate colours outward so linear filtering never samples black
        grown = fill.filter(ImageFilter.MaxFilter(3)); fill = Image.composite(fill, grown, solid)
        solid = solid.filter(ImageFilter.MaxFilter(3))
    out = fill.convert("RGBA"); out.putalpha(a); return out
fa = Image.new("RGBA", (CELL * 5, CELL * 5), (0, 0, 0, 0))
for i, f in enumerate(FACES):
    fa.paste(clean_face(Image.open(os.path.join(src, f + ".png"))), ((i % 5) * CELL, (i // 5) * CELL))
fa.save(os.path.join(OUT, "faces_atlas.png"))
print("textures ok")
