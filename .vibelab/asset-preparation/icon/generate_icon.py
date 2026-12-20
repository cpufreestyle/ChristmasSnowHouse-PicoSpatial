#!/usr/bin/env python3
"""Generate Christmas Snow House launcher icon layers (1024x1024 PNG)."""
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor
W = 1024 * S
OUT = Path(__file__).resolve().parent


def rgba_arr(size=W):
    return np.zeros((size, size, 4), dtype=np.float32)


def mask_of(draw_fn, size=W):
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    draw_fn(d)
    return np.asarray(m, dtype=np.float32) / 255.0


def paint(arr, mask, color_top, color_bottom=None):
    """Composite a vertical gradient fill through mask (alpha-aware)."""
    h, w = mask.shape
    if color_bottom is None:
        color_bottom = color_top
    ys = np.where(mask > 0)[0]
    if len(ys) == 0:
        return
    y0, y1 = ys.min(), ys.max()
    t = np.clip((np.arange(h) - y0) / max(1, y1 - y0), 0, 1)[:, None]
    top = np.array(color_top, dtype=np.float32)
    bot = np.array(color_bottom, dtype=np.float32)
    grad = top[None, :] * (1 - t) + bot[None, :] * t  # h x 3
    rgb = np.repeat(grad[:, None, :], w, axis=1)
    a = mask[..., None]
    arr[..., :3] = arr[..., :3] * (1 - a) + rgb * a
    arr[..., 3] = np.maximum(arr[..., 3], mask)


def paint_flat(arr, mask, color, alpha=1.0):
    a = (mask * alpha)[..., None]
    col = np.array(color[:3], dtype=np.float32)
    arr[..., :3] = arr[..., :3] * (1 - a) + col * a
    arr[..., 3] = np.maximum(arr[..., 3], a[..., 0])


def rounded_rect_pts(x0, y0, x1, y1, r):
    return (x0, y0, x1, y1, r)


def draw_rounded_rect(d, box, r, fill=255):
    d.rounded_rectangle(box, radius=r, fill=fill)


def polygon_round(mask_img, pts, radius, fill=255):
    d = ImageDraw.Draw(mask_img)
    d.polygon(pts, fill=fill)
    closed = pts + [pts[0]]
    d.line(closed, fill=fill, width=max(2, int(round(radius * 2))), joint="curve")


def star_points(cx, cy, r_out, r_in, n=5, rot=-90):
    pts = []
    for i in range(n * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180.0 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def build_background():
    yy, xx = np.mgrid[0:W, 0:W].astype(np.float32) / W
    cx, cy = 0.5, 0.44
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / 0.72
    dist = np.clip(dist, 0, 1)
    inner = np.array([24, 66, 118], dtype=np.float32)
    mid = np.array([11, 32, 68], dtype=np.float32)
    outer = np.array([5, 12, 28], dtype=np.float32)
    rgb = np.where(
        dist[..., None] < 0.55,
        inner * (1 - dist[..., None] / 0.55) + mid * (dist[..., None] / 0.55),
        mid * (1 - (dist[..., None] - 0.55) / 0.45) + outer * ((dist[..., None] - 0.55) / 0.45),
    )
    # soft teal aurora glow toward bottom
    teal = np.array([16, 96, 108], dtype=np.float32)
    gv = np.clip((yy - 0.52) / 0.5, 0, 1) ** 1.6
    gh = np.exp(-((xx - 0.5) ** 2) / 0.16)
    g = (gv * gh * 0.55)[..., None]
    rgb = rgb * (1 - g) + teal * g

    arr = np.zeros((W, W, 4), dtype=np.float32)
    arr[..., :3] = rgb
    arr[..., 3] = 1.0

    # snow ground hills at bottom
    hill1 = mask_of(lambda d: d.ellipse(
        (-0.35 * W, 0.80 * W, 1.35 * W, 1.55 * W), fill=255), W)
    paint(arr, hill1, (176, 208, 236), (120, 158, 200))

    # soft bokeh snow
    rnd = random.Random(1125)
    bok = Image.new("L", (W, W), 0)
    bd = ImageDraw.Draw(bok)
    for _ in range(26):
        r = rnd.uniform(0.006, 0.022) * W
        x = rnd.uniform(0, W)
        y = rnd.uniform(0.02 * W, 0.95 * W)
        bd.ellipse((x - r, y - r, x + r, y + r), fill=rnd.randint(70, 150))
    bok = bok.filter(ImageFilter.GaussianBlur(S * 5))
    paint_flat(arr, np.asarray(bok, dtype=np.float32) / 255.0, (226, 240, 255), 0.75)

    # crisp stars
    stars = Image.new("L", (W, W), 0)
    sd = ImageDraw.Draw(stars)
    for _ in range(95):
        x = rnd.uniform(0.03 * W, 0.97 * W)
        y = rnd.uniform(0.03 * W, 0.86 * W)
        r = rnd.choice([S * 1.0, S * 1.4, S * 2.0, S * 2.6])
        sd.ellipse((x - r, y - r, x + r, y + r), fill=rnd.randint(150, 255))
    # a few 4-point sparkles
    for _ in range(9):
        x = rnd.uniform(0.08 * W, 0.92 * W)
        y = rnd.uniform(0.06 * W, 0.72 * W)
        L = rnd.uniform(0.014, 0.026) * W
        w = L * 0.22
        sd.polygon([(x, y - L), (x + w, y - w), (x + L, y), (x + w, y + w),
                    (x, y + L), (x - w, y + w), (x - L, y), (x - w, y - w)], fill=230)
    stars_np = np.asarray(stars, dtype=np.float32) / 255.0
    paint_flat(arr, stars_np, (255, 247, 214), 0.95)

    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA").convert("RGB")
    return img.resize((1024, 1024), Image.LANCZOS).convert("RGBA")


def build_foreground():
    arr = rgba_arr()

    # ---- tree tiers ----
    tiers = [
        # apex_y, base_y, half_w, shade_top, shade_bottom
        (270, 470, 128, (58, 176, 122), (24, 118, 84)),
        (388, 618, 202, (50, 168, 116), (18, 104, 74)),
        (520, 772, 272, (44, 158, 108), (14, 92, 66)),
    ]

    # warm glow behind tree
    glow = Image.new("L", (W, W), 0)
    gd = ImageDraw.Draw(glow)
    gd.ellipse((0.28 * W, 0.30 * W, 0.72 * W, 0.74 * W), fill=90)
    glow = glow.filter(ImageFilter.GaussianBlur(S * 26))
    paint_flat(arr, np.asarray(glow, dtype=np.float32) / 255.0, (255, 205, 120), 0.35)

    # trunk
    tm = mask_of(lambda d: draw_rounded_rect(d, (0.474 * W, 0.735 * W, 0.526 * W, 0.800 * W), 0.014 * W), W)
    paint(arr, tm, (128, 84, 54), (84, 54, 36))

    for (ay, by, hw, ct, cb) in tiers:
        pts = [(0.5 * W, ay * S), ((0.5 - hw / 1024) * W, by * S), ((0.5 + hw / 1024) * W, by * S)]
        m = Image.new("L", (W, W), 0)
        polygon_round(m, pts, 0.011 * W)
        mn = np.asarray(m, dtype=np.float32) / 255.0

        # drop shadow just under tier for depth
        sh = np.asarray(m.filter(ImageFilter.GaussianBlur(S * 4)), dtype=np.float32) / 255.0
        sh = np.roll(sh, int(S * 5), axis=0)
        paint_flat(arr, sh, (6, 36, 28), 0.35)
        paint(arr, mn, ct, cb)

        # snow cap: upper part of tier with a gently wavy lower edge
        ys, xs = np.mgrid[0:W, 0:W]
        tier_h = (by - ay) * S
        wave = (ay * S) + tier_h * 0.34 + np.sin(xs / (S * 26.0) + ay) * S * 7
        snow = (mn > 0.5) & (ys < wave)
        snow_m = snow.astype(np.float32) * mn
        paint(arr, snow_m, (250, 253, 255), (214, 232, 246))

        # snow lip highlight right under the wavy line (soft shade)
        shade = (mn > 0.5) & (ys >= wave) & (ys < wave + S * 8)
        paint_flat(arr, shade.astype(np.float32) * mn, (196, 224, 242), 0.45)

        # tier bottom rim
        rim_img = Image.new("L", (W, W), 0)
        rd = ImageDraw.Draw(rim_img)
        rd.line([((0.5 - hw / 1024) * W, by * S), ((0.5 + hw / 1024) * W, by * S)],
                fill=255, width=S * 6)
        rim = np.asarray(rim_img, dtype=np.float32) / 255.0 * mn
        paint_flat(arr, rim, (20, 82, 62), 0.5)

    # fairy lights on tiers
    rnd = random.Random(42)
    light_colors = [(255, 226, 130), (255, 196, 120), (255, 160, 150), (180, 224, 255)]
    lights = [((0.5 - 0.06, 0.405), 0.010), ((0.5 + 0.075, 0.445), 0.009),
              ((0.5 - 0.13, 0.535), 0.010), ((0.5 + 0.02, 0.560), 0.009),
              ((0.5 + 0.145, 0.545), 0.010), ((0.5 - 0.21, 0.675), 0.011),
              ((0.5 - 0.07, 0.635), 0.010), ((0.5 + 0.10, 0.665), 0.010),
              ((0.5 + 0.225, 0.690), 0.011)]
    for i, ((lx, ly), lr) in enumerate(lights):
        x, y = lx * W, ly * W
        r = lr * W
        halo = Image.new("L", (W, W), 0)
        ImageDraw.Draw(halo).ellipse((x - r * 2.6, y - r * 2.6, x + r * 2.6, y + r * 2.6), fill=110)
        halo = halo.filter(ImageFilter.GaussianBlur(r * 1.1))
        col = light_colors[i % len(light_colors)]
        paint_flat(arr, np.asarray(halo, dtype=np.float32) / 255.0, col, 0.55)
        dm = Image.new("L", (W, W), 0)
        ImageDraw.Draw(dm).ellipse((x - r, y - r, x + r, y + r), fill=255)
        paint_flat(arr, np.asarray(dm, dtype=np.float32) / 255.0, col, 1.0)

    # ---- gold star topper ----
    star_mask = Image.new("L", (W, W), 0)
    spts = star_points(0.5 * W, 0.252 * W, 0.062 * W, 0.026 * W)
    polygon_round(star_mask, spts, S * 3)
    smn = np.asarray(star_mask, dtype=np.float32) / 255.0
    sglow = np.asarray(star_mask.filter(ImageFilter.GaussianBlur(S * 14)), dtype=np.float32) / 255.0
    paint_flat(arr, sglow, (255, 210, 110), 0.60)
    paint(arr, smn, (255, 236, 168), (240, 168, 44))
    # star inner highlight
    hl = Image.new("L", (W, W), 0)
    polygon_round(hl, star_points(0.5 * W, 0.248 * W, 0.036 * W, 0.015 * W), S * 2)
    paint_flat(arr, np.asarray(hl, dtype=np.float32) / 255.0 * smn, (255, 250, 220), 0.55)

    # ---- gifts at base ----
    gifts = [
        # x0, y0, x1, y1, r, body color top/bottom, ribbon color
        (0.315, 0.745, 0.425, 0.822, 0.014, ((220, 86, 96), (168, 46, 60)), (255, 246, 232)),
        (0.415, 0.718, 0.525, 0.808, 0.014, ((250, 198, 88), (214, 146, 42)), (255, 250, 238)),
        (0.512, 0.735, 0.622, 0.822, 0.014, ((104, 168, 238), (58, 112, 190)), (255, 246, 232)),
    ]
    for (x0, y0, x1, y1, r, (ct, cb), ribbon) in gifts:
        box = (x0 * W, y0 * W, x1 * W, y1 * W)
        gm = mask_of(lambda d, b=box, rr=r * W: draw_rounded_rect(d, b, rr), W)
        sh = np.asarray(Image.fromarray((gm * 255).astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(S * 4)), dtype=np.float32) / 255.0
        sh = np.roll(sh, int(S * 6), axis=0)
        paint_flat(arr, sh, (4, 24, 20), 0.32)
        paint(arr, gm, ct, cb)
        # ribbon cross
        rb = Image.new("L", (W, W), 0)
        rd = ImageDraw.Draw(rb)
        cy = (y0 + y1) / 2
        cx = (x0 + x1) / 2
        rd.rectangle((cx * W - 0.008 * W, y0 * W, cx * W + 0.008 * W, y1 * W), fill=255)
        rd.rectangle((x0 * W, cy * W - 0.008 * W, x1 * W, cy * W + 0.008 * W), fill=255)
        paint_flat(arr, (np.asarray(rb, dtype=np.float32) / 255.0) * gm, ribbon, 0.92)

    arr[..., 3] *= 255.0
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    return img.resize((1024, 1024), Image.LANCZOS)


def main():
    bg = build_background()
    fg = build_foreground()
    bg.save(OUT / "background.png")
    fg.save(OUT / "foreground.png")

    # composite previews
    comp = Image.alpha_composite(bg, fg)
    comp.save(OUT / "preview-square.png")
    masked = comp.copy()
    mask = Image.new("L", (1024, 1024), 0)
    ImageDraw.Draw(mask).ellipse((28, 28, 996, 996), fill=255)
    masked.putalpha(mask)
    masked.save(OUT / "preview-circle.png")

    # review icon: 1024x1024 JPEG <= 4MB (flattened, no transparency)
    icon = comp.convert("RGB")
    icon.save(OUT / "icon.jpg", "JPEG", quality=92, optimize=True)
    print("generated:", sorted(p.name for p in OUT.glob("*")))


if __name__ == "__main__":
    main()
