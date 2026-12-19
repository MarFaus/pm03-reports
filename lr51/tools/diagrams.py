"""Схемы для отчёта ЛР 51 (Pillow, чёрно-белые). Запуск: python diagrams.py <папка_shots>"""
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





# 1. Уровни проверки и итоговые статусы
im = Image.new("RGB", (1800, 860), "white"); d = ImageDraw.Draw(im)
d.text((900, 35), "Уровни проверки безопасности Cloud Application 0.8 и результаты", font=FB, fill="black", anchor="mm")
rows = [
    ("Сеть", "UFW, публикация портов Docker", "SEC-06а", "PASS", "white"),
    ("Транспорт", "TLS с учебным CA, редирект HTTP → HTTPS", "SEC-05", "PASS", "white"),
    ("Аутентификация", "запрос без токена", "SEC-01", "FAIL", "#cfcfcf"),
    ("Авторизация", "роль с правом / без права", "SEC-02, SEC-03", "BLOCKED", "#eeeeee"),
    ("Входные данные", "неверный тип параметра", "SEC-04", "PASS", "white"),
    ("Секреты", "имена файлов в Git, передача в контейнер", "SEC-06б", "PASS", "white"),
]
y = 90
for lvl, what, code, st, fill in rows:
    d.rounded_rectangle((60, y, 1740, y + 100), 14, outline="black", width=3, fill=fill)
    d.text((90, y + 50), lvl, font=FB, fill="black", anchor="lm")
    d.text((420, y + 50), what, font=F, fill="black", anchor="lm")
    d.text((1250, y + 50), code, font=F, fill="#333333", anchor="lm")
    d.rounded_rectangle((1520, y + 22, 1710, y + 78), 10, outline="black", width=2, fill="white")
    d.text((1615, y + 50), st, font=FB, fill="black", anchor="mm")
    y += 118
d.text((900, 820), "Серым отмечены уровни, где обнаружено отклонение (FAIL) или нет предусловий (BLOCKED): в версии 0.8 нет аутентификации", font=FS, fill="#333333", anchor="mm")
im.save(OUT / "01-levels.png")
print("ok")
