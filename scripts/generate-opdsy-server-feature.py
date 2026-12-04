#!/usr/bin/env python3
"""Generate the OPDSy Server feature graphic (1024x500) in the OPDSy house style.

The backdrop is a Pillow port of the tilted cover shelf in the opdsy-promo
Remotion project (video/src/Shelf.tsx and FeatureGraphic.tsx), using the same
covers, so it matches the OPDSy feature graphic. Real server screenshots sit
in tilted browser windows on the right.

Rendered at 2048x1000 (the Remotion composition size) and downscaled with
Lanczos.
"""
import json
import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

SS = 2
W, H = 1024 * SS, 500 * SS

PROMO = "/Users/Faesel.Saeed/Code/faesel/opdsy-promo/video"
COVERS = json.load(open(f"{PROMO}/src/timings.json"))["covers"]
SORA = f"{PROMO}/public/fonts/Sora-Bold.ttf"
AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
DEMI = 2

ROOT = "/Users/Faesel.Saeed/Code/faesel/binary-meadow/public"
SHOTS = f"{ROOT}/screenshots/opdsy-server"
ICON = f"{ROOT}/apps/opdsy.png"
OUT = f"{ROOT}/apps/opdsy-server-feature.png"

CW, CH, GAP, COLUMNS, ROWS = 250, 375, 46, 14, 10
TINT = (0x6A, 0x4B, 0xFF)
KEYWORD = (196, 184, 255)
CHROME = (30, 27, 44)


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def lerp(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def stops_at(stops, t):
    t = min(max(t, 0.0), 1.0)
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if t <= p1:
            return lerp(c0, c1, (t - p0) / (p1 - p0) if p1 > p0 else 0)
    return stops[-1][1]


def radial(cx, cy, rx, ry, stops, mode):
    sw, sh = 256, 125
    img = Image.new(mode, (sw, sh))
    px = img.load()
    for y in range(sh):
        for x in range(sw):
            dx = (x + 0.5) / sw * W - cx * W
            dy = (y + 0.5) / sh * H - cy * H
            px[x, y] = stops_at(stops, math.hypot(dx / (rx * W), dy / (ry * H)))
    return img.resize((W, H), Image.BILINEAR)


def horizontal(width, stops, mode):
    row = Image.new(mode, (width, 1))
    px = row.load()
    for x in range(width):
        px[x, 0] = stops_at(stops, (x + 0.5) / width)
    return row


def rounded_mask(size, radius):
    up = (size[0] * 4, size[1] * 4)
    m = Image.new("L", up, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, up[0], up[1]], radius=radius * 4, fill=255)
    return m.resize(size, Image.LANCZOS)


COVER_SHEEN = horizontal(CW, [
    (0.0, (0, 0, 0, 77)), (0.03, (255, 255, 255, 36)), (0.07, (0, 0, 0, 0)),
    (0.6, (255, 255, 255, 15)), (1.0, (0, 0, 0, 20)),
], "RGBA").resize((CW, CH))


def cover(name):
    img = Image.open(f"{PROMO}/public/covers/{name}").convert("RGB")
    s = max(CW / img.width, CH / img.height)
    img = img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)
    left, top = (img.width - CW) // 2, (img.height - CH) // 2
    img = img.crop((left, top, left + CW, top + CH)).convert("RGBA")
    img.alpha_composite(COVER_SHEEN)
    img.putalpha(rounded_mask((CW, CH), 4))
    return img


def shelf():
    bg = radial(0.65, 0.45, 0.8, 0.9, [
        (0.0, hexrgb("#3B2A7A")), (0.55, hexrgb("#241A4D")), (1.0, hexrgb("#120E24")),
    ], "RGB").convert("RGBA")

    gw = COLUMNS * CW + (COLUMNS - 1) * GAP
    gh = ROWS * CH + (ROWS - 1) * GAP
    pad = 120
    grid = Image.new("RGBA", (gw + pad * 2, gh + pad * 2), (0, 0, 0, 0))
    shade = Image.new("L", grid.size, 0)
    sd = ImageDraw.Draw(shade)
    covers = {}
    step = CH + GAP
    for c in range(COLUMNS):
        near = c % 2 == 0
        shift = (0 if near else step / 2) - step
        scale = 1 if near else 0.93
        col_cx, col_cy = c * (CW + GAP) + CW / 2, gh / 2
        for r in range(ROWS):
            name = COVERS[(c * 5 + r * 3) % len(COVERS)]
            if name not in covers:
                covers[name] = cover(name)
            img = covers[name]
            y = r * step + shift
            w, h = CW * scale, CH * scale
            x0 = col_cx - w / 2
            y0 = col_cy + (y + CH / 2 - col_cy) * scale - h / 2
            if not near:
                img = img.resize((round(w), round(h)), Image.LANCZOS)
                rgb = img.convert("RGB").point(lambda p: round(p * 0.82))
                rgb.putalpha(img.split()[3])
                img = rgb
            px, py = round(x0) + pad, round(y0) + pad
            sd.rounded_rectangle([px - 10, py + 22, px - 10 + img.width, py + 22 + img.height], radius=4, fill=140)
            grid.alpha_composite(img, (px, py))
    shadow = Image.new("RGBA", grid.size, (8, 7, 15, 0))
    shadow.putalpha(shade.filter(ImageFilter.GaussianBlur(17)))
    shadow.alpha_composite(grid)
    rotated = shadow.rotate(32, resample=Image.BICUBIC, expand=True)
    bg.alpha_composite(rotated, ((W - rotated.width) // 2, (H - rotated.height) // 2))

    ts = [v / 255 for v in TINT]
    lum_s = 0.3 * ts[0] + 0.59 * ts[1] + 0.11 * ts[2]
    luts = [[], [], []]
    for v in range(256):
        lb = v / 255
        c = [x + (lb - lum_s) for x in ts]
        lo, hi = min(c), max(c)
        if lo < 0:
            c = [lb + (x - lb) * lb / (lb - lo) for x in c]
        if hi > 1:
            c = [lb + (x - lb) * (1 - lb) / (hi - lb) for x in c]
        for i in range(3):
            luts[i].append(round(min(max(c[i], 0), 1) * 255))
    base = bg.convert("RGB")
    lum = base.convert("L", (0.3, 0.59, 0.11, 0))
    tinted = Image.merge("RGB", [lum.point(luts[i]) for i in range(3)])
    out = Image.blend(base, tinted, 0.32).convert("RGBA")

    vignette = radial(0.6, 0.5, 0.9, 0.8, [
        (0.0, (8, 7, 15, 0)), (0.4, (8, 7, 15, 0)), (1.0, (8, 7, 15, 166)),
    ], "RGBA")
    out.alpha_composite(vignette)
    left = horizontal(W, [
        (0.0, (8, 7, 15, 240)), (0.32, (8, 7, 15, 200)), (0.52, (8, 7, 15, 64)), (0.7, (8, 7, 15, 0)), (1.0, (8, 7, 15, 0)),
    ], "RGBA").resize((W, H))
    out.alpha_composite(left)
    return out


def browser(shot_path, width, brightness=1.0):
    src = Image.open(shot_path).convert("RGB")
    if brightness != 1.0:
        src = src.point(lambda p: round(p * brightness))
    bar = 44
    screen_h = round(width * src.height / src.width)
    chrome = lerp((0, 0, 0), CHROME, brightness)
    win = Image.new("RGBA", (width, screen_h + bar), chrome + (255,))
    win.paste(src.resize((width, screen_h), Image.LANCZOS), (0, bar))
    d = ImageDraw.Draw(win)
    r = 8
    for i, c in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        cx, cy = 28 + i * 28, bar // 2
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=lerp((0, 0, 0), c, brightness))
    win.putalpha(rounded_mask(win.size, 20))
    return win


def place(img, layer, x, y, angle):
    rotated = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    a = rotated.split()[3].point(lambda p: min(p, 170))
    sh = Image.new("RGBA", rotated.size, (0, 0, 0, 0))
    sh.putalpha(a)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(48)), (x + 32, y + 48))
    img.alpha_composite(rotated, (x, y))


img = shelf()

place(img, browser(f"{SHOTS}/06-dashboard.jpg", 920, 0.78), 1240, -120, -8)
place(img, browser(f"{SHOTS}/01-web-library.jpg", 1040), 900, 156, -8)
place(img, browser(f"{SHOTS}/10-audiobook.jpg", 680, 0.92), 1520, 570, -8)

d = ImageDraw.Draw(img)
LX = 120

icon_size = 150
icon = Image.open(ICON).convert("RGBA").resize((icon_size, icon_size), Image.LANCZOS)
icon.putalpha(ImageChops.multiply(icon.split()[3], rounded_mask(icon.size, 33)))
icon_y = 110
ish = Image.new("RGBA", (icon_size + 200, icon_size + 200), (0, 0, 0, 0))
ImageDraw.Draw(ish).rounded_rectangle([100, 116, 100 + icon_size, 116 + icon_size], radius=33, fill=(0, 0, 0, 128))
img.alpha_composite(ish.filter(ImageFilter.GaussianBlur(20)), (LX - 100, icon_y - 100))
img.alpha_composite(icon, (LX, icon_y))

wx = LX + icon_size + 42
d.text((wx, icon_y + icon_size / 2 - 18), "OPDSy", font=ImageFont.truetype(SORA, 120), fill="white", anchor="ls")
d.text((wx + 4, icon_y + icon_size / 2 + 50), "SERVER", font=ImageFont.truetype(SORA, 44), fill=KEYWORD, anchor="ls")

hf = ImageFont.truetype(SORA, 96)
for i, line in enumerate(["Self-hosted.", "Open source.", "Yours."]):
    d.text((LX, 340 + i * 112), line, font=hf, fill="white")

kf = ImageFont.truetype(AVENIR, 38, index=DEMI)
d.text((LX, 742), "Books  \u00b7  Comics  \u00b7  Audiobooks", font=kf, fill=KEYWORD)
d.text((LX, 800), "OPDS 1.2 & 2.0  \u00b7  Web reader", font=kf, fill=KEYWORD)

out = img.convert("RGB").resize((W // SS, H // SS), Image.LANCZOS)
out.save(OUT, quality=95)
print(f"wrote {OUT} ({W // SS}x{H // SS})")
