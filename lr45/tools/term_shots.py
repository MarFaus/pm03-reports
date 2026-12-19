"""Снимки окон терминала из реальных логов прогона ЛР 45 (вывод берётся дословно).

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

L = "lr45.log"
W = "win_lr45.log"
ALL = "*"
P = 'sudo docker compose exec -T db psql '
SHOTS = {
    "t01-state": (L, ['sudo docker compose ps --format "table {{.Service}}\\t{{.Image}}', "systemctl is-active nginx", "sudo ufw status | head", "curl -s --cacert"]),
    "t02-params": (L, ["DB_USER=", P + "--version", "sudo docker compose exec -T db pg_isready", P + '-U "$DB_USER" -d "$DB_NAME" -c "SELECT *']),
    "t03-backups": (L, ["sudo ls -lht backups/", "sudo du -h backups/*", "RUN_ID=", 'ls -ld "$CHECK_DIR"']),
    "t04-expected": (L, [P + '-X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$DB_NAME" -c "COPY (SELECT id', 'cat "$CHECK_DIR/expected_records.csv"',
                         P + '-X -At -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$DB_NAME"', 'cat "$CHECK_DIR/expected_structure.csv"']),
    "t05-reference-sha": (L, ['BACKUP_FILE=', 'ls -lh "$BACKUP_FILE"', '(cd "$CHECK_DIR" || exit 1; sha256sum cloudapp', 'cat "$CHECK_DIR/SHA256SUMS"',
                              '(cd "$CHECK_DIR" || exit 1; sha256sum -c SHA256SUMS); echo']),
    "t06-list": (L, ['sudo docker compose exec -T db pg_restore --list < "$BACKUP_FILE"', 'grep "lr44_lab"', 'wc -l "$CHECK_DIR/archive']),
    "t07-modified": (L, ['mkdir -p "$CHECK_DIR/modified"', '(cd "$CHECK_DIR/modified"', 'sudo docker compose exec -T db pg_restore --list < "$CHECK_DIR/modified']),
    "t08-corrupted": (L, ['mkdir -p "$CHECK_DIR/corrupted"', '(cd "$CHECK_DIR/corrupted"', 'sudo docker compose exec -T db pg_restore --list < "$CHECK_DIR/corrupted',
                          "head -c 16", 'ls -l "$BACKUP_FILE"', ('(cd "$CHECK_DIR" || exit 1; sha256sum -c SHA256SUMS)', 1)]),
    "t09-checkdb": (L, ['printf "Source', "sudo docker compose exec -T db createdb", P + '-U "$DB_USER" -d "$CHECK_DB" -c "SELECT current',
                        ('(cd "$CHECK_DIR" || exit 1; sha256sum -c SHA256SUMS)', 2), "RESTORE_START"]),
    "t10-restore-log": (L, [('wc -l "$CHECK_DIR/restore.log"', 1, 22)]),
    "t11-restored-objects": (L, [P + '-U "$DB_USER" -d "$CHECK_DB" -c "\\dn"', P + '-U "$DB_USER" -d "$CHECK_DB" -c "\\dt public', P + '-U "$DB_USER" -d "$CHECK_DB" -c "\\dt lr44']),
    "t12-structure": (L, [P + '-U "$DB_USER" -d "$CHECK_DB" -c "\\d+', P + '-X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$CHECK_DB" -c "COPY (SELECT ordinal',
                          'diff -u "$CHECK_DIR/expected_structure', "if cmp -s \"$CHECK_DIR/expected_structure"]),
    "t13-data": (L, [P + '-X -At -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$CHECK_DB"', P + '-X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$CHECK_DB" -c "COPY (SELECT id',
                     'diff -u "$CHECK_DIR/expected_records', 'if cmp -s "$CHECK_DIR/expected_records']),
    "t14-constraints": (L, [P + '-U "$DB_USER" -d "$CHECK_DB" -c "SELECT constraint_name', P + '-U "$DB_USER" -d "$CHECK_DB" -c "SELECT conname']),
    "t15-sql-checks": (L, ['cat $S/sql/1_not_null.sql', P + '-X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$CHECK_DB" < $S/sql/1',
                           P + '-X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$CHECK_DB" < $S/sql/2', P + '-X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$CHECK_DB" < $S/sql/3',
                           P + '-U "$DB_USER" -d "$CHECK_DB" -c "SELECT COUNT']),
    "t16-backup-sh": (L, ["sudo cp -a scripts/backup.sh", "bash -n scripts/backup.sh", "sudo ./scripts/backup.sh", "sudo ls -lht backups/ | head", "NEW="]),
    "t17-verify-pass": (L, ["sed \"s/\\r$//\" $REPO/verify-constraints", "chmod +x", 'sudo ./scripts/verify-backup.sh "$CHECK_DIR"']),
    "t18-run-files": (L, ['sudo ls -lt "$CHECK_DIR"', "RUN="]),
    "t19-neg-hash": (L, ["NEGATIVE_DIR=", (P + '-At -U "$DB_USER" -d postgres', 1), 'sudo ./scripts/verify-backup.sh "$NEGATIVE_DIR"', (P + '-At -U "$DB_USER" -d postgres', 2)]),
    "t20-neg-data": (L, ["LOGICAL_DIR=", '(cd "$LOGICAL_DIR"', 'sudo ./scripts/verify-backup.sh "$LOGICAL_DIR"']),
    "t21-neg-content": (L, ["CONTENT_DIR=", '(cd "$CONTENT_DIR"', 'sudo ./scripts/verify-backup.sh "$CONTENT_DIR"']),
    "t22-generations": (L, ["sudo ls -l backups/cloudapp_2026", "for f in", 'sudo docker compose exec -T db createdb -U "$DB_USER" -T template0 "$GEN_DB"',
                            P + '-U "$DB_USER" -d "$GEN_DB"', "for db in"]),
    "t23-ops": (L, ['sudo docker compose ps --format "table {{.Service}}\\t{{.Status}}"', ("sudo docker compose exec -T db pg_isready", 2),
                    "sudo docker compose exec app python", ("systemctl is-active nginx", 2), "sudo ufw status numbered"]),
    "t24-test-dbs": (L, [P + '-U "$DB_USER" -d postgres -c "SELECT datname', "sudo du -sh"]),
    "w01-client": (W, ALL),
    "g01-git": ("git_lr45.log", ["git status --short", "git diff --stat", "git add", "git diff --cached | grep", "git commit", "git push"]),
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
        parts = raw.split(chr(13))
        ln = parts[-1] if len(parts) > 1 else raw
        if ln.startswith("##########") or ln.startswith("--- "):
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
