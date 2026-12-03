"""Coke Town thumbnail (1080x1920): fizzy cola-red top with the rule, the render in the middle, a blue water glow
on the bottle, and the twist line at the bottom.
usage: python make_thumb_coke.py test/thumb_coke.png coke_thumb.jpg [bottle_x bottle_y]"""
import sys, random
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageChops

src, out = sys.argv[1:3]
bx, by = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (160, 1040)
W, H = 1080, 1920
F = "C:/Windows/Fonts/ariblk.ttf"

img = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
img = ImageEnhance.Contrast(img).enhance(1.12); img = ImageEnhance.Color(img).enhance(1.25)

# cola-red gradient over the top (the empty wall), fading out above the faces
grad = Image.new("L", (1, H))
for y in range(H): grad.putpixel((0, y), int(255 * max(0.0, min(1.0, (980 - y) / 520)) ** 0.8))
grad = grad.resize((W, H))
cola = Image.new("RGB", (W, H), (150, 8, 14))
cd = ImageDraw.Draw(cola)
for y in range(0, 900, 4):  # darker toward the very top
    cd.line([(0, y), (W, y)], fill=(int(90 + 60 * y / 900), 4, int(8 + 6 * y / 900)))
img = Image.composite(cola, img, grad)
# fizz bubbles rising in the cola
fz = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fz); rnd = random.Random(7)
for _ in range(140):
    x, y = rnd.uniform(0, W), rnd.uniform(0, 940) ** 1.0; r = rnd.uniform(4, 22) * (1 - y / 1400)
    a = int(rnd.uniform(60, 150) * (1 - y / 1100))
    fd.ellipse((x - r, y - r, x + r, y + r), outline=(255, 210, 200, a), width=max(2, int(r / 5)))
    fd.ellipse((x - r * 0.45, y - r * 0.6, x - r * 0.1, y - r * 0.25), fill=(255, 235, 230, a))
img.paste(fz, (0, 0), fz)

# blue water glow + light rays from the bottle
glow = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(glow)
for rr, v in ((420, 70), (300, 120), (190, 190), (110, 255)): gd.ellipse((bx - rr, by - rr, bx + rr, by + rr), fill=v)
rays = Image.new("L", (W, H), 0); rd = ImageDraw.Draw(rays)
import math
for k in range(14):
    a = k / 14 * 2 * math.pi + 0.2; L = 900
    rd.polygon([(bx, by), (bx + L * math.cos(a - 0.05), by + L * math.sin(a - 0.05)), (bx + L * math.cos(a + 0.05), by + L * math.sin(a + 0.05))], fill=70)
light = ImageChops.add(glow.filter(ImageFilter.GaussianBlur(70)), rays.filter(ImageFilter.GaussianBlur(14)))
img = ImageChops.screen(img, Image.merge("RGB", (light.point(lambda v: int(v * 0.35)), light.point(lambda v: int(v * 0.75)), light)))

# soft vignette
vig = Image.new("L", (W, H), 0); ImageDraw.Draw(vig).ellipse((-320, -200, W + 320, H + 260), fill=255)
img = Image.composite(img, Image.new("RGB", (W, H), (10, 0, 2)), vig.filter(ImageFilter.GaussianBlur(160)))

def text_block(lines, y, glow_rgb):
    global img
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gl = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(txt); g = ImageDraw.Draw(gl)
    for text, col, size in lines:
        while True:
            f = ImageFont.truetype(F, size)
            if d.textlength(text, font=f) <= W - 70 or size <= 60: break
            size -= 2
        x = (W - d.textlength(text, font=f)) / 2
        g.text((x, y), text, font=f, fill=255, stroke_width=26)
        d.text((x + 8, y + 10), text, font=f, fill=(0, 0, 0, 170), stroke_width=12, stroke_fill=(0, 0, 0, 170))
        d.text((x, y), text, font=f, fill=col + (255,), stroke_width=11, stroke_fill=(0, 0, 0, 255))
        y += int(size * 1.12)
    gb = gl.filter(ImageFilter.GaussianBlur(30))
    img = Image.composite(Image.new("RGB", (W, H), glow_rgb), img, gb.point(lambda v: int(v * 0.8)))
    img.paste(txt, (0, 0), txt)

text_block([("THE TOWN THAT", (255, 255, 255), 130), ("DRINKS ONLY", (255, 255, 255), 150), ("COKE", (255, 40, 40), 300)], 90, (255, 30, 20))
img.save(out, quality=95)
print("thumb", out)
