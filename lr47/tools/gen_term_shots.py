"""Создаёт lr47/tools/term_shots.py из рендерера ЛР 53. Блоки выбираются по подстрокам команд."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOGS = HERE.parent / "logs"

def cmds(log, *subs, skip=()):
    lines = (LOGS / log).read_text(encoding="utf-8-sig").splitlines()
    pr = "PS> " if log.startswith("w") else "$ "
    allc = [l[len(pr):] for l in lines if l.startswith(pr)]
    res = []
    for i, c in enumerate(allc):
        if any(s in c for s in subs) and not any(k in c for k in skip):
            res.append((c, allc[:i + 1].count(c)))
    return res

s = (HERE.parents[1] / "lr53/tools/term_shots.py").read_text(encoding="utf-8")
a = s.index('ALL = "*"'); b = s.index('PROGRESS =')
shots = {
    "t01-env": ("lr47_env.log", "*"),
    "w01-prep": ("w_prep.log", "*"),
    "w02-access": ("w_pos.log", cmds("w_pos.log", '"$u/status"', "/docs", "openapi.json", skip=("-F",))),
    "t02-tls": ("lr47_tls.log", "*"),
    "w03-create": ("w_pos.log", cmds("w_pos.log", "cnt", "-F")),
    "w04-read": ("w_neg.log", cmds("w_neg.log", "/objects/1\"", "/download", "999999")[:4]),
    "w05-invalid": ("w_neg.log", cmds("w_neg.log", "cnt", "document=", "-X POST", "/abc", "1100000")[:6]),
    "w06-auth": ("w_neg.log", cmds("w_neg.log", "/auth/me")),
    "w07-delete": ("w_neg.log", cmds("w_neg.log", "-X DELETE", "GET после", "\"$u/status\"") + [("cnt", 3)]),
    "g01-git": ("git_lr47.log", "*"),
}
s = s[:a] + 'ALL = "*"\nSHOTS = ' + repr(shots) + "\n\n" + s[b:]
(HERE / "term_shots.py").write_text(s.replace("ЛР 53", "ЛР 47"), encoding="utf-8")
for k, v in shots.items():
    print(k, v[1] if v[1] == "*" else len(v[1]))
