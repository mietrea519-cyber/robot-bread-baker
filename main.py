#!/usr/bin/env python3
"""A tiny, earnest kitchen robot proudly presenting a hilariously lopsided
sourdough loaf. Drawn procedurally with Pillow at 3x and downscaled to
1024x1024 for smooth, storybook edges. Writes /output/entry.png."""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 3                      # supersampling factor
W = 1024 * S
OUT = os.environ.get("ENTRY_OUT", "/output/entry.png")


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vertical_gradient(top, bottom):
    strip = Image.new("RGB", (1, 512))
    for y in range(512):
        strip.putpixel((0, y), lerp(top, bottom, y / 511))
    return strip.resize((W, W))


def soft_ellipse(base, xy, fill, blur=18):
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse(box(*xy), fill=fill)
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(sc(blur))))


def thick_line(d, seq, fill, width):
    d.line(pts(seq), fill=fill, width=int(sc(width)), joint="curve")
    for x, y in (seq[0], seq[-1]):
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def blob(d, cx, cy, rx, ry, fill, wobble=0.06, seed=1, phase=0.0):
    """A slightly irregular closed blob (bread, chef-hat puffs, flour)."""
    rng = random.Random(seed)
    bumps = [1 + rng.uniform(-wobble, wobble) for _ in range(9)]
    seq = []
    for i in range(144):
        a = 2 * math.pi * i / 144
        pos = i / 144 * 9
        j = int(pos) % 9
        frac = pos - int(pos)
        blend = (1 - math.cos(frac * math.pi)) / 2
        k = bumps[j] * (1 - blend) + bumps[(j + 1) % 9] * blend
        seq.append((cx + rx * k * math.cos(a + phase),
                    cy + ry * k * math.sin(a + phase)))
    d.polygon(pts(seq), fill=fill)
    return seq


def smooth_shape(d, control, fill):
    """Closed Catmull-Rom spline through control points (organic silhouettes)."""
    seq = []
    n = len(control)
    for i in range(n):
        p0, p1 = control[(i - 1) % n], control[i]
        p2, p3 = control[(i + 1) % n], control[(i + 2) % n]
        for j in range(16):
            t = j / 16
            seq.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t ** 3)
                for k in (0, 1)))
    d.polygon(pts(seq), fill=fill)
    return seq


def draw_kitchen(img, d):
    # arched window, upper left, with morning light
    d.rounded_rectangle(box(56, 64, 330, 430), radius=sc(120),
                        fill=(255, 243, 205), outline=(196, 128, 84), width=int(sc(14)))
    d.rounded_rectangle(box(82, 90, 304, 404), radius=sc(100), fill=(255, 226, 160))
    # sun + distant hills in the window
    d.ellipse(box(110, 120, 205, 215), fill=(255, 196, 86))
    d.pieslice(box(84, 300, 300, 470), start=180, end=360, fill=(244, 186, 128))
    d.pieslice(box(170, 322, 302, 470), start=180, end=360, fill=(238, 168, 112))
    d.rectangle(box(82, 396, 304, 404), fill=(238, 168, 112))
    d.line(pts([(193, 92), (193, 402)]), fill=(196, 128, 84), width=int(sc(10)))
    d.line(pts([(84, 252), (302, 252)]), fill=(196, 128, 84), width=int(sc(10)))
    # light spill across the wall
    spill = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(spill).polygon(
        pts([(330, 120), (760, 430), (700, 640), (330, 430)]),
        fill=(255, 230, 170, 52))
    img.alpha_composite(spill.filter(ImageFilter.GaussianBlur(sc(30))))

    # shelf with two jars, upper right (kept minimal for clarity)
    d.rounded_rectangle(box(706, 226, 972, 250), radius=sc(10), fill=(176, 112, 72))
    for x, c, lid in [(742, (250, 240, 220), (214, 96, 80)),
                      (838, (252, 226, 190), (96, 158, 150))]:
        d.rounded_rectangle(box(x, 144, x + 66, 228), radius=sc(16), fill=c)
        d.rounded_rectangle(box(x - 4, 130, x + 70, 152), radius=sc(10), fill=lid)
        d.ellipse(box(x + 14, 170, x + 34, 198), fill=(255, 255, 255))

    # bunting across the top
    rng = random.Random(7)
    cols = [(232, 110, 92), (246, 178, 92), (110, 184, 168), (250, 226, 150)]
    for i in range(9):
        x = 360 + i * 74
        y = 26 + 22 * math.sin(i / 8 * math.pi)
        d.polygon(pts([(x, y), (x + 56, y + 4), (x + 28, y + 58)]),
                  fill=cols[i % 4])
    d.arc(box(330, -60, 1030, 150), start=18, end=162,
          fill=(176, 112, 72), width=int(sc(5)))

    soft_ellipse(img, (430, 300, 980, 660), (190, 110, 70, 46), blur=34)
    d = ImageDraw.Draw(img)
    for gx in range(0, 1024, 128):
        d.line(pts([(gx, 700), (gx, 848)]), fill=(246, 214, 182), width=int(sc(4)))
    d.line(pts([(0, 774), (1024, 774)]), fill=(246, 214, 182), width=int(sc(4)))
    # counter / floor
    d.rectangle(box(0, 848, 1024, 1024), fill=(196, 128, 84))
    d.rectangle(box(0, 848, 1024, 878), fill=(222, 158, 106))
    for x in range(40, 1024, 150):
        d.line(pts([(x, 890), (x - 30, 1024)]), fill=(176, 108, 70),
               width=int(sc(6)))
    # flour sack the robot has clearly been wrestling with
    smooth_shape(d, [(786, 856), (778, 770), (812, 726), (884, 726),
                     (918, 770), (912, 856)], (244, 232, 208))
    d.rounded_rectangle(box(800, 712, 898, 744), radius=sc(14),
                        fill=(232, 216, 188))
    blob(d, 849, 722, 44, 16, (255, 255, 255), wobble=0.16, seed=22)
    d.ellipse(box(822, 778, 876, 832), outline=(214, 196, 172), width=int(sc(5)))
    blob(d, 849, 805, 16, 12, (238, 196, 110), wobble=0.1, seed=23)
    blob(d, 760, 862, 52, 12, (255, 255, 255), wobble=0.2, seed=24)
    blob(d, 936, 864, 40, 10, (255, 255, 255), wobble=0.2, seed=25)
    # checkered rug hint under the robot
    for i, c in enumerate([(232, 110, 92), (250, 232, 205)] * 4):
        d.polygon(pts([(90 + i * 62, 972), (152 + i * 62, 972),
                       (168 + i * 62, 1012), (74 + i * 62, 1012)]), fill=c)


def draw_loaf(img, d):
    """The star: one end ballooned huge, the other sagging over the tray edge
    like a tired sock. Elongated oval + flat base so it reads as bread."""
    soft_ellipse(img, (470, 518, 950, 590), (120, 60, 30, 90), blur=14)
    d = ImageDraw.Draw(img)
    crust_dark = (168, 94, 42)
    crust = (212, 134, 62)
    crust_light = (238, 174, 98)
    crumb = (253, 231, 184)

    # whole-loaf silhouette: fat dome left, pinched neck, drooping tip right
    outline = [(472, 540), (446, 452), (486, 356), (578, 282), (700, 262),
               (806, 308), (872, 392), (922, 486), (918, 578), (866, 624),
               (822, 578), (818, 492), (786, 536), (680, 556), (560, 556)]
    smooth_shape(d, outline, crust)
    # lighter top crust, inset toward the dome
    top = [(492, 512), (472, 440), (512, 362), (592, 300), (696, 284),
           (788, 326), (844, 400), (884, 482), (882, 552), (848, 586),
           (820, 540), (806, 470), (764, 512), (668, 530), (562, 530)]
    smooth_shape(d, top, crust_light)
    # toasted blush patches
    blob(d, 566, 352, 96, 54, (228, 154, 80), wobble=0.10, seed=8)
    blob(d, 736, 340, 74, 44, (228, 154, 80), wobble=0.10, seed=9)
    blob(d, 868, 536, 34, 48, (222, 146, 74), wobble=0.10, seed=10)
    # crease where the loaf folds over the tray edge
    d.arc(box(786, 420, 916, 600), start=96, end=196, fill=(190, 116, 54),
          width=int(sc(6)))
    d.arc(box(806, 448, 902, 584), start=100, end=190, fill=(190, 116, 54),
          width=int(sc(6)))
    # flour dusting across the crown
    blob(d, 606, 300, 104, 26, (253, 245, 228), wobble=0.16, seed=11)
    blob(d, 728, 324, 52, 18, (253, 245, 228), wobble=0.16, seed=12)
    rng_f = random.Random(43)
    for _ in range(46):
        x = min(830, max(480, rng_f.gauss(640, 105)))
        y = rng_f.gauss(308, 24)
        r = rng_f.uniform(2, 7)
        col = (253, 245, 228) if rng_f.random() < 0.75 else (228, 154, 80)
        d.ellipse(box(x - r, y - r * 0.7, x + r, y + r * 0.7), fill=col)
    # scoring: three fat pale leaf-cuts opening along the crown
    for (x, y, ln, ang) in [(540, 356, 104, -26), (646, 326, 112, -20),
                            (746, 356, 88, -12)]:
        dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        px, py = -dy, dx
        for wdt, col, off in [(34, crust_dark, 5), (26, crumb, 0)]:
            seq = []
            for i in range(25):
                t = i / 24
                along = (t - 0.5) * ln
                bulge = math.sin(t * math.pi) * wdt / 2
                seq.append((x + dx * along + px * (bulge + off),
                            y + dy * along + py * (bulge + off)))
            for i in range(24, -1, -1):
                t = i / 24
                along = (t - 0.5) * ln
                bulge = math.sin(t * math.pi) * wdt / 2
                seq.append((x + dx * along - px * (bulge - off),
                            y + dy * along - py * (bulge - off)))
            d.polygon(pts(seq), fill=col)
    # warm highlight sheen on the dome
    soft_ellipse(img, (500, 292, 720, 420), (255, 226, 170, 90), blur=26)
    d = ImageDraw.Draw(img)
    rng = random.Random(21)
    for _ in range(12):
        x, y = rng.uniform(490, 920), rng.uniform(548, 572)
        r = rng.uniform(3, 6)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=crumb)

    # heart-shaped steam wisps: fresh from the oven, made with love
    for (x, y, s) in [(578, 198, 1.05), (688, 168, 0.72)]:
        heart = []
        for i in range(40):
            t = 2 * math.pi * i / 40
            hx = 16 * math.sin(t) ** 3
            hy = (13 * math.cos(t) - 5 * math.cos(2 * t)
                  - 2 * math.cos(3 * t) - math.cos(4 * t))
            heart.append((x + hx * 1.9 * s, y - hy * 1.9 * s))
        layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        ImageDraw.Draw(layer).polygon(pts(heart), fill=(255, 252, 246, 205))
        img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(sc(4))))


def draw_tray(d):
    # wooden board, tilting under the loaf's weight
    d.polygon(pts([(428, 540), (954, 566), (966, 600), (442, 576)]),
              fill=(176, 112, 72))
    d.polygon(pts([(428, 540), (954, 566), (958, 582), (434, 558)]),
              fill=(204, 140, 92))


def draw_robot(img, d):
    enamel = (250, 246, 238)
    mint = (128, 196, 184)
    mint_dark = (84, 156, 146)
    coral = (232, 110, 92)
    ink = (52, 44, 52)

    # ground shadow
    soft_ellipse(img, (120, 900, 480, 972), (110, 55, 30, 110), blur=16)
    d = ImageDraw.Draw(img)

    # legs: little stubby boots, one braced against the tray's weight
    thick_line(d, [(262, 812), (244, 902)], mint_dark, 44)
    thick_line(d, [(356, 812), (398, 896)], mint_dark, 44)
    d.rounded_rectangle(box(196, 892, 300, 938), radius=sc(22), fill=coral)
    d.rounded_rectangle(box(356, 886, 462, 932), radius=sc(22), fill=coral)
    d.rounded_rectangle(box(196, 920, 300, 938), radius=sc(9), fill=(196, 82, 68))
    d.rounded_rectangle(box(356, 914, 462, 932), radius=sc(9), fill=(196, 82, 68))

    # presenting arm (left, flung wide with a flourish) — behind body
    thick_line(d, [(212, 640), (128, 580), (84, 486)], mint, 40)
    for ang in (-70, -35, 0, 35):   # splayed fingers, ta-daa!
        a = math.radians(ang - 90)
        thick_line(d, [(84, 486),
                       (84 + 44 * math.cos(a), 486 + 44 * math.sin(a))],
                   mint_dark, 15)
    d.ellipse(box(58, 460, 110, 512), fill=mint)

    # body: round egg, chest out with pride
    blob(d, 306, 706, 138, 148, mint, wobble=0.012, seed=2)
    blob(d, 306, 700, 126, 136, enamel, wobble=0.012, seed=2)
    # belly light
    d.ellipse(box(272, 742, 340, 810), fill=(255, 240, 200),
              outline=(232, 196, 130), width=int(sc(6)))
    d.ellipse(box(292, 762, 320, 790), fill=(255, 206, 96))

    # apron, flour-dusted, with a heart pocket
    d.polygon(pts([(228, 648), (384, 648), (404, 828), (208, 828)]),
              fill=(253, 243, 226))
    d.polygon(pts([(212, 800), (400, 800), (404, 828), (208, 828)]),
              fill=coral)
    d.polygon(pts([(228, 648), (384, 648), (390, 700), (222, 700)]),
              fill=(240, 234, 222))
    thick_line(d, [(244, 650), (262, 596)], coral, 11)
    thick_line(d, [(368, 650), (350, 596)], coral, 11)
    d.rounded_rectangle(box(262, 726, 350, 792), radius=sc(14),
                        outline=(214, 196, 172), width=int(sc(6)))
    heart = []
    for i in range(40):
        t = 2 * math.pi * i / 40
        heart.append((306 + 16 * math.sin(t) ** 3 * 1.1,
                      760 - (13 * math.cos(t) - 5 * math.cos(2 * t)
                             - 2 * math.cos(3 * t) - math.cos(4 * t)) * 1.1))
    d.polygon(pts(heart), fill=coral)
    # flour handprints + smears on the apron
    rng = random.Random(31)
    for _ in range(26):
        x, y = rng.uniform(226, 388), rng.uniform(660, 820)
        r = rng.uniform(4, 13)
        d.ellipse(box(x - r, y - r * 0.7, x + r, y + r * 0.7),
                  fill=(255, 255, 255))

    # supporting arm (right, stretched up under the tilting tray)
    thick_line(d, [(404, 648), (486, 612), (548, 574)], mint, 40)
    d.ellipse(box(522, 548, 574, 600), fill=mint)
    for dx in (-16, 0, 16):        # fingers gripping the board edge
        thick_line(d, [(548 + dx, 566), (548 + dx, 540)], mint_dark, 13)

    # ---- head: big, round, earnest ----
    # ear dials
    d.ellipse(box(122, 448, 182, 528), fill=mint_dark)
    d.ellipse(box(138, 464, 166, 512), fill=coral)
    d.ellipse(box(430, 448, 490, 528), fill=mint_dark)
    d.ellipse(box(446, 464, 474, 512), fill=coral)
    blob(d, 306, 472, 168, 152, mint, wobble=0.01, seed=6)
    blob(d, 306, 466, 156, 140, enamel, wobble=0.01, seed=6)
    # face screen
    d.rounded_rectangle(box(186, 392, 426, 562), radius=sc(78),
                        fill=(58, 58, 78))
    d.rounded_rectangle(box(198, 404, 414, 550), radius=sc(68),
                        fill=(72, 72, 96))
    # eyes: huge, shining, glancing proudly up at the loaf
    for cx in (252, 360):
        d.ellipse(box(cx - 34, 438, cx + 34, 522), fill=(255, 255, 255))
        d.ellipse(box(cx - 12, 448, cx + 32, 510), fill=ink)
        d.ellipse(box(cx + 2, 458, cx + 20, 480), fill=(255, 255, 255))
        d.ellipse(box(cx - 14, 492, cx - 2, 506), fill=(255, 255, 255))
    # raised proud brows (on the screen)
    d.arc(box(214, 408, 292, 462), start=200, end=335, fill=(255, 214, 140),
          width=int(sc(11)))
    d.arc(box(322, 408, 400, 462), start=205, end=340, fill=(255, 214, 140),
          width=int(sc(11)))
    # open delighted smile
    d.pieslice(box(262, 492, 350, 566), start=8, end=172, fill=(255, 150, 130))
    d.pieslice(box(274, 506, 338, 562), start=10, end=170, fill=(196, 82, 84))
    d.ellipse(box(288, 534, 324, 556), fill=(250, 140, 150))   # tongue
    # rosy cheek lights
    for cx in (216, 396):
        soft_ellipse(img, (cx - 30, 500, cx + 30, 544), (255, 140, 130, 170),
                     blur=8)
    d = ImageDraw.Draw(img)
    # flour dusting on the head
    rng = random.Random(41)
    for _ in range(34):
        x = rng.uniform(176, 436)
        y = 472 - 140 * math.sqrt(max(0.0, 1 - ((x - 306) / 156) ** 2)) \
            + rng.uniform(0, 46)
        r = rng.uniform(3, 10)
        d.ellipse(box(x - r, y - r * 0.7, x + r, y + r * 0.7),
                  fill=(255, 255, 255))
    blob(d, 238, 352, 52, 20, (255, 255, 255), wobble=0.2, seed=13)

    # chef hat, askew with pride
    hat = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hat)
    for (cx, cy, rx, ry, sd) in [(252, 268, 74, 62, 14), (330, 240, 84, 72, 15),
                                 (402, 276, 66, 54, 16), (326, 300, 110, 52, 17)]:
        blob(hd, cx, cy, rx, ry, (255, 255, 255, 255), wobble=0.05, seed=sd)
    hd.rounded_rectangle(box(232, 318, 424, 372), radius=sc(20),
                         fill=(252, 250, 244, 255))
    hd.rounded_rectangle(box(232, 352, 424, 372), radius=sc(10),
                         fill=(232, 222, 206, 255))
    hat = hat.rotate(-9, center=(sc(328), sc(340)), resample=Image.BICUBIC)
    img.alpha_composite(hat)
    d = ImageDraw.Draw(img)
    # one flour puff escaping the hat
    blob(d, 452, 252, 30, 22, (255, 255, 255), wobble=0.25, seed=18)
    blob(d, 492, 224, 20, 15, (255, 255, 255), wobble=0.25, seed=19)


def draw_flour_air(img):
    rng = random.Random(51)
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for _ in range(60):
        x, y = rng.uniform(60, 970), rng.uniform(120, 840)
        r = rng.uniform(2, 6)
        ld.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 255, 255, 88))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(sc(2))))


def vignette(img):
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).ellipse(box(-260, -260, 1284, 1284), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(sc(160)))
    dark = Image.new("RGBA", (W, W), (96, 48, 32, 120))
    img.paste(Image.composite(img.convert("RGBA"), dark, mask), (0, 0))


def main():
    img = vertical_gradient((253, 232, 200), (248, 206, 168)).convert("RGBA")
    d = ImageDraw.Draw(img)
    draw_kitchen(img, d)
    d = ImageDraw.Draw(img)
    draw_robot(img, d)          # robot first; tray + loaf overlap its hand
    d = ImageDraw.Draw(img)
    draw_tray(d)
    draw_loaf(img, d)
    # redraw gripping fingers over the board so the hold reads clearly
    d = ImageDraw.Draw(img)
    # coral oven mitt gripping the board's front edge
    smooth_shape(d, [(516, 606), (512, 562), (540, 540), (578, 544),
                     (596, 566), (588, 592), (606, 604), (588, 624),
                     (548, 622)], (232, 110, 92))
    d.rounded_rectangle(box(506, 592, 548, 626), radius=sc(12),
                        fill=(253, 243, 226))          # mitt cuff
    d.arc(box(530, 552, 584, 612), start=210, end=330,
          fill=(196, 82, 68), width=int(sc(6)))        # stitch line
    blob(d, 556, 566, 12, 8, (255, 255, 255), wobble=0.2, seed=28)  # flour
    d = ImageDraw.Draw(img)
    for (x0, y0, x1, y1) in [(948, 540, 978, 528), (942, 592, 974, 592),
                             (922, 640, 948, 660)]:
        thick_line(d, [(x0, y0), (x1, y1)], (232, 110, 92), 9)
    draw_flour_air(img)
    vignette(img)
    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    out.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT}: {out.size[0]}x{out.size[1]}, "
          f"{os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    main()
