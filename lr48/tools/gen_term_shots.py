"""Создаёт lr48/tools/term_shots.py из рендерера ЛР 44 с набором снимков прогона ЛР 48."""
from pathlib import Path

src = Path(__file__).resolve().parents[2] / "lr44/tools/term_shots.py"
s = src.read_text(encoding="utf-8")
a = s.index('L = "lr44_gaps.log"'); b = s.index('PROGRESS =')
PY = r".\.venv-test\Scripts\python.exe -m pytest "
new = r'''ALL = "*"
PY = r"''' + PY + r'''"
SHOTS = {
    "w01-setup": ("win1_setup.log", ALL),
    "w02-run1": ("win2_runs.log", [PY + "tests/test_lr48_api.py -v"]),
    "w03-run2": ("win2_runs.log", [PY + "tests/test_lr48_api.py -q"]),
    "w04-fail": ("win2_runs.log", [r'Select-String -Path tests\test_lr48_api.py -Pattern "== 201"', PY + "tests/test_lr48_api.py::test_tc001_status -v"]),
    "w05-final": ("win2_runs.log", [r'Select-String -Path tests\test_lr48_api.py -Pattern "== 201" | Measure-Object | Select-Object Count', PY + "tests/test_lr48_api.py -v -rA"]),
    "w06-def001": ("win4_def001.log", ALL),
    "w07-self": ("win3_self.log", ALL),
    "g01-git": ("git_lr48.log", ["git add", "git diff --cached | grep", "git commit", "git push"]),
}

'''
s = s[:a] + new + s[b:]
s = s.replace('if ln.startswith("##########")', 'if ln.startswith("# ") or ln.startswith("##########")')
s = s.replace("ЛР 44", "ЛР 48")
Path(__file__).with_name("term_shots.py").write_text(s, encoding="utf-8")
print("ok")
