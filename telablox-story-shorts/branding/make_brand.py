"""Telablox Animationz branding: flat pizza mascot in sharp cartoon shades.
  profile picture: white pizza silhouette + sharp shades on a red radial gradient (800x800) -> brand_pfp.png
  banner: red wave / halftone-dot background only (2560x1440) -> brand_banner.png"""
import math, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

INK = (22, 22, 24); WHITE = (255, 255, 255); PEP = (205, 28, 28)
FONT = "C:/Windows/Fonts/ariblk.ttf"

def rot(p, ang):
    ca, sa = math.cos(ang), math.sin(ang); return (p[0] * ca - p[1] * sa, p[0] * sa + p[1] * ca)

def pizza_layers(size, ang=math.radians(-8)):
    """Returns (body mask, ink layer RGBA, pepperoni mask) for a pizza of `size` px; drawing space is unit coords
    centred on the canvas: slice tip down, crust on top."""
    S = size; K = 0.84      # keep the whole slice (crust ends included) inside the layer after rotation
    Lf = lambda x, y: ((rot((x * K, (y + 0.03) * K), ang)[0] + 0.5) * S, (rot((x * K, (y + 0.03) * K), ang)[1] + 0.5) * S)
    body = Image.new("L", (S, S), 0); bd = ImageDraw.Draw(body)
    # slice + cheese drips
    bd.polygon([Lf(-0.40, -0.30), Lf(0.40, -0.30), Lf(0.02, 0.47), Lf(-0.02, 0.47)], fill=255)
    for (x, y, w, h) in [(-0.235, -0.02, 0.05, 0.13), (0.205, 0.02, 0.045, 0.10)]:   # cheese drips hanging off the edges
        bd.polygon([Lf(x - w, y - 0.12), Lf(x + w, y - 0.12), Lf(x + w, y + h), Lf(x - w, y + h)], fill=255)
        c = Lf(x, y + h); rr = w * K * S; bd.ellipse((c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr), fill=255)
    # crust: chunky rounded band with a bumpy top
    crust = [Lf(-0.47, -0.27)]
    for k in range(41):
        u = k / 40; x = -0.47 + 0.94 * u; y = -0.40 - 0.03 * math.sin(math.pi * u) - 0.018 * math.sin(u * math.pi * 7)
        crust.append(Lf(x, y))
    crust += [Lf(0.47, -0.27), Lf(0.42, -0.22), Lf(-0.42, -0.22)]
    bd.polygon(crust, fill=255)
    for sx in (-1, 1):
        c = Lf(sx * 0.445, -0.325); rr = 0.075 * K * S; bd.ellipse((c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr), fill=255)
    pep = Image.new("L", (S, S), 0); pd = ImageDraw.Draw(pep)
    for (x, y, r) in [(-0.045, 0.305, 0.05), (0.075, 0.265, 0.033), (0.02, 0.395, 0.028)]:
        c = Lf(x, y); rr = r * K * S; pd.ellipse((c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr), fill=255)
    ink = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(ink)
    # crust line
    line = [Lf(-0.43, -0.255)] + [Lf(-0.43 + 0.86 * k / 30, -0.255 + 0.012 * math.sin(math.pi * k / 30)) for k in range(31)]
    d.line(line, fill=INK + (255,), width=max(2, int(S * 0.016)), joint="curve")
    # cartoon shades: pointed bow-tie shape with softened corners, fitted inside the slice, white shine streaks
    Y = 0.04   # no mouth now, so the shades sit a little lower, centred on the face
    shades = [Lf(-0.345, -0.21 + Y), Lf(-0.02, -0.085 + Y), Lf(0.02, -0.085 + Y), Lf(0.35, -0.225 + Y),
              Lf(0.155, 0.05 + Y), Lf(0.03, -0.02 + Y), Lf(-0.03, -0.02 + Y), Lf(-0.15, 0.06 + Y)]
    sm_ = Image.new("L", (S, S), 0); ImageDraw.Draw(sm_).polygon(shades, fill=255)
    sm_ = sm_.filter(ImageFilter.GaussianBlur(S * 0.012)).point(lambda v: 255 if v > 140 else 0)      # rounded cartoon corners
    sm_ = sm_.filter(ImageFilter.GaussianBlur(1.5))
    ink.paste(Image.new("RGBA", (S, S), INK + (255,)), (0, 0), sm_)
    st = Image.new("L", (S, S), 0); sd = ImageDraw.Draw(st)
    for x0, w in [(-0.245, 0.05), (-0.175, 0.02), (0.075, 0.05), (0.145, 0.02)]:      # shine: one fat + one thin streak per lens
        sd.polygon([Lf(x0 + 0.06, -0.30 + Y), Lf(x0 + w + 0.06, -0.30 + Y), Lf(x0 + w - 0.04, 0.12 + Y), Lf(x0 - 0.04, 0.12 + Y)], fill=255)
    inner = sm_.filter(ImageFilter.MinFilter(int(S * 0.02) | 1))       # keep the shine off the rim so it reads as a lens
    ink.paste(Image.new("RGBA", (S, S), WHITE + (255,)), (0, 0), ImageChops.multiply(st, inner))
    return body, ink, pep

def put_pizza(canvas, cx, cy, size, outline=0, pep_col=PEP, body_col=WHITE, shadow=0.0):
    body, ink, pep = pizza_layers(size)
    x0, y0 = int(cx - size / 2), int(cy - size / 2)
    if shadow:
        sh = body.filter(ImageFilter.MaxFilter(outline * 2 + 1 if outline else 1)).filter(ImageFilter.GaussianBlur(size * 0.02))
        canvas.paste(Image.new("RGB", (size, size), (0, 0, 0)), (x0 + int(size * 0.015), y0 + int(size * 0.025)), sh.point(lambda v: int(v * shadow)))
    if outline:
        ol = body.filter(ImageFilter.MaxFilter(outline * 2 + 1))
        canvas.paste(Image.new("RGB", (size, size), INK), (x0, y0), ol)
    canvas.paste(Image.new("RGB", (size, size), body_col), (x0, y0), body)
    canvas.paste(Image.new("RGB", (size, size), pep_col), (x0, y0), ImageChops.multiply(pep, body))
    canvas.paste(ink, (x0, y0), ink)

# ---------------------------------------------------------------- profile picture
def pfp():
    S = 3200
    img = Image.new("RGB", (S, S)); px = img.load()
    for y in range(0, S, 4):
        for x in range(0, S, 4):
            r = min(1.0, math.hypot(x - S * 0.42, y - S * 0.40) / (S * 0.85))
            c = (int(212 - 95 * r), int(10 - 6 * r), int(10 - 6 * r))
            for dy in range(4):
                for dx in range(4): px[x + dx, y + dy] = c
    put_pizza(img, S // 2, int(S * 0.52), int(S * 0.9), pep_col=(150, 0, 0))
    img = img.resize((800, 800), Image.LANCZOS); img.save("brand_pfp.png"); return img

# ---------------------------------------------------------------- banner
def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def banner():
    W, H = 2560, 1440
    img = Image.new("RGB", (W, H), WHITE); d = ImageDraw.Draw(img)
    YEL, LIME, GRN, DGRN = (240, 85, 45), (235, 55, 40), (205, 28, 28), (125, 6, 10)
    TXT_YEL = (255, 222, 40)
    def dot_circle(cx, cy, R, step, dr):
        for y in range(int(cy - R), int(cy + R), step):
            for x in range(int(cx - R), int(cx + R), step):
                dd = math.hypot(x - cx, y - cy)
                if dd < R:
                    t = dd / R; col = lerp(YEL, GRN, min(1, t * 1.1)); r = dr * (1 - 0.25 * t)
                    d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    def ring(cx, cy, R, w, col=GRN): d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=col, width=w)
    # halftone circles + rings (behind the waves)
    dot_circle(240, 170, 110, 22, 7); dot_circle(1000, 640, 330, 40, 13); dot_circle(1760, 400, 130, 22, 7)
    dot_circle(2330, 230, 120, 22, 7); dot_circle(2230, 1010, 260, 32, 10)
    ring(360, 270, 78, 16); ring(820, 180, 62, 14); ring(1190, 470, 190, 16); ring(1730, 160, 68, 14)
    ring(2390, 640, 330, 18); ring(1700, 1120, 330, 18); ring(250, 1150, 120, 16, LIME)
    # waves: dark-green band then lime band then yellow-lime fill, flowing left-high to right-low
    def wave(off):
        pts = []
        for x in range(0, W + 1, 20):
            t = x / W
            y = 520 + off + 560 * t + 170 * math.sin(t * math.pi * 2.2 + 0.7) - 90 * math.sin(t * math.pi * 4.1)
            pts.append((x, y))
        return pts + [(W, H), (0, H)]
    for off, col in [(0, DGRN), (40, GRN), (85, LIME)]:
        d.polygon(wave(off), fill=col)
    # yellow glow inside the main fill
    fill = Image.new("L", (W, H), 0); ImageDraw.Draw(fill).polygon(wave(85), fill=255)
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse((-300, 700, 1300, 1900), fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(220))
    img.paste(Image.new("RGB", (W, H), YEL), (0, 0), ImageChops.multiply(glow, fill))
    d = ImageDraw.Draw(img)
    # white dot grid on the lower-left (like the reference)
    for y in range(1030, 1400, 28):
        for x in range(30, 210, 28): d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=WHITE)

    # --- mascot + name inside the TV/desktop/mobile safe area (1546x423 centred)
    sx0, sy0, sx1, sy1 = (W - 1546) // 2, (H - 423) // 2, (W + 1546) // 2, (H + 423) // 2
    img.save("brand_banner.png")
    # safe-area preview
    pv = img.copy(); pd = ImageDraw.Draw(pv); pd.rectangle((sx0, sy0, sx1, sy1), outline=(255, 0, 255), width=6)
    os.makedirs("test", exist_ok=True); pv.resize((1280, 720), Image.LANCZOS).save("test/banner_safe_preview.jpg", quality=90)
    return img

if __name__ == "__main__":
    pfp(); banner(); print("brand ok")
