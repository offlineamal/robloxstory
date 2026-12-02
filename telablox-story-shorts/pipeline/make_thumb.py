"""Horror Shorts thumbnail (1080x1920): Grandpa's grin + terrified family + the title with a red glow.
usage: python make_thumb.py <render.png> <out.jpg>"""
import sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageChops

src, out = sys.argv[1:3]
W, H = 1080, 1920
F = "C:/Windows/Fonts/ariblk.ttf"
LINES = [("WHOEVER LAUGHS", (255, 255, 255)), ("LAST AT DINNER", (255, 255, 255)), ("DISAPPEARS", (235, 20, 20))]

img = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
img = ImageEnhance.Contrast(img).enhance(1.15); img = ImageEnhance.Color(img).enhance(1.1)
# glow on the bright red face
br = img.filter(ImageFilter.GaussianBlur(40)); img = ImageChops.screen(img, ImageEnhance.Brightness(br).enhance(0.55))
# vignette
vig = Image.new("L", (W, H), 0); ImageDraw.Draw(vig).ellipse((-260, 300, W + 260, H + 420), fill=255)
img = Image.composite(img, Image.new("RGB", (W, H), (0, 0, 0)), vig.filter(ImageFilter.GaussianBlur(170)))

# text layer + red glow layer
txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); glow = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(txt); g = ImageDraw.Draw(glow)
y = 95
for text, col in LINES:
    size = 160
    while True:
        f = ImageFont.truetype(F, size)
        if d.textlength(text, font=f) <= W - 80 or size <= 60: break
        size -= 2
    tw = d.textlength(text, font=f); x = (W - tw) / 2
    g.text((x, y), text, font=f, fill=255, stroke_width=22)
    d.text((x, y), text, font=f, fill=col + (255,), stroke_width=10, stroke_fill=(0, 0, 0, 255))
    y += int(size * 1.17)
gl = glow.filter(ImageFilter.GaussianBlur(28))
img = Image.composite(Image.new("RGB", (W, H), (200, 0, 0)), img, gl.point(lambda v: int(v * 0.85)))
img.paste(txt, (0, 0), txt)
img.save(out, quality=95)
print("thumb", out)
