#!/usr/bin/env python3
"""Generate application-specific icon layers for 圣诞雪屋：星鲸奇遇.

Outputs 1024x1024 RGBA PNGs:
  - background.png : opaque midnight sky, aurora, stars, snowy hills
  - foreground.png : transparent outside subject; star whale, snow house, tree, glow
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter

SIZE = 1024
SS = 4
W = SIZE * SS
OUT = os.path.dirname(os.path.abspath(__file__))


def s(v):
    return int(round(v * SS))


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(len(a)))


def vgrad(size, top, mid, bottom, mid_pos=0.55):
    img = Image.new("RGB", (size, size))
    px = img.load()
    for y in range(size):
        t = y / (size - 1)
        if t < mid_pos:
            c = lerp(top, mid, t / mid_pos)
        else:
            c = lerp(mid, bottom, (t - mid_pos) / (1 - mid_pos))
        for x in range(size):
            px[x, y] = c
    return img.convert("RGBA")


def radial_glow(size, cx, cy, r, color, max_alpha, power=2.0):
    """Return RGBA image with radial alpha glow."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    x0 = max(0, int(cx - r))
    x1 = min(size, int(cx + r))
    y0 = max(0, int(cy - r))
    y1 = min(size, int(cy + r))
    for y in range(y0, y1):
        for x in range(x0, x1):
            d = math.hypot(x - cx, y - cy) / r
            if d < 1.0:
                a = int(max_alpha * ((1.0 - d) ** power))
                if a > 0:
                    px[x, y] = (color[0], color[1], color[2], a)
    return img


def bezier(p0, p1, p2, p3, n=80):
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def star4(cx, cy, r, inner=0.32, rot=0.0):
    pts = []
    for i in range(8):
        ang = rot + i * math.pi / 4
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + rr * math.sin(ang), cy - rr * math.cos(ang)))
    return pts


def star5(cx, cy, r, inner=0.42, rot=0.0):
    pts = []
    for i in range(10):
        ang = rot + i * math.pi / 5
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + rr * math.sin(ang), cy - rr * math.cos(ang)))
    return pts


def scaled_poly(pts):
    return [(s(x), s(y)) for x, y in pts]


def make_background():
    img = vgrad(W, (9, 15, 44), (23, 38, 88), (11, 20, 52), 0.58)

    # Warm-cool radial ambient behind the scene
    glow = radial_glow(W, s(512), s(520), s(520), (64, 104, 184), 120, 1.8)
    img = Image.alpha_composite(img, glow)

    # Aurora ribbons (soft blurred ellipses)
    aur = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ad = ImageDraw.Draw(aur)
    ad.ellipse([s(-140), s(70), s(520), s(230)], fill=(60, 214, 190, 46))
    ad.ellipse([s(420), s(20), s(1160), s(210)], fill=(92, 150, 255, 40))
    ad.ellipse([s(120), s(140), s(900), s(260)], fill=(120, 96, 255, 26))
    aur = aur.filter(ImageFilter.GaussianBlur(s(26)))
    img = Image.alpha_composite(img, aur)

    # Stars
    rnd = random.Random(20261216)
    st = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    for _ in range(190):
        x = rnd.uniform(30, SIZE - 30)
        y = rnd.uniform(24, SIZE * 0.72)
        r = rnd.choice([1.0, 1.2, 1.4, 1.8, 2.2, 2.8])
        a = rnd.randint(90, 235)
        tint = rnd.choice([(255, 255, 255), (214, 232, 255), (255, 238, 196)])
        sd.ellipse([s(x - r), s(y - r), s(x + r), s(y + r)], fill=tint + (a,))
    # a few sparkle stars
    for cx, cy, r, a in [(120, 120, 13, 220), (880, 150, 10, 200), (760, 90, 7, 180),
                         (210, 200, 7, 170), (930, 320, 8, 170), (78, 300, 8, 160)]:
        sd.polygon(scaled_poly(star4(cx, cy, r)), fill=(255, 236, 186, a))
    img = Image.alpha_composite(img, st)

    # Distant snow hills
    hills = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hills)
    hd.ellipse([s(-220), s(742), s(640), s(1100)], fill=(38, 62, 116, 200))
    hd.ellipse([s(380), s(730), s(1260), s(1110)], fill=(46, 74, 132, 200))
    hd.ellipse([s(-160), s(800), s(1180), s(1180)], fill=(206, 224, 248, 255))
    hills = hills.filter(ImageFilter.GaussianBlur(s(2.2)))
    img = Image.alpha_composite(img, hills)

    # Soft snow ground shading
    ground = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    gd = ImageDraw.Draw(ground)
    gd.ellipse([s(-100), s(852), s(1124), s(1300)], fill=(168, 194, 232, 170))
    ground = ground.filter(ImageFilter.GaussianBlur(s(10)))
    img = Image.alpha_composite(img, ground)

    # Vignette
    vig = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    vp = vig.load()
    for y in range(W):
        for x in range(W):
            d = math.hypot(x - W / 2, y - W / 2) / (W * 0.72)
            if d > 0.62:
                a = int(min(150, (d - 0.62) * 420))
                vp[x, y] = (4, 8, 24, a)
    # Soft warm window glow (behind the house) + chimney smoke, baked into the opaque background
    warm = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    wd = ImageDraw.Draw(warm)
    wd.ellipse([s(360), s(560), s(664), s(820)], fill=(255, 190, 90, 84))
    warm = warm.filter(ImageFilter.GaussianBlur(s(46)))
    img = Image.alpha_composite(img, warm)

    smoke = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    smd = ImageDraw.Draw(smoke)
    for cx, cy, r, a in [(656, 352, 18, 110), (674, 314, 23, 92), (702, 272, 28, 70), (738, 232, 32, 48)]:
        smd.ellipse([s(cx - r), s(cy - r), s(cx + r), s(cy + r)], fill=(226, 238, 255, a))
    smoke = smoke.filter(ImageFilter.GaussianBlur(s(7)))
    img = Image.alpha_composite(img, smoke)

    img = Image.alpha_composite(img, vig)
    return img


def make_foreground():
    fg = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(fg)

    # ---------- star whale (星鲸) ----------
    # Body: slender arc with integrated rounded head above the house
    top = bezier((300, 290), (398, 168), (596, 142), (762, 200), 100)
    bottom = bezier((762, 200), (668, 262), (486, 262), (300, 290), 100)
    body = top + bottom

    mask = Image.new("L", (W, W), 0)
    md = ImageDraw.Draw(mask)
    md.polygon(scaled_poly(body), fill=255)
    # rounded head overlapping the body end
    md.ellipse([s(748), s(188), s(846), s(286)], fill=255)
    # tail fluke: two smooth leaf lobes at the left end
    md.polygon(scaled_poly([(318, 268), (292, 242), (258, 210), (228, 196), (200, 200),
                            (196, 216), (224, 244), (258, 268), (292, 284), (318, 286)]), fill=255)
    md.polygon(scaled_poly([(316, 286), (288, 284), (252, 292), (220, 308), (196, 330),
                            (200, 348), (226, 350), (260, 334), (292, 310), (316, 296)]), fill=255)
    # dorsal fin
    md.polygon(scaled_poly([(546, 172), (572, 146), (598, 178)]), fill=255)
    # belly fin
    md.polygon(scaled_poly([(600, 248), (626, 302), (664, 246)]), fill=255)

    # whale gradient fill (light cyan top -> azure bottom)
    wh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    wp = wh.load()
    for y in range(W):
        t = min(1.0, max(0.0, (y - s(130)) / (s(310) - s(130))))
        c = lerp((224, 248, 255), (56, 156, 236), t)
        for x in range(W):
            wp[x, y] = c + (255,)
    fg.paste(wh, (0, 0), mask)
    d = ImageDraw.Draw(fg)

    # whale highlight along back
    hi = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hi)
    hd.line(scaled_poly(top[8:92]), fill=(255, 255, 255, 130), width=s(8))
    hi = hi.filter(ImageFilter.GaussianBlur(s(5)))
    hi.putalpha(Image.composite(hi.getchannel("A"), Image.new("L", (W, W), 0), mask))
    fg = Image.alpha_composite(fg, hi)
    d = ImageDraw.Draw(fg)

    # belly light band
    belly = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    bd = ImageDraw.Draw(belly)
    bd.line(scaled_poly(bottom[20:80]), fill=(240, 251, 255, 140), width=s(9))
    belly = belly.filter(ImageFilter.GaussianBlur(s(2)))
    belly.putalpha(Image.composite(belly.getchannel("A"), Image.new("L", (W, W), 0), mask))
    fg = Image.alpha_composite(fg, belly)
    d = ImageDraw.Draw(fg)

    # whale eye + sparkle + tiny smile
    d.ellipse([s(792), s(222), s(812), s(242)], fill=(14, 34, 76, 255))
    d.ellipse([s(795), s(224), s(802), s(231)], fill=(255, 255, 255, 255))
    d.arc([s(806), s(232), s(838), s(258)], start=20, end=110, fill=(14, 34, 76, 200), width=s(3))

    # golden trail sparkles behind tail
    sp = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    spd = ImageDraw.Draw(sp)
    for cx, cy, r, a in [(206, 330, 13, 245), (150, 384, 10, 225), (104, 438, 8, 205),
                         (232, 246, 7, 220), (748, 160, 8, 220), (840, 316, 9, 210)]:
        spd.polygon(scaled_poly(star4(cx, cy, r)), fill=(255, 214, 107, a))
        spd.ellipse([s(cx - r * .16), s(cy - r * .16), s(cx + r * .16), s(cy + r * .16)],
                    fill=(255, 246, 214, min(255, a + 10)))
    spglow = sp.filter(ImageFilter.GaussianBlur(s(6)))
    fg = Image.alpha_composite(fg, spglow)
    fg = Image.alpha_composite(fg, sp)
    d = ImageDraw.Draw(fg)

    # ---------- Christmas tree (left) ----------
    tree_x = 256
    # trunk
    d.rounded_rectangle([s(tree_x - 12), s(742), s(tree_x + 12), s(792)], radius=s(4), fill=(74, 48, 34, 255))
    tiers = [(568, 118), (636, 148), (704, 166)]
    for i, (cy, half) in enumerate(tiers):
        top_y = cy - 96
        base_y = cy + 38
        if i == 0:
            top_y = 470
        elif i == 1:
            top_y = 540
        else:
            top_y = 606
        pts = [(tree_x, top_y), (tree_x + half, base_y), (tree_x, base_y - 14), (tree_x - half, base_y)]
        d.polygon(scaled_poly(pts), fill=(13, 84, 72, 255))
        # snow on lower edges
        d.polygon(scaled_poly([(tree_x, base_y - 14), (tree_x + half, base_y),
                               (tree_x + half - 26, base_y + 2), (tree_x, base_y - 6),
                               (tree_x - half + 28, base_y + 2), (tree_x - half, base_y)]),
                  fill=(226, 240, 255, 235))
    # ornaments
    for ox, oy, col in [(tree_x - 44, 590, (255, 122, 122, 255)), (tree_x + 42, 618, (255, 214, 107, 255)),
                        (tree_x - 32, 664, (120, 226, 255, 255)), (tree_x + 56, 692, (255, 122, 122, 255)),
                        (tree_x - 58, 714, (255, 214, 107, 255))]:
        d.ellipse([s(ox - 9), s(oy - 9), s(ox + 9), s(oy + 9)], fill=col)
    # star topper with glow
    sg = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sgd = ImageDraw.Draw(sg)
    sgd.polygon(scaled_poly(star5(tree_x, 468, 34)), fill=(255, 208, 96, 230))
    sgd.ellipse([s(tree_x - 20), s(448), s(tree_x + 20), s(488)], fill=(255, 228, 150, 160))
    sg = sg.filter(ImageFilter.GaussianBlur(s(10)))
    fg = Image.alpha_composite(fg, sg)
    d = ImageDraw.Draw(fg)
    d.polygon(scaled_poly(star5(tree_x, 468, 30)), fill=(255, 220, 118, 255))
    d.polygon(scaled_poly(star5(tree_x, 468, 15)), fill=(255, 248, 220, 255))

    # ---------- snow house (center) ----------
    # chimney
    d.rectangle([s(632), s(398), s(680), s(488)], fill=(15, 28, 62, 255))
    d.rounded_rectangle([s(624), s(386), s(688), s(412)], radius=s(8), fill=(236, 244, 255, 255))
    d.rounded_rectangle([s(626), s(406), s(686), s(414)], radius=s(3), fill=(186, 206, 238, 230))

    # house walls
    wall_l, wall_r, wall_t, wall_b = 352, 672, 560, 786
    wall_mask = Image.new("L", (W, W), 0)
    wmd = ImageDraw.Draw(wall_mask)
    wmd.rounded_rectangle([s(wall_l), s(wall_t), s(wall_r), s(wall_b)], radius=s(18), fill=255)
    wall = vgrad(W, (34, 58, 112), (27, 46, 94), (18, 32, 72))
    fg.paste(wall, (0, 0), wall_mask)
    d = ImageDraw.Draw(fg)
    # wall snow trim along bottom
    d.rounded_rectangle([s(wall_l - 8), s(wall_b - 34), s(wall_r + 8), s(wall_b + 8)], radius=s(16),
                        fill=(238, 246, 255, 255))

    # lit windows (warm)
    win_glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    wgd = ImageDraw.Draw(win_glow)
    for box in [(468, 600, 556, 700), (388, 640, 452, 704), (572, 640, 636, 704)]:
        wgd.rounded_rectangle([s(box[0]), s(box[1]), s(box[2]), s(box[3])], radius=s(16),
                              fill=(255, 206, 110, 255))
    wg2 = win_glow.filter(ImageFilter.GaussianBlur(s(16)))
    fg = Image.alpha_composite(fg, wg2)
    fg = Image.alpha_composite(fg, win_glow)
    d = ImageDraw.Draw(fg)

    # window frames + mullions
    for box in [(468, 600, 556, 700), (388, 640, 452, 704), (572, 640, 636, 704)]:
        x0, y0, x1, y1 = box
        d.rounded_rectangle([s(x0), s(y0), s(x1), s(y1)], radius=s(16), outline=(255, 240, 205, 255),
                            width=s(6))
        cx = (x0 + x1) / 2
        cy = (y0 + y1) / 2
        d.line([s(cx), s(y0 + 4), s(cx), s(y1 - 4)], fill=(255, 240, 205, 255), width=s(5))
        d.line([s(x0 + 4), s(cy), s(x1 - 4), s(cy)], fill=(255, 240, 205, 255), width=s(5))

    # door arch
    d.rounded_rectangle([s(474), s(668), s(550), s(786)], radius=s(38), fill=(66, 42, 26, 255))
    d.rounded_rectangle([s(486), s(680), s(538), s(786)], radius=s(26), fill=(112, 70, 38, 255))
    d.ellipse([s(524), s(726), s(538), s(740)], fill=(255, 214, 107, 255))

    # roof
    roof = [(512, 356), (756, 578), (268, 578)]
    d.polygon(scaled_poly(roof), fill=(13, 24, 54, 255))
    # roof snow cap: clean triangle plus soft scalloped eave
    d.polygon(scaled_poly([(512, 342), (770, 566), (254, 566)]), fill=(240, 247, 255, 255))
    for i in range(13):
        cx = 268 + i * 40
        cy = 566 + (6 if i % 2 else -2)
        d.ellipse([s(cx - 24), s(cy - 22), s(cx + 24), s(cy + 24)], fill=(240, 247, 255, 255))
    # gentle cool shading on the lower snow slope
    shade = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    shd = ImageDraw.Draw(shade)
    shd.polygon(scaled_poly([(512, 420), (676, 576), (348, 576)]), fill=(196, 216, 244, 90))
    shade = shade.filter(ImageFilter.GaussianBlur(s(8)))
    fg = Image.alpha_composite(fg, shade)
    d = ImageDraw.Draw(fg)

    # snow drift in front of house (single soft mound)
    d.ellipse([s(304), s(764), s(740), s(846)], fill=(242, 248, 255, 255))
    d.ellipse([s(168), s(790), s(356), s(840)], fill=(242, 248, 255, 255))
    # soft blue contact shadow under the eave line
    contact = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ctd = ImageDraw.Draw(contact)
    ctd.ellipse([s(352), s(818), s(706), s(864)], fill=(176, 200, 234, 120))
    contact = contact.filter(ImageFilter.GaussianBlur(s(8)))
    fg = Image.alpha_composite(fg, contact)
    d = ImageDraw.Draw(fg)

    return fg


def main():
    bg = make_background().resize((SIZE, SIZE), Image.LANCZOS).convert("RGBA")
    fg = make_foreground().resize((SIZE, SIZE), Image.LANCZOS)

    # Composite preview on sky
    preview = Image.alpha_composite(bg, fg)
    preview.convert("RGB").save(os.path.join(OUT, "preview.png"))

    bg.convert("RGB").save(os.path.join(OUT, "background.png"))
    fg.save(os.path.join(OUT, "foreground.png"))
    print("saved:", os.path.join(OUT, "background.png"), os.path.join(OUT, "foreground.png"))
    # report transparent coverage
    a = fg.getchannel("A")
    hist = a.histogram()
    zero = hist[0]
    print("foreground transparent ratio: %.2f%%" % (zero * 100.0 / (SIZE * SIZE)))


if __name__ == "__main__":
    main()
