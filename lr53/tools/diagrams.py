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





# 1. Архитектура учебного централизованного сбора
im = Image.new("RGB", (1800, 640), "white"); d = ImageDraw.Draw(im)
d.text((900, 35), "Учебный централизованный сбор журналов Cloud Application", font=FB, fill="black", anchor="mm")
box(d, (40, 110, 360, 250), "app", "журнал uvicorn")
box(d, (40, 330, 360, 470), "db", "журнал PostgreSQL")
box(d, (500, 200, 860, 380), "docker compose logs", "--since 24h --tail 100 -t", "по сервису")
box(d, (1000, 200, 1330, 380), "collect53.py", "время, уровень,", "событие, HTTP-код")
box(d, (1450, 120, 1760, 280), "events.sqlite3", "~/.cloudapp-lab53", "600 / каталог 700")
box(d, (1450, 340, 1760, 480), "SQL-выборки", "отдельный процесс, mode=ro")
arrow(d, (360, 180), (500, 260)); arrow(d, (360, 400), (500, 320))
arrow(d, (860, 290), (1000, 290))
arrow(d, (1330, 260), (1450, 200)); d.text((1240, 165), "INSERT OR IGNORE →", font=FS, fill="black", anchor="mm")
arrow(d, (1605, 280), (1605, 340))
d.rounded_rectangle((40, 520, 1760, 610), 12, outline="#999999", width=2, fill="#f2f2f2")
d.text((900, 548), "Не хранится: текст сообщения, адреса клиентов, возможные секреты. Нет: буфера, срока хранения,", font=FS, fill="#333333", anchor="mm")
d.text((900, 582), "идентификатора экземпляра контейнера, непрерывного сбора — запуск вручную или в цикле", font=FS, fill="#333333", anchor="mm")
im.save(OUT / "01-scheme.png")
print("ok")
