#!/usr/bin/env python3
"""Generate the OPDSy Server feature graphic (1024x500) in the OPDSy house style.

Dark purple backdrop built from a blurred, darkened web library screenshot,
the OPDSy icon, wordmark and a bold three line headline on the left; three
real server screenshots in tilted browser windows on the right.

Everything is rendered at 2x and downscaled with Lanczos so rounded corners
and text stay smoothly anti-aliased.
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SS = 2
W, H = 1024 * SS, 500 * SS

AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
HEAVY, BOLD, DEMI = 8, 0, 2

ROOT = "/Users/Faesel.Saeed/Code/faesel/binary-meadow/public"
SHOTS = f"{ROOT}/screenshots/opdsy-server"
ICON = f"{ROOT}/apps/opdsy.png"
OUT = f"{ROOT}/apps/opdsy-server-feature.png"

WHITE = (255, 255, 255)
KEYWORD = (190, 180, 230)
CHROME = (30, 27, 44)


def font(index, sz):
    return ImageFont.truetype(AVENIR, sz * SS, index=index)


def rounded_mask(size, radius):
    up = (size[0] * 4, size[1] * 4)
    m = Image.new("L", up, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, up[0], up[1]], radius=radius * 4, fill=255)
    return m.resize(size, Image.LANCZOS)


def browser(shot_path, width):
    width *= SS
    src = Image.open(shot_path).convert("RGB")
    sw, sh = src.size
    bar = 22 * SS
    screen_h = round(width * sh / sw)
    win = Image.new("RGBA", (width, screen_h + bar), CHROME + (255,))
    win.paste(src.resize((width, screen_h), Image.LANCZOS), (0, bar))
    d = ImageDraw.Draw(win)
    r = 4 * SS
    for i, c in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        cx, cy = 14 * SS + i * 14 * SS, bar // 2
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
    win.putalpha(rounded_mask(win.size, 10 * SS))
    return win


def shadow(layer, blur, alpha=170):
    a = layer.split()[3].point(lambda p: min(p, alpha))
    black = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    black.paste((0, 0, 0), (0, 0), a)
    return black.filter(ImageFilter.GaussianBlur(blur * SS))


def place(img, layer, x, y, angle):
    rotated = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    sh = shadow(rotated, 24)
    img.alpha_composite(sh, (x + 16 * SS, y + 24 * SS))
    img.alpha_composite(rotated, (x, y))


bg_src = Image.open(f"{SHOTS}/01-web-library.jpg").convert("RGB")
bg_src = bg_src.crop((140, 60, 1280, 620)).resize((W, H), Image.LANCZOS)
img = bg_src.filter(ImageFilter.GaussianBlur(14 * SS)).convert("RGBA")
tint = Image.new("RGBA", (W, H), (18, 12, 48, 165))
img.alpha_composite(tint)
fade = Image.new("L", (W, H))
fp = fade.load()
for x in range(W):
    v = int(225 * max(0.0, 1 - x / (W * 0.55)))
    for y in range(H):
        fp[x, y] = v
img.paste((10, 8, 22, 255), (0, 0), fade)

place(img, browser(f"{SHOTS}/06-dashboard.jpg", 460), 620 * SS, -60 * SS, -8)
place(img, browser(f"{SHOTS}/01-web-library.jpg", 520), 450 * SS, 78 * SS, -8)
place(img, browser(f"{SHOTS}/10-audiobook.jpg", 340), 760 * SS, 285 * SS, -8)

d = ImageDraw.Draw(img)
LX = 60 * SS

icon_size = 72 * SS
icon = Image.open(ICON).convert("RGBA").resize((icon_size, icon_size), Image.LANCZOS)
icon.putalpha(Image.composite(icon.split()[3], Image.new("L", icon.size, 0),
                              rounded_mask(icon.size, 18 * SS)))
img.alpha_composite(icon, (LX, 58 * SS))

d.text((LX + icon_size + 18 * SS, 56 * SS), "OPDSy", font=font(BOLD, 44), fill=WHITE)
d.text((LX + icon_size + 20 * SS, 106 * SS), "SERVER", font=font(DEMI, 20), fill=KEYWORD)

hf = font(HEAVY, 50)
for i, line in enumerate(["Self-hosted.", "Open source.", "Yours."]):
    d.text((LX, (172 + i * 64) * SS), line, font=hf, fill=WHITE)

d.text((LX, 392 * SS), "Books  \u00b7  Comics  \u00b7  Audiobooks", font=font(DEMI, 20), fill=KEYWORD)
d.text((LX, 422 * SS), "OPDS 1.2 & 2.0  \u00b7  Web reader", font=font(DEMI, 20), fill=KEYWORD)

out = img.convert("RGB").resize((W // SS, H // SS), Image.LANCZOS)
out.save(OUT, quality=95)
print(f"wrote {OUT} ({W // SS}x{H // SS})")
