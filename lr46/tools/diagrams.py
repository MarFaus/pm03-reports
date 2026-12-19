"""Схемы для отчёта ЛР 46 (Pillow, чёрно-белые). Запуск: python diagrams.py <папка_shots>"""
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




# 1. Объекты тестирования и требования
im = Image.new("RGB", (1800, 760), "white"); d = ImageDraw.Draw(im)
d.text((900, 35), "Объекты тестирования Cloud Application 0.8 и проверяемые требования", font=FB, fill="black", anchor="mm")
box(d, (40, 300, 360, 460), "Клиент Windows", "curl.exe, Swagger UI", "172.25.0.1")
box(d, (470, 300, 790, 460), "Nginx :443", "TLS, cloudapp.test", "REQ-01")
box(d, (900, 120, 1300, 640), "FastAPI app 0.8", fill="white")
for i, (t, r) in enumerate([("GET /status", "REQ-02"), ("/docs, /openapi.json", "REQ-03"), ("POST/GET /objects", "REQ-04, 05"),
                            ("GET /objects/{id} → 404", "REQ-06"), ("/auth/me (нет в 0.8)", "REQ-07"), ("DELETE /objects/{id}", "REQ-08")]):
    y = 200 + i * 70
    d.rounded_rectangle((930, y, 1270, y + 56), 10, outline="black", width=2, fill="#eeeeee" if "нет" in t else "white")
    d.text((945, y + 28), t, font=FS, fill="black", anchor="lm"); d.text((1258, y + 28), r, font=FS, fill="#333333", anchor="rm")
box(d, (1420, 160, 1760, 320), "PostgreSQL 16", "stored_objects")
box(d, (1420, 460, 1760, 620), "Хранилище файлов", "том app")
arrow(d, (360, 380), (470, 380), "HTTPS")
arrow(d, (790, 380), (900, 380), "HTTP")
arrow(d, (1300, 240), (1420, 240), "SQL")
arrow(d, (1300, 540), (1420, 540), "файлы")
d.text((900, 715), "Серым отмечен ресурс, которого нет в версии 0.8: тест TC-008 для него получит статус BLOCKED", font=FS, fill="#333333", anchor="mm")
im.save(OUT / "01-test-objects.png")

# 2. Классы эквивалентности для размера загружаемого файла
im = Image.new("RGB", (1800, 520), "white"); d = ImageDraw.Draw(im)
d.text((900, 35), "Классы эквивалентности размера тела запроса POST /objects (лимит Nginx 1 МБ)", font=FB, fill="black", anchor="mm")
x0, x1, y = 120, 1680, 260
d.line([(x0, y), (x1, y)], fill="black", width=4)
segs = [(x0, 300, "нет файла", "422 (TD-03)", "#dddddd"), (300, 1180, "допустимый размер", "201 (TD-01, TD-05)", "white"), (1180, x1, "больше лимита Nginx", "413 (TD-06)", "#dddddd")]
for a, b, t, r, f in segs:
    d.rectangle((a, y - 70, b, y - 10), outline="black", width=2, fill=f)
    d.text(((a + b) / 2, y - 40), t, font=FB, fill="black", anchor="mm")
    d.text(((a + b) / 2, y + 40), r, font=FS, fill="#333333", anchor="mm")
for xv, lab in [(300, "0"), (430, "26 Б\nTD-01"), (1010, "1 000 000\nTD-05"), (1180, "1 048 576\nлимит"), (1350, "1 100 000\nTD-06")]:
    d.line([(xv, y - 10), (xv, y + 10)], fill="black", width=3)
    d.multiline_text((xv, y + 110), lab, font=FS, fill="black", anchor="mm", align="center")
d.text((900, 470), "Лимит приложения 5 МБ через HTTPS недостижим: Nginx отклоняет запрос раньше", font=FS, fill="#333333", anchor="mm")
im.save(OUT / "02-boundary.png")
print("ok")
