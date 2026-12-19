"""Схемы для отчёта ЛР 49 (Pillow, чёрно-белые). Запуск: python diagrams.py <папка_shots>"""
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





import csv
RES = Path(__file__).resolve().parents[2] / "cloud-application/docs/testing/load-results"

# 1. Объект испытания и путь запросов
im = Image.new("RGB", (1800, 600), "white"); d = ImageDraw.Draw(im)
d.text((900, 35), "Объект испытания и путь запросов", font=FB, fill="black", anchor="mm")
box(d, (40, 200, 400, 380), "Locust 2.46", "Windows, .venv-test", "1–10 пользователей")
box(d, (520, 200, 820, 380), "Nginx :443", "TLS cloudapp.test")
box(d, (940, 200, 1240, 380), "app 0.8", "uvicorn, 1 процесс")
box(d, (1380, 90, 1760, 230), "GET /status", "ответ из памяти процесса")
box(d, (1380, 300, 1760, 440), "PostgreSQL 16", "GET /objects (СРСП)")
arrow(d, (400, 290), (520, 290), "HTTPS")
arrow(d, (820, 290), (940, 290), "HTTP")
arrow(d, (1240, 250), (1380, 160))
arrow(d, (1240, 330), (1380, 370), "SQL")
d.text((900, 520), "Генератор и сервер (WSL2) работают на одном ПК: Ryzen 5 5600G, 12 потоков", font=FS, fill="#333333", anchor="mm")
d.text((900, 555), "docker stats снимался на сервере в середине P5 и P10", font=FS, fill="#333333", anchor="mm")
im.save(OUT / "01-path.png")

# 2. Фактический профиль: число пользователей по журналам истории Locust
runs = ["P0", "P1", "P5", "P10", "P5b", "O5"]
data = {}
for r in runs:
    with open(RES / f"{r}_stats_history.csv", encoding="utf-8") as f:
        data[r] = [(int(x["Timestamp"]), int(x["User Count"])) for x in csv.DictReader(f)]
t0 = data["P0"][0][0]; t1 = data["O5"][-1][0]
im = Image.new("RGB", (1800, 640), "white"); d = ImageDraw.Draw(im)
d.text((900, 35), "Фактический профиль нагрузки 17.12.2026 (по *_stats_history.csv)", font=FB, fill="black", anchor="mm")
L, R, T, Bm = 200, 1740, 120, 520
X = lambda t: L + (t - t0) / (t1 - t0) * (R - L)
Y = lambda u: Bm - u / 10 * (Bm - T)
for u in range(0, 11, 2):
    d.line([(L, Y(u)), (R, Y(u))], fill="#e5e5e5", width=1)
    d.text((L - 15, Y(u)), str(u), font=FS, fill="black", anchor="rm")
d.line([(L, T), (L, Bm)], fill="black", width=2); d.line([(L, Bm), (R, Bm)], fill="black", width=2)
for s in range(0, t1 - t0 + 1, 60):
    d.line([(X(t0 + s), Bm), (X(t0 + s), Bm + 8)], fill="black", width=2)
    d.text((X(t0 + s), Bm + 22), str(s), font=FS, fill="black", anchor="mm")
d.text(((L + R) / 2, Bm + 60), "время от начала P0, с", font=FS, fill="black", anchor="mm")
d.text((80, (T + Bm) / 2), "пользователи", font=FS, fill="black", anchor="mm")
for r in runs:
    pts = [(X(t), Y(u)) for t, u in data[r]]
    col = "#888888" if r in ("P0", "P5b", "O5") else "black"
    d.line(pts, fill=col, width=4)
    mid = data[r][len(data[r]) // 2][0]
    top = max(u for _, u in data[r])
    d.text((X(mid), Y(top) - 22), r, font=FB, fill=col, anchor="mm")
d.text((900, 610), "Чёрным — измерительные прогоны, серым — прогрев и самостоятельные. Между прогонами пауза 15 с и TC-001", font=FS, fill="#333333", anchor="mm")
im.save(OUT / "02-profile.png")
print("ok")
