"""Схемы для отчёта ЛР 53 (Pillow, чёрно-белые). Запуск: python diagrams.py <папка_shots>"""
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






# 1. Поток журналов app и notification
im = Image.new("RGB", (1800, 700), "white"); d = ImageDraw.Draw(im)
d.text((900, 35), "Централизованный сбор журналов app и notification (проект)", font=FB, fill="black", anchor="mm")
box(d, (40, 110, 340, 250), "app", "JSON в stdout")
box(d, (40, 330, 340, 470), "notification", "JSON в stdout")
box(d, (450, 200, 800, 380), "Docker json-file", "max-size 10m", "max-file 3")
box(d, (920, 200, 1260, 380), "Агент сбора", "Fluent Bit / Alloy", "буфер на диске")
box(d, (1380, 120, 1760, 280), "Хранилище", "Loki, срок 14 дней", "внутренняя сеть")
box(d, (1380, 340, 1760, 480), "Поиск", "Grafana, вход по ролям")
arrow(d, (340, 180), (450, 260)); arrow(d, (340, 400), (450, 320))
arrow(d, (800, 290), (920, 290)); arrow(d, (1260, 260), (1380, 200)); arrow(d, (1570, 280), (1570, 340))
d.rounded_rectangle((40, 530, 1760, 670), 12, outline="#999999", width=2, fill="#f2f2f2")
for i, t in enumerate(["Метаданные: service, container, env=lab, version=0.8, host. Поля записи: timestamp UTC, level, event, request_id, status, duration_ms",
                       "Фильтры: {service=\"app\"} | json | level=\"ERROR\" (10 мин);  {service=~\"app|notification\"} | json | request_id=\"r-102\";  {service=\"notification\"} | json | level=\"WARNING\"",
                       "Хранилище недоступно: агент копит буфер, json-file продолжает писать с ротацией; при переполнении буфера старые записи теряются"]):
    d.text((900, 560 + i * 40), t, font=FS, fill="#333333", anchor="mm")
im.save(OUT / "01-flow.png")
print("ok")
