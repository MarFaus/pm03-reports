"""Создаёт lr50/tools/term_shots.py из рендерера ЛР 49 с набором снимков ЛР 50."""
from pathlib import Path

src = Path(__file__).resolve().parents[2] / "lr49/tools/term_shots.py"
s = src.read_text(encoding="utf-8")
a = s.index('ALL = "*"'); b = s.index('PROGRESS =')
new = r'''ALL = "*"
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

'''
s = s[:a] + new + s[b:]
s = s.replace("ЛР 49", "ЛР 50")
Path(__file__).with_name("term_shots.py").write_text(s, encoding="utf-8")
print("ok")
