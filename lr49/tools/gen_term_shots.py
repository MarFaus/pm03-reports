"""Создаёт lr49/tools/term_shots.py из рендерера ЛР 44 с набором снимков прогона ЛР 49."""
from pathlib import Path

src = Path(__file__).resolve().parents[2] / "lr44/tools/term_shots.py"
s = src.read_text(encoding="utf-8")
a = s.index('L = "lr44_gaps.log"'); b = s.index('PROGRESS =')
new = r'''ALL = "*"
LC = "& $locust @cfg"
SHOTS = {
    "t01-passport": ("lr49_passport.log", ALL),
    "w01-setup": ("win1_setup.log", ALL),
    "w02-P0": ("win2_P0.log", [(LC, 1, 14)]),
    "w03-P1": ("win4_P1.log", [(LC, 1, 14)]),
    "w04-P5": ("win6_P5.log", [(LC, 1, 14)]),
    "w05-P10": ("win8_P10.log", [(LC, 1, 14)]),
    "t02-stats": ("lr49_stats_P5.log", ["sudo docker stats --no-stream"]),
    "t03-stats": ("lr49_stats_P10.log", ALL),
    "w06-check": ("wind_check_final.log", ALL),
    "t04-metrics": ("lr49_metrics.log", ALL),
    "w07-P5b": ("wina_P5b.log", [(LC, 1, 14)]),
    "w08-O5": ("winc_O5.log", [(LC, 1, 14)]),
    "g01-git": ("git_lr49.log", ["git add", "git diff --cached | grep", "git commit", "git push"]),
}

'''
s = s[:a] + new + s[b:]
s = s.replace('if ln.startswith("##########")', 'if ln.startswith("# ") or ln.startswith("##########")')
s = s.replace("        raw = raw.expandtabs(8)\n",
              "        raw = raw.expandtabs(8)\n"
              "        raw = re.sub(r' {60,}', lambda m: ' ' * (len(m.group()) - 56), raw)\n"
              "        raw = re.sub(r'-{70,}', lambda m: '-' * (len(m.group()) - 56), raw)\n")
assert "len(m.group()) - 56" in s
s = s.replace("ЛР 44", "ЛР 49")
Path(__file__).with_name("term_shots.py").write_text(s, encoding="utf-8")
print("ok")
