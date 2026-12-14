#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot proudly hoists its first sourdough.

Deterministic PIL illustration, rendered at 2x and downscaled to 1024x1024.
Writes /output/entry.png (falls back to ./output/entry.png locally).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor
W = H = 1024 * S
rng = random.Random(20261214)

INK = (74, 44, 34, 255)
CREAM = (255, 243, 222, 255)


def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))


def vgrad(img, top, bottom, y0=0, y1=None):
    y1 = H if y1 is None else y1
    d = ImageDraw.Draw(img)
    for y in range(y0, y1, 4):
        d.rectangle([0, y, W, y + 4], fill=lerp(top, bottom, (y - y0) / max(1, y1 - y0)))


def smooth_poly(pts, samples=14):
    """Catmull-Rom closed spline through pts."""
    out = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in range(2)))
    return out


def blob(d, pts, fill, outline=None, width=0):
    d.polygon(smooth_poly(pts), fill=fill)
    if outline:
        d.line(smooth_poly(pts) + [smooth_poly(pts)[0]], fill=outline,
               width=width, joint="curve")


def ellipse_grad(base, box, inner, outer, steps=20):
    """Soft radial-ish shaded ellipse (drawn on a cropped tile)."""
    x0, y0 = int(box[0]) - 4, int(box[1]) - 4
    tile = Image.new("RGBA", (int(box[2]) - x0 + 4, int(box[3]) - y0 + 4),
                     (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    cx, cy = (box[0] + box[2]) / 2 - x0, (box[1] + box[3]) / 2 - y0
    for i in range(steps, 0, -1):
        t = i / steps
        rx, ry = (box[2] - box[0]) / 2 * t, (box[3] - box[1]) / 2 * t
        # shift light toward upper-left as rings shrink
        ox, oy = -rx * 0.28 * (1 - t), -ry * 0.30 * (1 - t)
        d.ellipse([cx - rx + ox, cy - ry + oy, cx + rx + ox, cy + ry + oy],
                  fill=lerp(inner, outer, t ** 0.8))
    base.alpha_composite(tile, (x0, y0))
    return base


def soft_shadow(base, box, alpha=90, blur=26):
    pad = blur * 3
    x0, y0 = int(box[0]) - pad, int(box[1]) - pad
    tile = Image.new("RGBA", (int(box[2] - box[0]) + 2 * pad,
                              int(box[3] - box[1]) + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(tile).ellipse(
        [pad, pad, tile.width - pad, tile.height - pad],
        fill=(60, 30, 18, alpha))
    base.alpha_composite(tile.filter(ImageFilter.GaussianBlur(blur)),
                         (x0, y0))


def thick_line(d, pts, fill, width):
    d.line(pts, fill=fill, width=width, joint="curve")
    r = width // 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.34
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts, fill=fill)


def flour_puff(base, cx, cy, scale, alpha=210):
    half = int(150 * scale) + 40
    tile = Image.new("RGBA", (2 * half, 2 * half), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    for dx, dy, r in [(0, 0, 52), (-46, 14, 38), (48, 16, 40), (-22, -26, 34),
                      (26, -22, 30), (0, 26, 42)]:
        d.ellipse([half + (dx - r) * scale, half + (dy - r * 0.78) * scale,
                   half + (dx + r) * scale, half + (dy + r * 0.78) * scale],
                  fill=(255, 252, 244, alpha))
    base.alpha_composite(tile.filter(ImageFilter.GaussianBlur(10)),
                         (int(cx) - half, int(cy) - half))


def flour_speckles(d, cx, cy, rx, ry, n, rmax=9, alpha=235):
    for _ in range(n):
        a, rr = rng.uniform(0, math.tau), math.sqrt(rng.random())
        x, y = cx + rx * rr * math.cos(a), cy + ry * rr * math.sin(a)
        r = rng.uniform(2.5, rmax)
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7],
                  fill=(255, 253, 246, alpha))


# ---------------------------------------------------------------- kitchen
def kitchen(img):
    vgrad(img, (255, 214, 164, 255), (250, 176, 120, 255), 0, int(H * 0.74))
    d = ImageDraw.Draw(img)
    # subtle backsplash tiles
    for row in range(6):
        y = int(H * 0.52) + row * 74
        for col in range(9):
            x = col * 244 + (122 if row % 2 else 0) - 60
            d.rounded_rectangle([x, y, x + 228, y + 60], 14,
                                fill=(255, 226, 190, 70))
    # window, upper left, morning light
    wx, wy, ww, wh = 120, 110, 430, 500
    soft_shadow(img, [wx - 8, wy + 26, wx + ww + 30, wy + wh + 60], 60, 30)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([wx, wy, wx + ww, wy + wh], 46, fill=(146, 90, 58, 255))
    d.rounded_rectangle([wx + 26, wy + 26, wx + ww - 26, wy + wh - 26], 34,
                        fill=(255, 236, 190, 255))
    ellipse_grad(img, [wx - 60, wy - 40, wx + 330, wy + 330],
                 (255, 252, 224, 255), (255, 214, 150, 0))
    d = ImageDraw.Draw(img)
    d.line([wx + ww // 2, wy + 26, wx + ww // 2, wy + wh - 26],
           fill=(146, 90, 58, 255), width=20)
    d.line([wx + 26, wy + wh // 2, wx + ww - 26, wy + wh // 2],
           fill=(146, 90, 58, 255), width=20)
    # rolling hills through window
    blob(d, [(wx + 44, wy + wh - 110), (wx + 170, wy + wh - 196),
             (wx + 296, wy + wh - 122), (wx + ww - 44, wy + wh - 176),
             (wx + ww - 44, wy + wh - 44), (wx + 44, wy + wh - 44)],
         (250, 190, 128, 160))
    # light shaft
    lay = layer()
    ImageDraw.Draw(lay).polygon(
        [(wx + 60, wy + wh), (wx + ww, wy + wh), (1500, 1560), (760, 1560)],
        fill=(255, 240, 196, 52))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(38)))
    d = ImageDraw.Draw(img)
    # shelf with jars, upper right
    sx, sy = 1520, 430
    d.rounded_rectangle([sx - 30, sy + 150, sx + 470, sy + 186], 14,
                        fill=(146, 90, 58, 255))
    for i, (jw, jh, col) in enumerate([(104, 150, (232, 122, 92)),
                                       (88, 118, (244, 178, 92)),
                                       (112, 164, (168, 196, 140))]):
        jx = sx + i * 150
        d.rounded_rectangle([jx, sy + 150 - jh, jx + jw, sy + 152], 26,
                            fill=col + (255,), outline=INK, width=6)
        d.rounded_rectangle([jx + 12, sy + 150 - jh - 30, jx + jw - 12,
                             sy + 150 - jh + 8], 12, fill=(110, 66, 44, 255))
        d.rounded_rectangle([jx + 16, sy + 150 - jh + 34, jx + 40, sy + 118],
                            12, fill=(255, 255, 255, 90))
    # hanging pan + whisk
    d.line([1810, 560, 1810, 640], fill=INK, width=10)
    d.ellipse([1710, 640, 1910, 840], fill=(96, 104, 116, 255),
              outline=INK, width=7)
    d.ellipse([1752, 682, 1868, 798], fill=(140, 150, 164, 255))
    # counter
    cy = int(H * 0.78)
    vgrad(img, (196, 126, 76, 255), (146, 86, 50, 255), cy, H)
    d = ImageDraw.Draw(img)
    d.rectangle([0, cy, W, cy + 26], fill=(224, 156, 98, 255))
    for i in range(7):
        y = cy + 90 + i * 74
        d.line([0, y, W, y + rng.randint(-8, 8)], fill=(128, 74, 42, 110),
               width=5)
    for _ in range(46):
        x, y = rng.uniform(0, W), rng.uniform(cy + 50, H - 30)
        d.line([x, y, x + rng.uniform(60, 220), y], fill=(128, 74, 42, 70),
               width=4)
    return cy


def flour_bag(img, cx, cy):
    """Tipped-over flour bag spilling on the counter (left)."""
    soft_shadow(img, [cx - 230, cy + 66, cx + 330, cy + 150], 80, 22)
    d = ImageDraw.Draw(img)
    # spill
    blob(d, [(cx + 60, cy + 96), (cx + 300, cy + 70), (cx + 470, cy + 108),
             (cx + 330, cy + 148), (cx + 110, cy + 142)],
         (255, 251, 240, 255))
    flour_speckles(d, cx + 270, cy + 108, 210, 34, 60, 7)
    # bag body, leaning
    blob(d, [(cx - 190, cy + 110), (cx - 215, cy - 120), (cx - 120, cy - 240),
             (cx + 70, cy - 225), (cx + 165, cy - 90), (cx + 120, cy + 105)],
         (238, 214, 172, 255), INK, 8)
    blob(d, [(cx - 120, cy - 240), (cx + 70, cy - 225), (cx + 96, cy - 150),
             (cx - 96, cy - 158)], (222, 192, 146, 255))
    d.rounded_rectangle([cx - 132, cy - 252, cx + 86, cy - 196], 24,
                        fill=(206, 172, 124, 255), outline=INK, width=7)
    d.ellipse([cx - 96, cy - 128, cx + 80, cy + 62],
              fill=(252, 240, 214, 255), outline=(196, 138, 62, 255), width=7)
    # wheat emblem
    for i in range(4):
        yy = cy - 70 + i * 38
        d.line([cx - 8, yy + 44, cx - 8, yy - 30], fill=(196, 138, 62, 255),
               width=9)
        for sgn in (-1, 1):
            d.ellipse([cx - 8 + sgn * 46 - 17, yy - 22,
                       cx - 8 + sgn * 46 + 17, yy + 26],
                      fill=(226, 168, 82, 255))
    flour_speckles(d, cx - 10, cy - 40, 150, 150, 46, 10)
    flour_puff(img, cx + 190, cy - 60, 0.9, 170)


def bowl_and_eggs(img, cx, cy):
    soft_shadow(img, [cx - 200, cy + 60, cx + 210, cy + 130], 75, 20)
    d = ImageDraw.Draw(img)
    blob(d, [(cx - 195, cy - 60), (cx + 195, cy - 60), (cx + 130, cy + 78),
             (cx - 130, cy + 78)], (110, 168, 178, 255), INK, 8)
    d.ellipse([cx - 195, cy - 92, cx + 195, cy - 28], fill=(84, 138, 150, 255),
              outline=INK, width=7)
    d.ellipse([cx - 150, cy - 82, cx + 150, cy - 38],
              fill=(255, 246, 226, 255))
    flour_speckles(d, cx, cy - 58, 140, 20, 36, 7)
    d.arc([cx - 150, cy - 30, cx + 150, cy + 96], 25, 155,
          fill=(255, 255, 255, 110), width=16)
    for dx, dy in [(252, 66), (322, 84)]:
        d.ellipse([cx + dx - 42, cy + dy - 54, cx + dx + 42, cy + dy + 40],
                  fill=(255, 240, 218, 255), outline=INK, width=6)


# ------------------------------------------------------------------- loaf
def loaf_on_board(img, cx, cy, tilt=-0.16):
    """Board + hilariously lopsided loaf, drawn on a tile then rotated."""
    tw, th = 1180, 760
    tile = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    bx, by = tw // 2, 560  # board centre
    # board
    d.rounded_rectangle([bx - 470, by - 34, bx + 470, by + 52], 42,
                        fill=(196, 138, 84, 255), outline=INK, width=9)
    d.rounded_rectangle([bx - 470, by - 34, bx + 470, by + 2], 30,
                        fill=(222, 168, 106, 255))
    for i in range(4):
        y = by - 14 + i * 18
        d.line([bx - 430, y, bx + 430, y], fill=(160, 104, 58, 120), width=4)
    # loaf: tall proud left dome, sagging droopy right end spilling off board
    pts = [(bx - 400, by - 46), (bx - 428, by - 180), (bx - 330, by - 300),
           (bx - 140, by - 356), (bx + 60, by - 326), (bx + 230, by - 252),
           (bx + 392, by - 212), (bx + 516, by - 128), (bx + 540, by - 6),
           (bx + 492, by + 104), (bx + 404, by + 84), (bx + 388, by - 30),
           (bx + 180, by - 18), (bx - 120, by - 26)]
    blob(d, pts, (206, 128, 62, 255), INK, 10)
    # crust shading: darker base, golden top light
    blob(d, [(bx - 400, by - 46), (bx - 380, by - 150), (bx - 60, by - 96),
             (bx + 300, by - 110), (bx + 388, by - 30), (bx + 180, by - 18),
             (bx - 120, by - 26)], (172, 96, 44, 150))
    blob(d, [(bx - 356, by - 252), (bx - 250, by - 330), (bx - 60, by - 340),
             (bx + 60, by - 284), (bx - 80, by - 238), (bx - 280, by - 218)],
         (240, 172, 92, 190))
    # droop highlight + fold crease where it sags
    blob(d, [(bx + 360, by - 204), (bx + 486, by - 154), (bx + 500, by - 70),
             (bx + 420, by - 96), (bx + 392, by - 156)], (226, 152, 78, 170))
    d.arc([bx + 300, by - 256, bx + 520, by - 60], 300, 80,
          fill=(146, 80, 38, 220), width=13)
    # scoring slashes (pale, opened)
    for i, (sx, sy, ln, ang) in enumerate([(-318, -238, 118, -0.85),
                                           (-176, -282, 132, -0.78),
                                           (-28, -268, 122, -0.66),
                                           (112, -226, 100, -0.5)]):
        x0, y0 = bx + sx, by + sy
        x1, y1 = x0 + ln * math.cos(ang), y0 + ln * math.sin(ang)
        xm, ym = (x0 + x1) / 2 + 14, (y0 + y1) / 2
        thick_line(d, [(x0, y0), (xm, ym), (x1, y1)], (146, 80, 38, 255), 30)
        thick_line(d, [(x0 + 6, y0 - 2), (xm, ym - 2), (x1 - 6, y1 - 2)],
                   (255, 230, 184, 255), 24)
    # flour dusting on crust
    flour_speckles(d, bx - 90, by - 276, 330, 92, 110, 11, 200)
    flour_speckles(d, bx + 330, by - 164, 170, 70, 44, 9, 180)
    # a drip of dough over the edge
    blob(d, [(bx + 452, by + 30), (bx + 500, by + 34), (bx + 492, by + 118),
             (bx + 458, by + 132), (bx + 444, by + 80)],
         (232, 168, 96, 255), INK, 7)
    rot = tile.rotate(math.degrees(tilt), resample=Image.BICUBIC,
                      center=(bx, by))
    img.alpha_composite(rot, (int(cx - bx), int(cy - by)))


# ------------------------------------------------------------------ robot
def robot(img, cx, counter_y):
    d = ImageDraw.Draw(img)
    # feet on counter
    soft_shadow(img, [cx - 330, counter_y + 118, cx + 330, counter_y + 196],
                105, 26)
    d = ImageDraw.Draw(img)
    for sgn in (-1, 1):
        fx = cx + sgn * 168
        d.rounded_rectangle([fx - 104, counter_y + 96, fx + 104,
                             counter_y + 158], 44, fill=(96, 104, 116, 255),
                            outline=INK, width=8)
        d.rounded_rectangle([fx - 104, counter_y + 96, fx + 104,
                             counter_y + 122], 30, fill=(150, 160, 174, 255))
        thick_line(d, [(cx + sgn * 120, counter_y - 60),
                       (fx, counter_y + 104)], (120, 130, 144, 255), 74)
    # body: round belly
    body = [cx - 300, counter_y - 560, cx + 300, counter_y + 60]
    ellipse_grad(img, body, (238, 246, 248, 255), (158, 182, 196, 255))
    d = ImageDraw.Draw(img)
    d.ellipse(body, outline=INK, width=10)
    # belly panel light
    d.ellipse([cx - 52, counter_y - 128, cx + 52, counter_y - 24],
              fill=(255, 196, 92, 255), outline=INK, width=7)
    d.ellipse([cx - 30, counter_y - 112, cx + 6, counter_y - 76],
              fill=(255, 240, 196, 255))
    # apron
    apron = [(cx - 206, counter_y - 452), (cx + 206, counter_y - 452),
             (cx + 248, counter_y - 60), (cx + 164, counter_y + 30),
             (cx - 164, counter_y + 30), (cx - 248, counter_y - 60)]
    blob(d, apron, (255, 250, 238, 255), INK, 9)
    # apron shading + hem stripe
    blob(d, [(cx + 104, counter_y - 452), (cx + 206, counter_y - 452),
             (cx + 248, counter_y - 60), (cx + 164, counter_y + 30),
             (cx + 82, counter_y + 30)], (238, 226, 204, 255))
    d.arc([cx - 262, counter_y - 190, cx + 262, counter_y + 90], 18, 162,
          fill=(232, 122, 92, 255), width=22)
    # pocket with a tiny spoon
    d.rounded_rectangle([cx - 196, counter_y - 250, cx - 62,
                         counter_y - 128], 26, fill=(250, 240, 220, 255),
                        outline=(196, 170, 138, 255), width=7)
    thick_line(d, [(cx - 128, counter_y - 330), (cx - 116, counter_y - 210)],
               (150, 160, 174, 255), 20)
    d.ellipse([cx - 162, counter_y - 392, cx - 94, counter_y - 318],
              fill=(178, 190, 202, 255), outline=INK, width=6)
    # flour handprint on apron (the joke's evidence)
    hx, hy = cx + 128, counter_y - 300
    d.ellipse([hx - 46, hy - 34, hx + 46, hy + 52],
              fill=(255, 255, 252, 235))
    for i, ang in enumerate([-1.15, -0.55, 0.0, 0.55, 1.1]):
        fx2 = hx + 74 * math.sin(ang)
        fy2 = hy - 62 * math.cos(ang) - (18 if i in (1, 2, 3) else 0)
        thick_line(d, [(hx, hy - 10), (fx2, fy2)], (255, 255, 252, 235), 30)
    flour_speckles(d, cx, counter_y - 250, 250, 220, 90, 10, 215)
    # apron straps + bow
    thick_line(d, [(cx - 210, counter_y - 462), (cx - 150, counter_y - 620)],
               (255, 250, 238, 255), 44)
    thick_line(d, [(cx + 210, counter_y - 462), (cx + 150, counter_y - 620)],
               (255, 250, 238, 255), 44)
    for sgn in (-1, 1):
        blob(d, [(cx + sgn * 286, counter_y - 300),
                 (cx + sgn * 392, counter_y - 356),
                 (cx + sgn * 402, counter_y - 238),
                 (cx + sgn * 300, counter_y - 222)],
             (232, 122, 92, 255), INK, 7)
    d.ellipse([cx - 318, counter_y - 322, cx - 252, counter_y - 256],
              fill=(214, 96, 70, 255), outline=INK, width=6)
    d.ellipse([cx + 252, counter_y - 322, cx + 318, counter_y - 256],
              fill=(214, 96, 70, 255), outline=INK, width=6)

    # arms raised, hoisting the board (hands end at board underside)
    board_y = counter_y - 1097
    for sgn in (-1, 1):
        shx, shy = cx + sgn * 268, counter_y - 500
        elx, ely = cx + sgn * 468, counter_y - 820
        hax, hay = cx + sgn * 398, board_y + 66
        thick_line(d, [(shx, shy), (elx, ely), (hax, hay)],
                   (120, 130, 144, 255), 92)
        thick_line(d, [(shx, shy), (elx, ely), (hax, hay)],
                   (196, 210, 220, 255), 58)
        d.ellipse([elx - 62, ely - 62, elx + 62, ely + 62],
                  fill=(150, 162, 176, 255), outline=INK, width=8)
        d.ellipse([shx - 78, shy - 78, shx + 78, shy + 78],
                  fill=(168, 196, 206, 255), outline=INK, width=8)
    return board_y


def robot_head(img, cx, counter_y):
    hy = counter_y - 760  # head centre
    # neck
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx - 92, hy + 196, cx + 92, hy + 330], 34,
                        fill=(120, 130, 144, 255), outline=INK, width=8)
    # ears / side dials
    for sgn in (-1, 1):
        ex = cx + sgn * 302
        d.ellipse([ex - 66, hy - 66, ex + 66, hy + 66],
                  fill=(232, 122, 92, 255), outline=INK, width=8)
        d.ellipse([ex - 32, hy - 32, ex + 32, hy + 32],
                  fill=(255, 196, 92, 255), outline=INK, width=6)
    # dome head
    head = [cx - 312, hy - 292, cx + 312, hy + 272]
    ellipse_grad(img, head, (246, 250, 250, 255), (162, 188, 200, 255))
    d = ImageDraw.Draw(img)
    d.ellipse(head, outline=INK, width=11)
    # rivets
    for ang in (200, 245, 295, 340):
        x = cx + 306 * math.cos(math.radians(ang))
        y = hy - 10 + 272 * math.sin(math.radians(ang))
        d.ellipse([x - 13, y - 13, x + 13, y + 13],
                  fill=(120, 134, 146, 255))
    # face visor
    visor = [cx - 238, hy - 182, cx + 238, hy + 182]
    ellipse_grad(img, visor, (58, 66, 84, 255), (26, 30, 44, 255))
    d = ImageDraw.Draw(img)
    d.ellipse(visor, outline=INK, width=9)
    d.arc([cx - 226, hy - 176, cx + 60, hy + 60], 165, 285,
          fill=(255, 255, 255, 120), width=26)
    # ONE big glowing eye, squinting with pride (happy crescent + glow)
    glow = layer()
    ImageDraw.Draw(glow).ellipse([cx - 170, hy - 210, cx + 170, hy + 130],
                                 fill=(255, 190, 80, 120))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(46)))
    d = ImageDraw.Draw(img)
    eye = [cx - 128, hy - 168, cx + 128, hy + 88]
    ellipse_grad(img, eye, (255, 244, 200, 255), (255, 168, 56, 255))
    d = ImageDraw.Draw(img)
    d.ellipse(eye, outline=(120, 64, 20, 255), width=8)
    # squint: proud upper lid pressing down, lower lid rising (eye stays open)
    d.pieslice([cx - 140, hy - 268, cx + 140, hy + 12], 180, 360,
               fill=(26, 30, 44, 255))
    d.arc([cx - 128, hy - 224, cx + 128, hy + 32], 190, 350,
          fill=(120, 64, 20, 255), width=15)
    d.pieslice([cx - 140, hy - 40, cx + 140, hy + 240], 0, 180,
               fill=(26, 30, 44, 255))
    # proud eyelid arc over the squint
    d.arc([cx - 128, hy - 196, cx + 128, hy + 60], 195, 345,
          fill=(255, 214, 130, 255), width=14)
    # pupil peeking through the squint + sparkle
    d.ellipse([cx - 40, hy - 84, cx + 40, hy - 4], fill=(74, 40, 16, 255))
    d.ellipse([cx - 28, hy - 78, cx + 6, hy - 46], fill=(255, 255, 255, 255))
    # proud little smile under the eye
    d.arc([cx - 74, hy + 62, cx + 74, hy + 176], 22, 158,
          fill=(255, 214, 130, 255), width=17)
    # rosy cheek lights
    for sgn in (-1, 1):
        chx = cx + sgn * 196
        lay = layer()
        ImageDraw.Draw(lay).ellipse([chx - 52, hy + 66, chx + 52, hy + 128],
                                    fill=(255, 130, 110, 150))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(img)
    # flour dusted all over the dome + a white handprint smear
    flour_speckles(d, cx, hy - 232, 262, 84, 90, 12, 240)
    flour_speckles(d, cx - 262, hy - 60, 52, 160, 30, 9, 220)
    flour_speckles(d, cx + 266, hy - 40, 48, 150, 28, 9, 220)
    blob(d, [(cx - 268, hy - 236), (cx - 168, hy - 292), (cx - 52, hy - 278),
             (cx - 118, hy - 214), (cx - 234, hy - 196)],
         (255, 253, 246, 190))
    # antenna with a flour blob on the tip
    d = ImageDraw.Draw(img)
    thick_line(d, [(cx + 252, hy - 268), (cx + 330, hy - 420)],
               (120, 130, 144, 255), 22)
    d.ellipse([cx + 292, hy - 478, cx + 372, hy - 398],
              fill=(255, 196, 92, 255), outline=INK, width=7)
    flour_speckles(d, cx + 332, hy - 446, 42, 34, 22, 9, 245)
    return hy


def hands_on_board(img, cx, board_y):
    d = ImageDraw.Draw(img)
    for sgn in (-1, 1):
        hx, hy = cx + sgn * 398, board_y + 58
        d.ellipse([hx - 74, hy - 56, hx + 74, hy + 72],
                  fill=(196, 210, 220, 255), outline=INK, width=9)
        for i in range(3):
            fx = hx + (i - 1) * 44
            thick_line(d, [(fx, hy - 26), (fx + (i - 1) * 8, hy - 74)],
                       (196, 210, 220, 255), 36)
            d.ellipse([fx - 19, hy - 92, fx + 19, hy - 56],
                      fill=(220, 232, 238, 255), outline=INK, width=6)
        flour_speckles(d, hx, hy, 66, 52, 26, 8, 235)


def main():
    img = Image.new("RGBA", (W, H), (255, 214, 164, 255))
    counter_y = kitchen(img)
    cx = 1024  # robot centre (2x space)
    flour_bag(img, 330, counter_y + 150)
    bowl_and_eggs(img, 1660, counter_y + 170)
    board_y = robot(img, cx, counter_y)
    robot_head(img, cx, counter_y)
    # loaf hoisted above the head; board underside meets the hands
    loaf_on_board(img, cx + 26, board_y, tilt=-0.15)
    hands_on_board(img, cx, board_y)
    # flour clouds + falling dust + sparkles of triumph
    flour_puff(img, 560, 560, 1.15, 185)
    flour_puff(img, 1560, 470, 0.95, 170)
    flour_puff(img, 1690, 900, 0.7, 140)
    flour_puff(img, 420, 1020, 0.65, 130)
    d = ImageDraw.Draw(img)
    for _ in range(150):
        x, y = rng.uniform(180, W - 180), rng.uniform(140, 1500)
        r = rng.uniform(2.5, 7)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 252, 242, 170))
    for x, y, r in [(430, 330, 44), (1620, 260, 52), (1780, 640, 36),
                    (300, 760, 32), (1420, 1180, 30)]:
        star(d, x, y, r, (255, 214, 110, 235))
    # warm vignette
    vig = layer()
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-420, -420, W + 420, H + 420], fill=(0, 0, 0, 0))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse([-260, -300, W + 260, H + 380], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(220))
    dark = Image.new("RGBA", (W, H), (94, 44, 22, 255))
    img = Image.composite(img, dark, mask)
    out_img = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    out_dir = os.environ.get("OUTPUT_DIR") or (
        "/output" if os.path.isdir("/output") else "output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    out_img.save(path, "PNG", optimize=True)
    print(f"wrote {path} {out_img.size[0]}x{out_img.size[1]} "
          f"{os.path.getsize(path)} bytes")


if __name__ == "__main__":
    main()
