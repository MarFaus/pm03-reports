#!/bin/bash
# Лекция 30, задание 5: только просмотр, конфигурация не меняется
cd /opt/cloud-application/deploy || exit 1
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1 | sed -E 's/(172|10|192)\.[0-9]+\.[0-9]+\.[0-9]+/<адрес>/g'; }
r 'ss -lnt'
r 'docker compose ps --format "table {{.Service}}\t{{.Status}}\t{{.Ports}}"'
r 'docker compose port app 8000'
r 'docker compose port db 5432 || echo "db:5432 не опубликован"'
r 'grep -nE "^ *(file|secrets):|_FILE" compose.yaml'
r 'stat -c "%A %U %n" /etc/cloud-application-container/db/postgres_password'
r 'git -C /opt/cloud-application check-ignore -v deploy/.env deploy/secrets/x 2>/dev/null || echo "в /opt нет git (копия без репозитория)"'
