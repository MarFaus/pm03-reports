"""Создаёт lr45/tools/term_shots.py из рендерера ЛР 44 с набором снимков прогона ЛР 46."""
from pathlib import Path

src = Path(__file__).resolve().parents[2] / "lr44/tools/term_shots.py"
s = src.read_text(encoding="utf-8")
a = s.index('L = "lr44_gaps.log"'); b = s.index('PROGRESS =')
new = r'''L = "lr46.log"
W = "win_lr46.log"
ALL = "*"
SHOTS = {
    "t01-state": (L, ['sudo docker compose ps', "systemctl is-active nginx"]),
    "t02-openapi": (L, ["curl -s --cacert", "python3 -c"]),
    "t03-limits": (L, ["sudo docker compose exec -T app python", "sudo nginx -T", "sudo docker compose exec -T db psql"]),
    "w01-trial": (W, ALL),
    "g01-git": ("git_lr46.log", ["git add", "git diff --cached | grep", "git commit", "git push"]),
}

'''
s = s[:a] + new + s[b:]
s = s.replace("ЛР 44", "ЛР 46")
Path(__file__).with_name("term_shots.py").write_text(s, encoding="utf-8")
print("ok")
