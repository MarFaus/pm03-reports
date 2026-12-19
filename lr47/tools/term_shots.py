"""Снимки окон терминала из реальных логов прогона ЛР 47 (вывод берётся дословно).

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
SHOTS = {'t01-env': ('lr47_env.log', '*'), 'w01-prep': ('w_prep.log', '*'), 'w02-access': ('w_pos.log', [('curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i "$u/status"', 1), ('curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -v -o NUL "$u/status" 2>&1 | Select-String "subject:|issuer:|expire date|SSL connection|HTTP/1.1 200"', 1), ('curl.exe --resolve $r443 -s -o NUL "$u/status"; "exit code: $LASTEXITCODE"', 1), ('curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -o NUL -w "/docs %{http_code} %{content_type}`n" "$u/docs"', 1), ('(curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s "$u/docs" | Select-String "<title>").Line.Trim()', 1), ('$api = curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s "$u/openapi.json" | ConvertFrom-Json; $api.info.version; ($api.paths.PSObject.Properties.Name -contains "/objects")', 1)]), 't02-tls': ('lr47_tls.log', '*'), 'w03-create': ('w_pos.log', [('cnt', 1), ('curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i -F "file=@lr47-ok.txt;type=text/plain" "$u/objects"', 1), ('curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i -F "file=@lr47-1000000.bin" "$u/objects"', 1)]), 'w04-read': ('w_neg.log', [('curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i "$u/objects/1"', 1), ('curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s "$u/objects/1/download"', 1), ('(curl.exe -s --ssl-no-revoke --cacert $ca --resolve $r443 "$u/objects" | ConvertFrom-Json).id -contains 999999', 1), ('curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i "$u/objects/999999"', 1)]), 'w05-invalid': ('w_neg.log', [('cnt', 1), ('curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i -F "document=@lr47-ok.txt" "$u/objects"', 1), ('curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i -X POST "$u/objects"', 1), ('curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i "$u/objects/abc"', 1), ('curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i -F "file=@lr47-1100000.bin" "$u/objects" | Select-Object -First 3', 1), ('cnt', 2)]), 'w06-auth': ('w_neg.log', [('curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i "$u/auth/me"', 1)]), 'w07-delete': ('w_neg.log', [('curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i -X DELETE "$u/objects/1"', 1), ('curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -o NUL -w "GET после удаления: %{http_code}`n" "$u/objects/1"', 1), ('curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i -X DELETE "$u/objects/1"', 2), ('curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -X DELETE "$u/objects/2"', 1), ('curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s "$u/status"', 1), ('cnt', 3)]), 'g01-git': ('git_lr47.log', '*')}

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
    text = Path(LOGS, log).read_text(encoding="utf-8-sig")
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
