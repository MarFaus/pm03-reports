"""Графики ЛР 50 по CSV ЛР 49 и серии docker stats. Запуск: python charts.py <папка_shots> [<копия в docs/testing>]"""
import csv
import re
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
COPY = Path(sys.argv[2]) if len(sys.argv) > 2 else None
ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "cloud-application/docs/testing/load-results"
LOGS = ROOT / "lr50/logs"
FS = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 22)
FB = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 26)


def agg(name):
    with open(RES / f"{name}_stats.csv", encoding="utf-8") as f:
        a = next(r for r in csv.DictReader(f) if r["Name"] == "Aggregated")
    n, fl = int(a["Request Count"]), int(a["Failure Count"])
    rps = float(a["Requests/s"])
    return {"rps": rps, "ok": rps * (1 - fl / n), "p50": int(a["50%"]), "p95": int(a["95%"])}


def chart(title, xlabel, ylabel, xs, series, ymax, yticks, hline=None, xticks=None, size=(1600, 820)):
    """series: [(подпись, [(x, y)], цвет, штрих, маркер)]"""
    im = Image.new("RGB", size, "white"); d = ImageDraw.Draw(im)
    W, H = size
    L, R, T, B = 170, W - 60, 110, H - 150
    d.text((W / 2, 40), title, font=FB, fill="black", anchor="mm")
    X = lambda x: L + (x - xs[0]) / (xs[1] - xs[0]) * (R - L)
    Y = lambda y: B - y / ymax * (B - T)
    for t in yticks:
        d.line([(L, Y(t)), (R, Y(t))], fill="#e3e3e3", width=1)
        d.text((L - 12, Y(t)), f"{t:g}", font=FS, fill="black", anchor="rm")
    for t in xticks:
        d.line([(X(t), B), (X(t), B + 8)], fill="black", width=2)
        d.text((X(t), B + 24), str(t), font=FS, fill="black", anchor="mm")
    d.line([(L, T), (L, B)], fill="black", width=2); d.line([(L, B), (R, B)], fill="black", width=2)
    d.text(((L + R) / 2, B + 62), xlabel, font=FS, fill="black", anchor="mm")
    lab = Image.new("RGBA", (500, 40), (255, 255, 255, 0))
    ImageDraw.Draw(lab).text((250, 20), ylabel, font=FS, fill="black", anchor="mm")
    lab = lab.rotate(90, expand=True); im.paste(lab, (40, int((T + B) / 2 - 250)), lab)
    if hline:
        y, txt = hline
        for x0 in range(L, R, 24):
            d.line([(x0, Y(y)), (min(x0 + 12, R), Y(y))], fill="#aa0000", width=3)
        d.text((R - 10, Y(y) - 18), txt, font=FS, fill="#aa0000", anchor="rm")
    legend_y = H - 50; lx = L
    for name, pts, col, dash, mark in series:
        pp = [(X(x), Y(y)) for x, y in pts]
        if dash:
            for (a, b) in zip(pp, pp[1:]):
                n = 20
                for i in range(0, n, 2):
                    p0 = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
                    p1 = (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)
                    d.line([p0, p1], fill=col, width=4)
        else:
            d.line(pp, fill=col, width=4)
        for (x, y), (px, py) in zip(pts, pp):
            if mark == "o":
                d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=col)
            else:
                d.rectangle((px - 8, py - 8, px + 8, py + 8), outline=col, width=3, fill="white")
            if name.endswith("*"):
                continue
        d.line([(lx, legend_y), (lx + 50, legend_y)], fill=col, width=4)
        d.text((lx + 62, legend_y), name.rstrip("*"), font=FS, fill="black", anchor="lm")
        lx += 90 + d.textlength(name, font=FS) + 40
    return im, d, X, Y


def save(im, name):
    im.save(OUT / name)
    if COPY:
        im.save(COPY / name)


runs = [(1, "P1"), (5, "P5"), (10, "P10")]
m = {u: agg(r) for u, r in runs}

# 1. RPS
im, d, X, Y = chart("Общий и успешный RPS в зависимости от числа пользователей (GET /status)",
                    "число виртуальных пользователей", "запросов в секунду", (0, 10.5),
                    [("общий RPS", [(u, m[u]["rps"]) for u, _ in runs], "black", False, "o"),
                     ("успешный RPS (F = 0, совпадает)", [(u, m[u]["ok"]) for u, _ in runs], "#777777", True, "s")],
                    7, [0, 1, 2, 3, 4, 5, 6, 7], xticks=[0, 1, 2, 4, 5, 6, 8, 10])
for u, _ in runs:
    d.text((X(u) + 14, Y(m[u]["rps"]) - 26), f"{m[u]['rps']:.2f}".replace(".", ","), font=FS, fill="black", anchor="lm")
save(im, "performance-rps.png")

# 2. Задержка
im, d, X, Y = chart("p50 и p95 в зависимости от числа пользователей (GET /status)",
                    "число виртуальных пользователей", "время ответа, мс", (0, 10.5),
                    [("p50", [(u, m[u]["p50"]) for u, _ in runs], "black", False, "o"),
                     ("p95", [(u, m[u]["p95"]) for u, _ in runs], "#777777", True, "s")],
                    550, [0, 100, 200, 300, 400, 500], hline=(500, "учебный порог p95 = 500 мс"),
                    xticks=[0, 1, 2, 4, 5, 6, 8, 10])
for u, _ in runs:
    d.text((X(u), Y(m[u]["p95"]) - 30), f"p95 {m[u]['p95']}", font=FS, fill="#555555", anchor="mm")
d.text((X(5.5), Y(160)), "p50 = 3 мс во всех прогонах; p95 от 4 до 21 мс,", font=FS, fill="black", anchor="mm")
d.text((X(5.5), Y(125)), "до порога больше 470 мс", font=FS, fill="black", anchor="mm")
save(im, "performance-latency.png")

# 3. CPU app по сериям docker stats
def series(log):
    pts, t = [], None
    for ln in (LOGS / log).read_text(encoding="utf-8").splitlines():
        if re.fullmatch(r"\d\d:\d\d:\d\d", ln):
            h, mi, s = map(int, ln.split(":")); t = h * 3600 + mi * 60 + s
        elif ln.startswith("app ") and t is not None:
            pts.append((t, float(ln.split()[1].rstrip("%"))))
    t0 = pts[0][0]
    return [(t - t0, c) for t, c in pts]

idle, load = series("lr50_series_idle.log"), series("lr50_series_P10b.log")
im, d, X, Y = chart("CPU контейнера app: стенд без нагрузки и во время P10b (серии docker stats)",
                    "секунды от начала серии", "CPU app, % одного ядра", (0, 28),
                    [("без нагрузки", idle, "#777777", True, "s"), ("P10b, 10 пользователей", load, "black", False, "o")],
                    30, [0, 5, 10, 15, 20, 25, 30], xticks=[0, 4, 8, 12, 16, 20, 24, 28])
im.save(OUT / "03-cpu-series.png")
if COPY:
    im.save(COPY / "performance-cpu-series.png")
print("ok")
