"""Снимки окон терминала из реальных логов прогона ЛР 50 (вывод берётся дословно).

Логи Linux: блоки «$ команда + вывод»; логи Windows (w*.log): «PS> команда + вывод».
Запуск: python term_shots.py <папка_logs> <папка_shots> [--print]
"""
import re
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

LOGS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
PRINT = "--print" in sys.argv
sys.stdout.reconfigure(encoding="utf-8")
OUT.mkdir(parents=True, exist_ok=True)

ALL = "*"
LG = "lr50_logs.log"
SHOTS = {
    "t01-logs": (LG, [c for c in [
        "sudo docker compose logs --no-log-prefix --since 2026-12-17T16:45:50+05:00 --until 2026-12-17T16:46:52+05:00 app | wc -l",
        "sudo docker compose logs --no-log-prefix --since 2026-12-17T16:45:50+05:00 --until 2026-12-17T16:46:52+05:00 app | grep -oE",
        "sudo docker compose logs --no-log-prefix --since 2026-12-17T16:45:50+05:00 --until 2026-12-17T16:46:52+05:00 app | grep -c '127.0.0.1'",
        "sudo docker compose logs --no-log-prefix --since 2026-12-17T16:45:50+05:00 --until 2026-12-17T16:46:52+05:00 app | grep 'GET /status'",
        "sudo docker compose logs --no-log-prefix --since 2026-12-17T16:45:50+05:00 --until 2026-12-17T16:46:52+05:00 notification",
        "sudo docker compose logs --no-log-prefix --since 2026-12-17T16:45:50+05:00 --until 2026-12-17T16:46:52+05:00 db"]]),
    "t02-config": (LG, ["sudo docker inspect cloudapp-lr38-app-1 --format 'NanoCpus", "sudo docker inspect cloudapp-lr38-app-1 --format '{{json", "sudo nginx -T"]),
    "t03-idle": ("lr50_series_idle.log", ALL),
    "w01-P10b": ("win1_P10b.log", [("& $locust @cfg", 1, 14)]),
    "w02-tls": ("win3_tls.log", ALL),
    "t04-metrics": ("lr50_metrics.log", ALL),
    "w03-check": ("win2_check.log", ALL),
    "g01-git": ("git_lr50.log", ["git add", "git diff --cached | grep", "git commit", "git push"]),
}

PROGRESS = re.compile(r"^\s*(% Total|Dload|\d+\s+\d+\s+\d+\s+\d+\s+\d+\s+\d+\s+\d+\s+\d+\s+[-\d:]+)")
FONT = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 21)
FONT_B = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 21)
TITLE = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 21)
W, PAD, LH, BAR = 1900, 22, 28, 44
CW = FONT.getlength("M")
MAXC = int((W - 2 * PAD) // CW)
BG, FG = (30, 30, 30), (225, 225, 225)


def blocks(log):
    """Список (команда, [строки вывода]) в порядке лога. Вывод без перевода строки (curl)
    отделяется от следующего '$ '."""
    text = Path(LOGS, log).read_text(encoding="utf-8")
    res = []
    for raw in text.split(chr(10)):
        raw = raw.expandtabs(8)
        raw = re.sub(r' {60,}', lambda m: ' ' * (len(m.group()) - 56), raw)
        raw = re.sub(r'-{70,}', lambda m: '-' * (len(m.group()) - 56), raw)
        parts = raw.split(chr(13))
        ln = parts[-1] if len(parts) > 1 else raw
        if ln.startswith("# ") or ln.startswith("##########") or ln.startswith("--- "):
            continue
        m = re.match(r"^(.*?\})\$ (.*)$", ln)  # JSON без \n + следующая команда
        if m and res:
            res[-1][1].append(m.group(1))
            ln = "$ " + m.group(2)
        if ln.startswith("$ ") or ln.startswith("PS> "):
            res.append((ln.split(" ", 1)[1], []))
        elif res and not PROGRESS.match(ln):
            res[-1][1].append(ln)
    return res


def pick(log, specs):
    bl = blocks(log)
    out = []
    pr = "PS> " if log.startswith("w") else "$ "
    if specs == ALL:
        specs = [(b[0], i + 1) for i, b in enumerate(bl)]
        specs = [(c, sum(1 for x in bl[:k + 1] if x[0] == c)) for k, (c, _) in enumerate(specs)]
    for sp in specs:
        if isinstance(sp, str):
            sp = (sp,)
        prefix, nth, tail = (list(sp) + [1, None])[:3] if len(sp) == 1 else (list(sp) + [None])[:3]
        hits = [b for b in bl if b[0] == prefix] or [b for b in bl if b[0].startswith(prefix)]
        if len(hits) < nth:
            sys.exit(f"{log}: нет {nth}-го блока для «{prefix}»")
        cmd, body = hits[nth - 1]
        clean = []
        for x in body:
            if not x.strip() and (not clean or not clean[-1].strip()):
                continue
            clean.append(x)
        while clean and not clean[-1].strip():
            clean.pop()
        if tail:
            clean = clean[-tail:]
        if out:
            out.append("")
        out.append(pr + cmd)
        out.extend(clean)
    return out


def wrap(lines):
    res = []
    for ln in lines:
        ln = ln.rstrip()
        is_cmd = ln.startswith("$ ") or ln.startswith("PS> ")
        first = True
        while len(ln) > MAXC:
            res.append((ln[:MAXC], is_cmd, first))
            ln = ("  " if is_cmd else "") + ln[MAXC:]
            first = False
        res.append((ln, is_cmd, first))
    return res


for name, (log, specs) in SHOTS.items():
    lines = pick(log, specs)
    win = log.startswith("w")
    git = log.startswith("g")
    if PRINT:
        print(f"===== {name}")
        print("\n".join(lines))
    rows = wrap(lines)
    H = BAR + PAD + LH * len(rows) + PAD
    im = Image.new("RGB", (W, H), (12, 12, 12) if win else BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, BAR), fill=(55, 55, 55))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse((18 + i * 30, 14, 34 + i * 30, 30), fill=c)
    d.text((W / 2, BAR / 2), "Windows PowerShell — PCMarFaus (Windows-host)" if win else "Git Bash — PCMarFaus (Windows-host), cloud-application" if git else "root@PCMarFaus: Ubuntu-22.04 (WSL2) — Linux-VM", font=TITLE, fill=(220, 220, 220), anchor="mm")
    y = BAR + PAD
    for text, is_cmd, first in rows:
        if is_cmd and first:
            p, rest = text.split(" ", 1)
            d.text((PAD, y), p, font=FONT_B, fill=(110, 205, 110) if p == "$" else (240, 220, 90))
            d.text((PAD + (len(p) + 1) * CW, y), rest, font=FONT_B, fill=(255, 255, 255))
        else:
            d.text((PAD, y), text, font=FONT_B if is_cmd else FONT, fill=(255, 255, 255) if is_cmd else FG)
        y += LH
    d.rectangle((0, 0, W - 1, H - 1), outline=(80, 80, 80), width=2)
    im.save(OUT / f"{name}.png")
print("shots:", len(SHOTS))
