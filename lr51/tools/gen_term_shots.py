"""Создаёт lr51/tools/term_shots.py из рендерера ЛР 49 с набором снимков ЛР 51."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
src = HERE.parents[1] / "lr49/tools/term_shots.py"
s = src.read_text(encoding="utf-8")
a = s.index('ALL = "*"'); b = s.index('PROGRESS =')


def cmds(log):
    t = (HERE.parent / "logs" / log).read_text(encoding="utf-8-sig")
    return [ln[4:] for ln in t.splitlines() if ln.startswith("PS> ")]


api, tests = cmds("win_api.log"), cmds("win_tests.log")
pick = lambda lst, idx: [lst[i] for i in idx]
shots = {
    "w01-sec01": ("win_api.log", pick(api, [0, 1, 2, 3, 4, 5, 6])),
    "w02-sec04": ("win_api.log", pick(api, [7, 8, 9, 10, 11, 12])),
    "w03-sec05": ("win_api.log", pick(api, [13, 15, 16, 17])),
    "w04-ports": ("win_api.log", pick(api, [18])),
    "t01-compose": ("lr51_net.log", ["sudo docker compose ps", "sudo docker inspect cloudapp-lr38-db-1", "sudo docker inspect cloudapp-lr38-app-1"]),
    "t02-ufw": ("lr51_net.log", ["sudo ufw status verbose", "sudo ss -tlnp"]),
    "w05-git": ("win_git.log", "*"),
    "w06-tests": ("win_tests.log", pick(tests, [0, 2])),
    "g01-git": ("git_lr51.log", ["git add", "git diff --cached | grep", "git commit", "git push"]),
}
new = 'ALL = "*"\nSHOTS = ' + repr(shots) + "\n\n"
s = s[:a] + new + s[b:]
s = s.replace("ЛР 49", "ЛР 51").replace("read_text(encoding=\"utf-8\")", "read_text(encoding=\"utf-8-sig\")")
(HERE / "term_shots.py").write_text(s, encoding="utf-8")
print("ok")
