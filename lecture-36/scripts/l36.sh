#!/bin/bash
# Лекция 36: сведения для паспорта стенда (только чтение)
cd /opt/cloud-application/deploy || exit 1
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1; }
r 'git -C /mnt/d/Проекты/PM03/cloud-application rev-parse --short HEAD 2>/dev/null || echo "в /opt нет git, коммит смотреть в репозитории"'
r 'docker compose images app'
r 'docker compose exec -T app alembic current 2>&1 | tail -1'
r 'docker compose ps -a --format "table {{.Service}}\t{{.Status}}\t{{.Ports}}"'
r 'docker compose config --volumes'
r 'curl -s -o /dev/null -w "/status %{http_code}\n" --max-time 5 http://127.0.0.1:8080/status; curl -s -o /dev/null -w "/docs %{http_code}\n" --max-time 5 http://127.0.0.1:8080/docs; curl -s -o /dev/null -w "/objects %{http_code}\n" --max-time 5 http://127.0.0.1:8080/objects'
r 'systemctl is-active nginx cloud-application'
