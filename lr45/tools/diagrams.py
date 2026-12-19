"""Схемы для отчёта ЛР 45 (Pillow, чёрно-белые). Запуск: python diagrams.py <папка_shots>"""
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



# 1. Эталонный комплект и контрольное восстановление
im = Image.new("RGB", (1800, 980), "white"); d = ImageDraw.Draw(im)
d.text((900, 35), "Проверка резервной копии: от эталона до вывода о пригодности (ЛР 45)", font=FB, fill="black", anchor="mm")
box(d, (40, 100, 370, 260), "Рабочая БД", "cloud_application", "схема lr44_lab, 3 записи")
d.rounded_rectangle((520, 90, 1000, 470), 14, outline="black", width=3)
d.text((760, 115), "Эталонный комплект (CHECK_DIR)", font=FB, fill="black", anchor="mm")
for i, t in enumerate(["cloudapp_reference.dump", "expected_records.csv", "expected_count.txt", "expected_structure.csv", "SHA256SUMS"]):
    d.rounded_rectangle((550, 150 + i * 62, 970, 200 + i * 62), 10, outline="black", width=2, fill="#f0f0f0" if t == "SHA256SUMS" else "white")
    d.text((760, 175 + i * 62), t, font=FS, fill="black", anchor="mm")
arrow(d, (370, 150), (550, 175), "pg_dump -Fc", off=(0, -26))
arrow(d, (370, 215), (550, 240), "COPY ... CSV", off=(0, 30))
box(d, (1100, 100, 1500, 230), "1. Файлы и SHA-256", "test -s, sha256sum --strict -c")
box(d, (1100, 270, 1500, 400), "2. Состав архива", "pg_restore --list")
box(d, (1100, 440, 1500, 570), "3. Восстановление", "createdb cloudapp_lr45_*", "--single-transaction")
box(d, (1100, 610, 1500, 740), "4. Сравнение", "count, CSV, information_schema")
box(d, (1100, 780, 1500, 910), "5. Ограничения", "NOT NULL, PK, IDENTITY")
arrow(d, (1000, 280), (1100, 165))
for y in (230, 400, 570, 740):
    arrow(d, (1300, y), (1300, y + 40))
box(d, (520, 620, 1000, 780), "Контрольная БД", "отдельная база в том же", "экземпляре PostgreSQL 16")
arrow(d, (1100, 505), (1000, 680), "pg_restore", off=(0, -20))
box(d, (40, 620, 420, 780), "Итог", "PASS — копия пригодна", "FAIL — останов на этапе")
d.line([(1500, 845), (1600, 845), (1600, 950)], fill="black", width=3)

d.line([(1600, 950), (230, 950)], fill="black", width=3); arrow(d, (230, 950), (230, 780))
d.text((900, 930), "report.txt в каталоге run_XXXXXXXX", font=FS, fill="#333333", anchor="mm")
im.save(OUT / "01-verify-scheme.png")

# 2. Матрица результатов трёх комплектов (фактические результаты прогона)
im = Image.new("RGB", (1800, 620), "white"); d = ImageDraw.Draw(im)
d.text((900, 35), "Как verify-backup.sh отработал на трёх комплектах (фактический прогон 17.12.2026)", font=FB, fill="black", anchor="mm")
rows = [["Этап", "Исправный", "Повреждённый архив", "Неверный count", "Изменён CSV"],
        ["Обязательные файлы", "PASS", "PASS", "PASS", "PASS"],
        ["SHA-256", "PASS", "FAIL", "PASS", "PASS"],
        ["Состав архива", "PASS", "SKIP", "PASS", "PASS"],
        ["Восстановление", "PASS", "SKIP", "PASS", "PASS"],
        ["Количество записей", "PASS", "SKIP", "FAIL (4 / 3)", "PASS"],
        ["Содержимое записей", "PASS", "SKIP", "SKIP", "FAIL (id 2)"],
        ["Структура, ограничения", "PASS", "SKIP", "SKIP", "SKIP"],
        ["Итог / код выхода", "PASS / 0", "FAIL / 1", "FAIL / 1", "FAIL / 1"]]
table(d, 60, 80, [420, 280, 340, 340, 320], rows, h=58)
im.save(OUT / "02-verify-matrix.png")
print("ok")
