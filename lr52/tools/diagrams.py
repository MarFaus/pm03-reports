"""Схемы для отчёта ЛР 52 (Pillow, чёрно-белые). Запуск: python diagrams.py <папка_shots>"""
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 26)
FS = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 22)
FB = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 26)


def box(d, xy, text, *subs, fill="white"):
    x0, y0, x1, y1 = xy
    d.rounded_rectangle(xy, 14, outline="black", width=3, fill=fill)
    n = 1 + len(subs)
    cy = (y0 + y1) / 2 - 15 * (n - 1)
    d.text(((x0 + x1) / 2, cy), text, fill="black", font=FB, anchor="mm")
    for i, t in enumerate(subs):
        d.text(((x0 + x1) / 2, cy + 30 * (i + 1)), t, fill="#333333", font=FS, anchor="mm")


def arrow(d, a, b, label=None, off=(0, -20), anchor="mm"):
    d.line([a, b], fill="black", width=3)
    (x0, y0), (x1, y1) = a, b
    ang = math.atan2(y1 - y0, x1 - x0)
    s = 16
    d.polygon([b, (x1 - s * math.cos(ang - 0.4), y1 - s * math.sin(ang - 0.4)),
               (x1 - s * math.cos(ang + 0.4), y1 - s * math.sin(ang + 0.4))], fill="black")
    if label:
        d.text(((x0 + x1) / 2 + off[0], (y0 + y1) / 2 + off[1]), label, fill="#333333", font=FS, anchor=anchor)


def cross(d, c, r=16):
    x, y = c
    d.line([(x - r, y - r), (x + r, y + r)], fill="black", width=5)
    d.line([(x - r, y + r), (x + r, y - r)], fill="black", width=5)


def table(d, x, y, widths, rows, h=40):
    for ri, row in enumerate(rows):
        cx = x
        for ci, (w, t) in enumerate(zip(widths, row)):
            d.rectangle([cx, y + ri * h, cx + w, y + (ri + 1) * h], outline="black", width=2,
                        fill="#e8e8e8" if ri == 0 else "white")
            d.text((cx + 10, y + ri * h + h / 2), t, font=FB if ri == 0 else FS, fill="black", anchor="lm")
            cx += w





# 1. Хронология учебных операций r-101 и r-102
im = Image.new("RGB", (1800, 820), "white"); d = ImageDraw.Draw(im)
d.text((900, 35), "Учебный пример: хронология r-101 и r-102 (время UTC, 10:00:00 + мс)", font=FB, fill="black", anchor="mm")
L, R = 140, 1720
X = lambda ms: L + ms / 3400 * (R - L)
for ms in range(0, 3401, 500):
    d.line([(X(ms), 700), (X(ms), 712)], fill="black", width=2)
    d.text((X(ms), 735), f"{ms}", font=FS, fill="black", anchor="mm")
d.line([(L, 700), (R, 700)], fill="black", width=2)
d.text((900, 775), "миллисекунды от 10:00:00.000", font=FS, fill="black", anchor="mm")
def lane(y, name):
    d.text((L - 20, y), name, font=FB, fill="black", anchor="rm")
    d.line([(L, y), (R, y)], fill="#dddddd", width=1)
def ev(ms, y, label, up=True, bold=False, fill="white"):
    d.ellipse((X(ms) - 9, y - 9, X(ms) + 9, y + 9), outline="black", width=3, fill=fill)
    d.text((X(ms), y + (-30 if up else 30)), label, font=FB if bold else FS, fill="black", anchor="mm")
# r-101
d.text((L, 110), "r-101 (успешно, 180 мс)", font=FB, fill="black", anchor="lm")
lane(170, "app"); lane(230, "notif.")
d.rectangle((X(100), 160, X(280), 180), outline="black", width=2, fill="#eeeeee")
ev(120, 230, "received 120", up=True); ev(250, 230, "accepted 250", up=False)
d.text((X(380), 170), "requested 100 → 200 в 280", font=FS, fill="black", anchor="lm")
# r-102
d.text((L, 320), "r-102 (504 через 2040 мс)", font=FB, fill="black", anchor="lm")
lane(400, "app"); lane(520, "notif.")
d.rectangle((X(1000), 390, X(3040), 410), outline="black", width=2, fill="#eeeeee")
ev(1000, 400, "requested 1000")
ev(3030, 400, "WARNING timeout 3030", up=True, bold=True, fill="#bbbbbb")
ev(3040, 400, "", fill="black")
d.text((X(3040) - 20, 440), "ERROR 504 в 3040", font=FB, fill="black", anchor="rm")
ev(1040, 520, "received 1040", up=False)
ev(3300, 520, "accepted 3300", up=False)
d.line([(X(1040), 600), (X(3300), 600)], fill="#777777", width=2)
d.text((X(2170), 625), "обработка в notification 2260 мс", font=FS, fill="#333333", anchor="mm")
d.line([(X(3040), 470), (X(3300), 470)], fill="black", width=2)
d.text((X(3170) - 10, 490), "260 мс", font=FS, fill="black", anchor="mm")
d.text((X(2020), 300), "r-103 (GET /status, 1500) в анализ r-102 не входит", font=FS, fill="#777777", anchor="mm")
im.save(OUT / "01-timeline.png")
print("ok")
