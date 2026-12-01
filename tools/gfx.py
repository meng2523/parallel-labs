"""Минимальная графическая библиотека на Pillow для схем и графиков отчёта.

Matplotlib в окружении отсутствует, поэтому примитивы (оси, линии, маркеры,
легенда, блок-схемы, диаграммы последовательности) реализованы напрямую.
"""
from __future__ import annotations

import math
import os

from PIL import Image, ImageDraw, ImageFont

FONT_DIR = r"C:\Windows\Fonts"

# ---------------------------------------------------------------- шрифты
def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def mono(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "consolab.ttf" if bold else "consola.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def text_size(draw: ImageDraw.ImageDraw, txt: str, f: ImageFont.FreeTypeFont):
    box = draw.multiline_textbbox((0, 0), txt, font=f)
    return box[2] - box[0], box[3] - box[1]


def wrap(draw, txt: str, f, max_w: int) -> list[str]:
    words = txt.split()
    lines, cur = [], ""
    for w in words:
        probe = (cur + " " + w).strip()
        if text_size(draw, probe, f)[0] <= max_w or not cur:
            cur = probe
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------- примитивы
def dashed_line(draw, p0, p1, color=(80, 80, 80), width=2, dash=10, gap=6):
    x0, y0 = p0
    x1, y1 = p1
    length = math.hypot(x1 - x0, y1 - y0)
    if length == 0:
        return
    dx, dy = (x1 - x0) / length, (y1 - y0) / length
    pos = 0.0
    while pos < length:
        a = (x0 + dx * pos, y0 + dy * pos)
        b = (x0 + dx * min(pos + dash, length), y0 + dy * min(pos + dash, length))
        draw.line([a, b], fill=color, width=width)
        pos += dash + gap


def arrow_head(draw, tip, direction, color, size=14):
    ang = math.atan2(direction[1], direction[0])
    left = (tip[0] - size * math.cos(ang - 0.45), tip[1] - size * math.sin(ang - 0.45))
    right = (tip[0] - size * math.cos(ang + 0.45), tip[1] - size * math.sin(ang + 0.45))
    draw.polygon([tip, left, right], fill=color)


def arrow(draw, p0, p1, color=(40, 40, 40), width=3, head=14, dashed=False):
    if dashed:
        dashed_line(draw, p0, p1, color, width)
    else:
        draw.line([p0, p1], fill=color, width=width)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    length = math.hypot(dx, dy) or 1
    arrow_head(draw, p1, (dx / length, dy / length), color, head)


def rounded(draw, box, radius=16, fill=(255, 255, 255), outline=(40, 40, 60), width=3):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def boxed_text(draw, center, txt, f, pad_x=18, pad_y=12, fill=(235, 242, 255),
               outline=(40, 60, 120), width=3, radius=12, color=(20, 20, 30)):
    w, h = text_size(draw, txt, f)
    x, y = center
    box = (x - w / 2 - pad_x, y - h / 2 - pad_y, x + w / 2 + pad_x, y + h / 2 + pad_y)
    rounded(draw, box, radius, fill, outline, width)
    draw.multiline_text((x - w / 2, y - h / 2), txt, font=f, fill=color, align="center")
    return box


def diamond(draw, center, w, h, txt, f, fill=(255, 245, 220), outline=(150, 110, 20),
            width=3, color=(40, 30, 10)):
    x, y = center
    pts = [(x, y - h / 2), (x + w / 2, y), (x, y + h / 2), (x - w / 2, y)]
    draw.polygon(pts, fill=fill, outline=outline, width=width)
    tw, th = text_size(draw, txt, f)
    draw.multiline_text((x - tw / 2, y - th / 2), txt, font=f, fill=color, align="center")
    return pts


def terminal(draw, center, r, txt, f, fill=(225, 245, 230), outline=(30, 110, 60), color=(20, 50, 30)):
    x, y = center
    draw.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline=outline, width=3)
    tw, th = text_size(draw, txt, f)
    draw.multiline_text((x - tw / 2, y - th / 2), txt, font=f, fill=color, align="center")


def start_node(draw, center, r=22, fill=(60, 60, 60)):
    x, y = center
    draw.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline=(30, 30, 30), width=2)


def end_node(draw, center, r=26):
    x, y = center
    draw.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255), outline=(60, 60, 60), width=3)
    draw.ellipse((x - r + 8, y - r + 8, x + r - 8, y + r - 8), fill=(60, 60, 60), outline=None)


def caption(draw, xy, txt, f, color=(90, 90, 100)):
    draw.multiline_text(xy, txt, font=f, fill=color, align="left")
