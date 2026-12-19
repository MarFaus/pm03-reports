from pathlib import Path
HERE = Path(__file__).resolve().parent
s = (HERE.parents[1] / "lr53/tools/term_shots.py").read_text(encoding="utf-8")
a = s.index('ALL = "*"'); b = s.index('PROGRESS =')
shots = {
    "t01-json": ("l31.log", ["python3 /tmp/l31_example.py", "python3 /tmp/l31_r103.py"]),
    "t02-logs": ("l31.log", ["docker compose ps -a", "docker compose logs --tail 5 app", "docker compose logs --since 10m -t", "docker compose logs --since 10m app"]),
    "t03-db": ("l31.log", ["docker compose logs --tail 5 db"]),
}
s = s[:a] + 'ALL = "*"\nSHOTS = ' + repr(shots) + "\n\n" + s[b:]
(HERE / "term_shots.py").write_text(s.replace("ЛР 53", "Лекция 31"), encoding="utf-8")
