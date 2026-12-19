"""Схемы для отчёта ЛР 48 (Pillow, чёрно-белые). Запуск: python diagrams.py <папка_shots>"""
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





# 1. Что проверяет HTTPS-тест и что проверяет TestClient
im = Image.new("RGB", (1800, 760), "white"); d = ImageDraw.Draw(im)
d.text((900, 35), "Путь запроса в двух вариантах автотестов", font=FB, fill="black", anchor="mm")
d.text((60, 110), "test_lr48_api.py (httpx, внешний HTTPS)", font=FB, fill="black", anchor="lm")
xs = [(40, 330, "pytest", "fixture client"), (390, 680, "httpx + ssl", "CA учебного стенда"), (740, 1030, "Сеть", "Windows → WSL, UFW"),
      (1090, 1380, "Nginx :443", "TLS, cloudapp.test"), (1440, 1760, "app 0.8", "PostgreSQL 16")]
for a, b, t, s2 in xs:
    box(d, (a, 150, b, 290), t, s2)
for i in range(len(xs) - 1):
    arrow(d, (xs[i][1], 220), (xs[i + 1][0], 220))
d.text((60, 400), "test_lr48_selfwork.py (FastAPI TestClient, внутри процесса)", font=FB, fill="black", anchor="lm")
box(d, (40, 440, 330, 580), "pytest", "fixture local_client")
box(d, (390, 440, 680, 580), "TestClient", "вызов ASGI без сокета")
for a, b, t in [(740, 1030, "сеть: нет"), (1090, 1380, "Nginx, TLS: нет")]:
    d.rounded_rectangle((a, 440, b, 580), 14, outline="#999999", width=2, fill="#eeeeee")
    d.text(((a + b) / 2, 470), t, font=FS, fill="#777777", anchor="mm")
box(d, (1440, 440, 1760, 580), "app (тот же код)", "временная SQLite")
arrow(d, (330, 510), (390, 510))
d.line([(680, 510), (1440, 510)], fill="black", width=3)
d.polygon([(1440, 510), (1424, 502), (1424, 518)], fill="black")
d.text((900, 680), "HTTPS-тест проверяет всю цепочку до рабочей базы, но только читает. TestClient проверяет код приложения", font=FS, fill="#333333", anchor="mm")
d.text((900, 715), "на изолированных данных, а TLS, Nginx, сеть и PostgreSQL в нём не участвуют", font=FS, fill="#333333", anchor="mm")
im.save(OUT / "01-paths.png")
print("ok")
