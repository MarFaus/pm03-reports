"""Создаёт lr53/tools/term_shots.py из рендерера ЛР 52 с набором снимков ЛР 53."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE.parents[1] / "lr52/tools/term_shots.py").read_text(encoding="utf-8")
a = s.index('ALL = "*"'); b = s.index('PROGRESS =')
shots = {
    "t01-prep": ("lr53_1.log", ["sudo docker compose config --services", "sudo docker compose ps -a", "python3 --version", "sudo -v", "umask 077"]),
    "t02-first": ("lr53_1.log", ["ls -l collect53.py", "python3 collect53.py app db"]),
    "w01-requests": ("win_lr53.log", "*"),
    "t03-loop": ("lr53_2.log", ["for i in 1 2 3"]),
    "t04-store": ("lr53_2.log", ["ls -l", "python3 - <<'PY'   # выборки"]),
    "t05-search": ("lr53_3.log", "*"),
    "g01-git": ("git_lr53.log", ["git add", "git diff --cached | grep", "git commit", "git push"]),
}
s = s[:a] + 'ALL = "*"\nSHOTS = ' + repr(shots) + "\n\n" + s[b:]
s = s.replace("ЛР 52", "ЛР 53")
(HERE / "term_shots.py").write_text(s, encoding="utf-8")
print("ok")
