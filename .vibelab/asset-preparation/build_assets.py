#!/usr/bin/env python3
"""Compose 2560x1440 VibeLab images from captured runtime stills/frames.

Only framing/finishing: blurred cover backdrop derived from the same capture,
the complete capture centered at full 1440 height, plus small explanatory text.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path('/Users/a1-6/AI Shared/repo/ChristmasSnowHouse-PicoSpatial')
SOURCES = ROOT / '.vibelab/asset-preparation/sources'
ASSETS = ROOT / 'assets'
ASSETS.mkdir(exist_ok=True)

W, H = 2560, 1440
GOLD = (246, 196, 83)
WHITE = (255, 250, 242)
BODY = (222, 228, 238)
FONT_BOLD = '/System/Library/Fonts/Hiragino Sans GB.ttc'
FONT_REG = '/System/Library/Fonts/Hiragino Sans GB.ttc'


def font(size, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size, index=2 if bold else 0)


def cover_scale(im, tw, th):
    s = max(tw / im.width, th / im.height)
    nw, nh = round(im.width * s), round(im.height * s)
    r = im.resize((nw, nh), Image.LANCZOS)
    left = (nw - tw) // 2
    top = (nh - th) // 2
    return r.crop((left, top, left + tw, top + th))


def compose(src: Path, out: Path, draw_text=None, dim=0.44):
    im = Image.open(src).convert('RGB')
    bg = cover_scale(im, W, H).filter(ImageFilter.GaussianBlur(40))
    bg = ImageEnhance.Brightness(bg).enhance(dim)
    bg = ImageEnhance.Color(bg).enhance(0.85)
    bg = bg.convert('RGBA')

    # soft drop shadow under the centered complete capture
    fg_h = H
    fg_w = round(im.width * fg_h / im.height)
    fg = im.resize((fg_w, fg_h), Image.LANCZOS)
    x = (W - fg_w) // 2

    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rectangle([x - 14, 24, x + fg_w + 14, H + 40], fill=(0, 0, 0, 170))
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    bg = Image.alpha_composite(bg, shadow)

    canvas = bg.copy()
    canvas.paste(fg, (x, 0))
    if draw_text:
        draw_text(canvas)
    canvas.convert('RGB').save(out, optimize=True)
    print(out.name, Image.open(out).size, out.stat().st_size)


def wrap(draw, text, fnt, max_w):
    lines, cur = [], ''
    for ch in text:
        if ch == '\n':
            lines.append(cur)
            cur = ''
            continue
        if draw.textlength(cur + ch, font=fnt) > max_w and cur:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def draw_column_text(canvas, index, title, body, tag='PICO Vibe Lab · MR 手势游戏'):
    d = ImageDraw.Draw(canvas)
    x = 82
    max_w = 440
    # top brand
    d.text((x, 72), '圣诞雪屋：星鲸奇遇', font=font(26, True), fill=(255, 255, 255, 200))
    # vertical centered block
    body_f = font(31, False)
    lines = wrap(d, body, body_f, max_w)
    block_h = 52 + 30 + 84 + 28 + len(lines) * 50
    y = (H - block_h) // 2 - 10
    d.rectangle([x, y, x + 58, y + 7], fill=GOLD + (255,))
    y += 30
    d.text((x, y), index, font=font(34, True), fill=GOLD + (255,))
    y += 52
    d.text((x, y), title, font=font(66, True), fill=WHITE + (255,))
    y += 66 + 30
    for ln in lines:
        d.text((x, y), ln, font=body_f, fill=BODY + (255,))
        y += 50
    d.text((x, H - 84), tag, font=font(22, False), fill=(255, 255, 255, 150))
    d.text((x, H - 50), '运行时实拍 · PICO 模拟器', font=font(20, False), fill=(255, 255, 255, 115))


def poster_text(canvas):
    d = ImageDraw.Draw(canvas)
    x, max_w = 84, 460
    icon = Image.open(ROOT / 'app/src/main/res/mipmap-xxxhdpi/ic_spatial_launcher.png').convert('RGBA')
    icon = icon.resize((140, 140), Image.LANCZOS)
    mask = Image.new('L', (140, 140), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, 139, 139], radius=32, fill=255)
    canvas.paste(icon, (x, 176), mask)
    d.rounded_rectangle([x, 176, x + 139, 315], radius=32, outline=(255, 255, 255, 90), width=3)

    d.text((x, 360), '圣诞雪屋', font=font(106, True), fill=WHITE + (255,))
    d.text((x, 486), '星鲸奇遇', font=font(106, True), fill=GOLD + (255,))
    d.rectangle([x, 648, x + 92, 656], fill=GOLD + (255,))

    slogan_f = font(36, True)
    y = 696
    for ln in ('在真实房间里拆开圣诞礼物，', '唤醒星鲸与午夜玩具奇境。'):
        d.text((x, y), ln, font=slogan_f, fill=WHITE + (245,))
        y += 56

    y += 38
    bullets = [
        'MR 真实房间 · 虚拟星鲸同框',
        '裸手手势追踪，无需手柄',
        '星讯三路投星 · 45 秒挑战',
        '点亮星路，架起极光星桥',
    ]
    bf = font(30, False)
    for b in bullets:
        d.ellipse([x + 3, y + 15, x + 15, y + 27], fill=GOLD + (255,))
        d.text((x + 32, y), b, font=bf, fill=BODY + (255,))
        y += 58

    d.text((x, H - 86), 'PICO Vibe Lab · MR 空间手势休闲游戏', font=font(24, True), fill=(255, 255, 255, 185))
    d.text((x, H - 50), '运行时实拍 · PICO 模拟器', font=font(20, False), fill=(255, 255, 255, 120))


JOBS = [
    ('frame-39.png', 'landscape.png', poster_text, 0.42),
    ('frame-42.png', 'demo-cover.png', None, 0.45),
    ('still-tutorial.png', 'detail-1.png',
     lambda c: draw_column_text(c, '01 / 开盒有礼', '双手拉开金环',
                                '注视红色大礼盒，双手捏住两侧金环向外拉，彩带与雪花中礼盒开启。'), 0.45),
    ('still-reveal.png', 'detail-2.png',
     lambda c: draw_column_text(c, '02 / 星鲸登场', '星讯三路已就绪',
                                '星鲸巡游登场：左抛列车、直抛星鲸、右抛金铃，三条星路对应不同奖励。'), 0.45),
    ('frame-24.png', 'detail-3.png',
     lambda c: draw_column_text(c, '03 / 双星合击', '连击加分',
                                '双手可同时抓星投掷，命中同一目标触发双星合击，加分并唤醒发条伙伴。'), 0.45),
    ('frame-36.png', 'detail-4.png',
     lambda c: draw_column_text(c, '04 / 极光星桥', '三路全亮',
                                '持续投喂点亮星路，唤醒雪屋、复古列车与发条机器人，架起极光星桥。'), 0.45),
    ('still-crown.png', 'detail-5.png',
     lambda c: draw_column_text(c, '05 / 北辰星冠', '点亮鲸岛夜空',
                                '首次抓星开启 45 秒挑战，列车连投提速、双星敲铃加分，点亮北辰星冠。'), 0.45),
]

if __name__ == '__main__':
    for src, out, fn, dim in JOBS:
        compose(SOURCES / src, ASSETS / out, fn, dim)
