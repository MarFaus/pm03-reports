#!/bin/bash
# Лекция 31: пример JSON-записи (задание 2) и просмотр журналов стенда (задание 3), только чтение
cd /opt/cloud-application/deploy || exit 1
mask() { sed -E 's/(172|10|192)\.[0-9]+\.[0-9]+\.[0-9]+(:[0-9]+)?/<адрес>/g'; }
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1 | mask; }
cat > /tmp/l31_example.py <<'PY'
import json
from datetime import datetime, timezone

record = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "level": "WARNING",
    "service": "app",
    "event": "upstream_timeout",
    "request_id": "r-102",
    "duration_ms": 2030
}
print(json.dumps(record, ensure_ascii=False))
PY
cat > /tmp/l31_r103.py <<'PY'
import json
from datetime import datetime, timezone

record = {
    "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
    "level": "ERROR",
    "service": "app",
    "event": "request_completed",
    "request_id": "r-103",
    "status": 503,
    "duration_ms": 750,
    "message": "Service unavailable",
}
line = json.dumps(record, ensure_ascii=False)
print(line)
parsed = json.loads(line)                       # JSON корректен, если разбор прошёл
print("поля:", ", ".join(parsed))
print("секреты:", [k for k in parsed if any(s in k.lower() for s in ("password", "token", "secret"))])
PY
r 'python3 /tmp/l31_example.py'
r 'python3 /tmp/l31_r103.py'
r 'docker compose ps -a --format "table {{.Service}}\t{{.Status}}"'
r 'docker compose logs --tail 5 app'
r 'docker compose logs --since 10m -t app notification | grep -v "127.0.0.1" | tail -8'
r 'docker compose logs --since 10m app notification | grep -c "127.0.0.1.*GET /status"'
r 'docker compose logs --tail 5 db'
