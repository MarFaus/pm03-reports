from pathlib import Path
HERE = Path(__file__).resolve().parent
s = (HERE.parents[1] / "lr53/tools/term_shots.py").read_text(encoding="utf-8")
a = s.index('ALL = "*"'); b = s.index('PROGRESS =')
shots = {
    "t01-images": ("l35.log", ["docker compose ps -a", "docker compose images app", "docker image ls", "docker image inspect", "docker inspect cloudapp"]),
    "t02-config": ("l35.log", ["docker compose config --quiet", "docker compose config --images", "grep -n", "docker compose exec -T app alembic", "curl -s"]),
}
s = s[:a] + 'ALL = "*"\nSHOTS = ' + repr(shots) + "\n\n" + s[b:]
(HERE / "term_shots.py").write_text(s.replace("ЛР 53", "Лекция 35"), encoding="utf-8")
