#!/bin/bash
# ЛР 53: поиск наших запросов /auth/me (404) и записей FATAL в общей базе (только чтение)
echo '$ python3 - <<'"'"'PY'"'"'   # 404 и FATAL, mode=ro'
python3 - <<'PY'
import sqlite3
from pathlib import Path
path = Path.home() / ".cloudapp-lab53/events.sqlite3"
with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as con:
    for query in ["SELECT ts, service, level, status FROM events WHERE status='404' ORDER BY ts",
                  "SELECT ts, service, level FROM events WHERE level='FATAL' ORDER BY ts",
                  "SELECT service, event, level, COUNT(*) FROM events GROUP BY service, event, level"]:
        print(query)
        for row in con.execute(query):
            print(*row)
PY
