"""Генерація фірмових зображень-заглушок (блакитна «креслярська» тематика).

Використовується командою seed, поки в базі немає справжніх фото.
Справжні фото замінюються в адмінці або командою split_collage.
"""
import io
import random

from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 1000
FONT_CANDIDATES = ["arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf", "DejaVuSans.ttf"]


def _font(size):
    for name in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def make_image(title, subtitle="", variant=0):
    rnd = random.Random(hash((title, variant)) & 0xFFFF)
    img = Image.new("RGB", (W, H), "#0A192F")
    d = ImageDraw.Draw(img, "RGBA")
    # вертикальний градієнт
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(10 + int(10 * t), 25 + int(35 * t), 47 + int(60 * t), 255))
    # сітка
    for x in range(0, W, 80):
        d.line([(x, 0), (x, H)], fill=(56, 189, 248, 28))
    for y in range(0, H, 80):
        d.line([(0, y), (W, y)], fill=(56, 189, 248, 28))
    # силует будівель
    base = H - 160
    x = 80 + variant * 40
    while x < W - 120:
        w = rnd.randint(110, 220)
        h = rnd.randint(260, 640)
        d.rectangle([x, base - h, x + w, base], fill=(29, 78, 216, 70), outline=(56, 189, 248, 150), width=3)
        for wy in range(base - h + 30, base - 30, 54):
            for wx in range(x + 20, x + w - 30, 44):
                if rnd.random() > 0.35:
                    d.rectangle([wx, wy, wx + 20, wy + 28], fill=(186, 230, 253, 120))
        x += w + rnd.randint(20, 60)
    d.line([(0, base), (W, base)], fill=(56, 189, 248, 200), width=4)
    # підпис
    d.text((80, 70), title, font=_font(76), fill=(255, 255, 255, 255))
    if subtitle:
        d.text((82, 170), subtitle, font=_font(36), fill=(147, 197, 253, 255))
    d.text((W - 80, H - 70), "КОНСЕНСУС ТМ", font=_font(28), fill=(56, 189, 248, 255), anchor="rs")
    return img


def make_file(title, subtitle="", variant=0, name="img.jpg"):
    buf = io.BytesIO()
    make_image(title, subtitle, variant).save(buf, "JPEG", quality=84)
    return name, ContentFile(buf.getvalue())
