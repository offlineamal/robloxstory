"""Environment textures (tileable, 512px)."""
import os
import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(__file__), "tex")
S = 512
rng = np.random.default_rng(7)

def noise(im, amt):
    a = np.asarray(im).astype(np.int16)
    a = a + rng.integers(-amt, amt + 1, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def planks(base, n=6, name="floor"):
    im = Image.new("RGB", (S, S), base); d = ImageDraw.Draw(im)
    h = S // n
    for i in range(n):
        f = 0.88 + 0.2 * rng.random()
        col = tuple(int(c * f) for c in base)
        d.rectangle([0, i * h, S, (i + 1) * h], fill=col)
        off = int(rng.random() * S)
        for x in (off % S, (off + S // 2) % S):
            d.line([x, i * h, x, (i + 1) * h], fill=tuple(int(c * 0.6) for c in base), width=3)
        for _ in range(6):  # grain
            y = i * h + int(rng.random() * h); d.line([0, y, S, y], fill=tuple(int(c * 0.93) for c in col), width=1)
        d.line([0, i * h, S, i * h], fill=tuple(int(c * 0.55) for c in base), width=3)
    noise(im, 5).save(os.path.join(OUT, name + ".png"))

def wallpaper():
    base, stripe = (196, 168, 128), (176, 146, 104)
    im = Image.new("RGB", (S, S), base); d = ImageDraw.Draw(im)
    for x in range(0, S, 64):
        d.rectangle([x, 0, x + 22, S], fill=stripe)
    for y in range(32, S, 128):
        for x in range(43, S, 64):
            d.ellipse([x - 5, y - 8, x + 5, y + 8], fill=(160, 120, 84))
            d.ellipse([x - 5, y + 56, x + 5, y + 72], fill=(160, 120, 84))
    noise(im, 4).save(os.path.join(OUT, "wallpaper.png"))

def siding():
    base = (214, 206, 186)
    im = Image.new("RGB", (S, S), base); d = ImageDraw.Draw(im)
    for y in range(0, S, 64):
        d.rectangle([0, y + 52, S, y + 64], fill=(168, 160, 142))
    noise(im, 4).save(os.path.join(OUT, "siding.png"))

def ground(name, base, amt):
    im = Image.new("RGB", (S, S), base)
    noise(im, amt).save(os.path.join(OUT, name + ".png"))

def sidewalk():
    im = Image.new("RGB", (S, S), (176, 174, 168)); d = ImageDraw.Draw(im)
    d.line([0, 0, S, 0], fill=(120, 118, 112), width=4); d.line([0, 0, 0, S], fill=(120, 118, 112), width=4)
    noise(im, 8).save(os.path.join(OUT, "sidewalk.png"))

def roof():
    im = Image.new("RGB", (S, S), (70, 52, 50)); d = ImageDraw.Draw(im)
    for y in range(0, S, 48):
        d.line([0, y, S, y], fill=(48, 36, 34), width=5)
        off = (y // 48) % 2 * 32
        for x in range(off, S, 64): d.line([x, y, x, y + 48], fill=(52, 38, 36), width=3)
    noise(im, 6).save(os.path.join(OUT, "roof.png"))

def tiles():
    im = Image.new("RGB", (S, S), (226, 226, 220)); d = ImageDraw.Draw(im)
    for k in range(0, S, 128):
        d.line([k, 0, k, S], fill=(160, 160, 156), width=4); d.line([0, k, S, k], fill=(160, 160, 156), width=4)
    noise(im, 4).save(os.path.join(OUT, "tiles.png"))

planks((150, 98, 58), 6, "floor")
planks((112, 70, 40), 4, "tablewood")
planks((120, 84, 54), 3, "stairwood")
wallpaper(); siding(); sidewalk(); roof(); tiles()
ground("grass", (70, 128, 52), 14)
ground("asphalt", (58, 58, 62), 10)
print("env ok")
