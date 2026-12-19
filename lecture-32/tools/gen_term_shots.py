from pathlib import Path
HERE = Path(__file__).resolve().parent
s = (HERE.parents[1] / "lr53/tools/term_shots.py").read_text(encoding="utf-8")
a = s.index('ALL = "*"'); b = s.index('PROGRESS =')
shots = {"t01-resources": ("l32.log", "*"), "g01-demo": ("g_demo.log", "*")}
s = s[:a] + 'ALL = "*"\nSHOTS = ' + repr(shots) + "\n\n" + s[b:]
(HERE / "term_shots.py").write_text(s.replace("ЛР 53", "Лекция 32"), encoding="utf-8")
