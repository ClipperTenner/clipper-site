"""Draws site/icon.png: neon blue bolt over a retro striped sunset with palms, name in graffiti style.

Usage: python make_icon.py [font.ttf]
"""
import math
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 1024
FONT = sys.argv[1] if len(sys.argv) > 1 else "/System/Library/Fonts/Supplemental/Chalkduster.ttf"


def glow(img, draw_fn, colors):
    """Draw the same shape several times: blurred wide halos first, crisp core last."""
    for color, blur, grow in colors:
        layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        draw_fn(ImageDraw.Draw(layer), color, grow)
        if blur:
            layer = layer.filter(ImageFilter.GaussianBlur(blur))
        img.alpha_composite(layer)


# --- sky: deep night blue at the top fading to hot pink/purple at the horizon
img = Image.new("RGBA", (S, S))
px = img.load()
horizon = 640
for y in range(S):
    t = min(y / horizon, 1)
    r = int(8 + (190 - 8) * t ** 2)
    g = int(10 + (20 - 10) * t)
    b = int(60 + (170 - 60) * t)
    for x in range(S):
        px[x, y] = (r, g, b, 255)

# --- striped sunset sun, glowing electric blue to cyan
sun = Image.new("RGBA", (S, S), (0, 0, 0, 0))
sd = ImageDraw.Draw(sun)
cx, cy, R = S // 2, 600, 300
for y in range(cy - R, cy + 1):
    t = (y - (cy - R)) / R
    col = (int(40 + 0 * t), int(240 - 120 * t), 255, 255)
    half = int(math.sqrt(max(R * R - (y - cy) ** 2, 0)))
    sd.line([(cx - half, y), (cx + half, y)], fill=col)
# retro cut-out stripes that get thicker toward the horizon
for i, h in enumerate([6, 9, 12, 16, 20, 26]):
    y = cy - 150 + i * 30
    sd.rectangle([0, y, S, y + h], fill=(0, 0, 0, 0))
halo = sun.filter(ImageFilter.GaussianBlur(40))
img.alpha_composite(halo)
img.alpha_composite(sun)

# --- ground: dark with a neon pink grid
ground = ImageDraw.Draw(img)
ground.rectangle([0, cy, S, S], fill=(14, 6, 40, 255))
for i in range(-12, 13):
    ground.line([(cx, cy), (cx + i * 140, S)], fill=(255, 40, 200, 255), width=3)
y, step = cy + 8, 10
while y < S:
    ground.line([(0, y), (S, y)], fill=(255, 40, 200, 255), width=3)
    step *= 1.35
    y += int(step)


# --- palm silhouettes on both sides
def palm(d, base_x, lean):
    pts = []
    for i in range(30):
        t = i / 29
        pts.append((base_x + lean * t ** 1.6 * 160, 760 - t * 470))
    d.line(pts, fill=(10, 0, 25, 255), width=26, joint="curve")
    top = pts[-1]
    for ang in (-170, -140, -110, -70, -40, -10, 20):
        a = math.radians(ang)
        tip = (top[0] + math.cos(a) * 200, top[1] + math.sin(a) * 90 + 70)
        mid = ((top[0] + tip[0]) / 2, (top[1] + tip[1]) / 2 - 40)
        d.polygon([top, (mid[0], mid[1] - 18), tip, (mid[0], mid[1] + 18)], fill=(10, 0, 25, 255))


pd = ImageDraw.Draw(img)
palm(pd, 120, 1)
palm(pd, 905, -1)

# --- neon lightning bolt in bright glowing blue with a white-hot core
bolt = [(560, 120), (360, 470), (500, 470), (440, 700), (680, 360), (530, 360), (620, 120)]


def draw_bolt(d, color, grow):
    if grow:
        d.line(bolt + [bolt[0]], fill=color, width=grow, joint="curve")
    d.polygon(bolt, fill=color)


glow(img, draw_bolt, [((0, 160, 255, 255), 50, 70), ((0, 220, 255, 255), 18, 30),
                      ((180, 245, 255, 255), 0, 10), ((40, 190, 255, 255), 0, 0)])
# white-hot center streak
core = [(585, 150), (420, 455), (515, 455), (470, 620)]
ImageDraw.Draw(img).line(core, fill=(235, 252, 255, 255), width=10, joint="curve")

# --- name in graffiti style: thick dark outline, 3D drop, neon glow, paint drips
lines = ["ClipperTenner"]
size = 220
font = ImageFont.truetype(FONT, size)
probe = ImageDraw.Draw(img)
while max(probe.textlength(l, font=font) for l in lines) > 940:
    size -= 4
    font = ImageFont.truetype(FONT, size)
y0 = S - int(size * 1.25) - 70


def draw_text(d, color, grow, dx=0, dy=0):
    y = y0
    for l in lines:
        w = d.textlength(l, font=font)
        d.text(((S - w) / 2 + dx, y + dy), l, font=font, fill=color, stroke_width=grow, stroke_fill=color)
        y += int(size * 0.95)


glow(img, lambda d, c, g: draw_text(d, c, g), [((0, 200, 255, 255), 24, 18)])
td = ImageDraw.Draw(img)
draw_text(td, (20, 0, 50, 255), 16, dx=10, dy=12)         # 3D drop shadow
draw_text(td, (20, 0, 50, 255), 16)                       # outline
draw_text(td, (255, 222, 0, 255), 5)                      # yellow fill with fat edge
# a few paint drips under the letters
for x, ln in [(300, 46), (455, 30), (610, 52), (720, 26)]:
    yb = y0 + int(size * 1.02)
    td.rounded_rectangle([x, yb, x + 12, yb + ln], 6, fill=(255, 222, 0, 255))
    td.ellipse([x - 3, yb + ln - 6, x + 15, yb + ln + 12], fill=(255, 222, 0, 255))

img.convert("RGB").save("icon.png")
print("saved icon.png with font", FONT)
