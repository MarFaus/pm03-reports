from pathlib import Path
HERE = Path(__file__).resolve().parent
s = (HERE.parents[1] / "lr53/tools/term_shots.py").read_text(encoding="utf-8")
a = s.index('ALL = "*"'); b = s.index('PROGRESS =')
shots = {
    "t01-state": ("l33.log", ["docker compose ps -a", "curl -s -i --max-time 5 http://127.0.0.1:8080/health", "curl -s -i --max-time 5 http://127.0.0.1:8080/status/dependencies", "docker compose logs --since 15m"]),
    "t02-net": ("l33.log", ["docker compose exec -T app python -c \"import socket; print", "docker compose exec -T app python -c \"import socket; socket.create_connection((\\\"db\\\",5432)", "docker compose exec -T app python -c \"import socket; socket.create_connection((\\\"db\\\",5433)", "docker compose exec -T db pg_isready"]),
    "t03-schema": ("l33.log", ["docker compose exec -T app alembic current", "docker compose exec -T db sh -c", "docker compose logs migrate"]),
}
s = s[:a] + 'ALL = "*"\nSHOTS = ' + repr(shots) + "\n\n" + s[b:]
(HERE / "term_shots.py").write_text(s.replace("ЛР 53", "Лекция 33"), encoding="utf-8")
