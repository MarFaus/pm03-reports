#!/bin/bash
# ЛР 53, задание 3: три сбора через 15 с, хранение, выборки из отдельного процесса в режиме чтения
cd /opt/cloud-application/deploy || exit 1
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1; }
r 'for i in 1 2 3; do date -u +%T; python3 collect53.py app db; sleep 15; done'
r 'ls -l "$HOME/.cloudapp-lab53/events.sqlite3"'
echo; echo '$ python3 - <<'"'"'PY'"'"'   # выборки в режиме mode=ro'
python3 - <<'PY'
import sqlite3
from pathlib import Path
path = Path.home() / ".cloudapp-lab53/events.sqlite3"
with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as con:
    queries = [
        "SELECT service, COUNT(*) FROM events GROUP BY service",
        "SELECT level, COUNT(*) FROM events GROUP BY level",
        "SELECT ts, service, status FROM events "
        "WHERE event='http' ORDER BY ts DESC LIMIT 5",
        "SELECT service, level, COUNT(*) FROM events "
        "WHERE level IN ('WARNING','WARN','ERROR','CRITICAL','FATAL','PANIC') "
        "GROUP BY service, level",
        "SELECT status, COUNT(*) FROM events WHERE event='http' GROUP BY status",
    ]
    for query in queries:
        print(query)
        for row in con.execute(query):
            print(*row)
    try:
        con.execute("DELETE FROM events")
    except sqlite3.OperationalError as e:
        print("запись в режиме ro:", e)
PY
