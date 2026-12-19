#!/bin/bash
# Лекция 33: диагностические команды из лекции на стенде 0.8 (только чтение)
cd /opt/cloud-application/deploy || exit 1
mask() { sed -E 's/(172|10|192)\.[0-9]+\.[0-9]+\.[0-9]+/<адрес>/g'; }
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1 | mask; }
r 'docker compose ps -a --format "table {{.Service}}\t{{.Status}}"'
r 'curl -s -i --max-time 5 http://127.0.0.1:8080/health'
r 'curl -s -i --max-time 5 http://127.0.0.1:8080/status/dependencies'
r 'docker compose logs --since 15m --tail 100 -t app db notification | grep -vc "GET /status HTTP"'
r 'docker compose exec -T app python -c "import socket; print(socket.gethostbyname(\"db\"))"'
r 'docker compose exec -T app python -c "import socket; socket.create_connection((\"db\",5432),3).close(); print(\"TCP OK\")"'
r 'docker compose exec -T app python -c "import socket; socket.create_connection((\"db\",5433),3).close(); print(\"TCP OK\")"'
r 'docker compose exec -T db pg_isready'
r 'docker compose exec -T app alembic current'
r 'docker compose exec -T db sh -c '"'"'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "\dt"'"'"''
r 'docker compose logs migrate | tail -4'
