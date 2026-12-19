"""Создаёт lr52/tools/term_shots.py из рендерера ЛР 51 с набором снимков ЛР 52."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE.parents[1] / "lr51/tools/term_shots.py").read_text(encoding="utf-8")
a = s.index('ALL = "*"'); b = s.index('PROGRESS =')
L1, L2 = "lr52_1.log", "lr52_2.log"
shots = {
    "t01-services": (L1, ["sudo docker compose config --services", "sudo docker compose ps -a", "date -u"]),
    "t02-app-tail": (L1, [("sudo docker compose logs --tail 30 -t app", 1, 12)]),
    "t03-db-tail": (L1, [("sudo docker compose logs --tail 20 -t db", 1, 12), "sudo docker compose logs --tail 6 -t notification", "sudo nginx -T"]),
    "w01-requests": ("win_lr52.log", "*"),
    "t04-filter": (L2, ["date -u", "sudo docker compose logs --since 10m -t app | wc -l", "sudo docker compose logs --since 10m -t app | grep -c", "sudo docker compose logs --since 10m -t app 2>&1 | grep -E '(/status"]),
    "t05-levels": (L2, ["sudo docker compose logs --since 10m -t app 2>&1 | grep -Ei", "sudo docker compose logs --since 10m -t notification db", "sudo tail -n 400 /var/log/nginx/cloudapp.access.log | grep -E '\"GET /(status|auth/me) ' | tail", "sudo tail -n 400 /var/log/nginx/cloudapp.access.log | grep -E '\"GET /(status|auth/me) ' | awk"]),
    "t06-db-week": (L2, ["sudo docker compose logs --since 168h -t db 2>&1 | grep -Ei", "sudo docker compose logs --since 168h -t db 2>&1 | grep -Eio"]),
    "g01-git": ("git_lr52.log", ["git rev-parse", "git add", "git diff --cached | grep", "git commit", "git push"]),
}
s = s[:a] + 'ALL = "*"\nSHOTS = ' + repr(shots) + "\n\n" + s[b:]
s = s.replace("ЛР 51", "ЛР 52")
(HERE / "term_shots.py").write_text(s, encoding="utf-8")
print("ok")
