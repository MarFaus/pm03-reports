"""Создаёт lecture-30/tools/term_shots.py из рендерера ЛР 53."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE.parents[1] / "lr53/tools/term_shots.py").read_text(encoding="utf-8")
a = s.index('ALL = "*"'); b = s.index('PROGRESS =')
shots = {
    "t01-config": ("l30_config.log", ["ss -lnt", "docker compose ps", "docker compose port app", "docker compose port db", "grep -nE", "stat -c"]),
    "g01-pytest": ("g_l30_pytest.log", "*"),
}
s = s[:a] + 'ALL = "*"\nSHOTS = ' + repr(shots) + "\n\n" + s[b:]
(HERE / "term_shots.py").write_text(s.replace("ЛР 53", "Лекция 30"), encoding="utf-8")
