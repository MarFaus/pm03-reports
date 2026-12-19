#!/bin/bash
# ЛР 52, задание 1: сервисы, состояние, последние записи (только чтение). Адреса клиентов маскируются.
cd /opt/cloud-application/deploy || exit 1
M='s/(172|10|192)\.[0-9]+\.[0-9]+\.[0-9]+(:[0-9]+)?/<адрес>/g'
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1; }
r 'sudo docker compose config --services'
r 'sudo docker compose ps -a --format "table {{.Service}}\t{{.Status}}"'
r 'date -u +%Y-%m-%dT%H:%M:%SZ'
r "sudo docker compose logs --tail 30 -t app | sed -E '$M'"
r 'sudo docker compose logs --tail 20 -t db'
r 'sudo docker compose logs --tail 6 -t notification'
r 'sudo nginx -T 2>/dev/null | grep -E "^\s*(access_log|error_log|log_format)" | sort -u'
