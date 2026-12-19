#!/bin/bash
# ЛР 52, задание 2: фильтрация за последние 10 минут (только чтение). Адреса клиентов маскируются.
cd /opt/cloud-application/deploy || exit 1
M='s/(172|10|192)\.[0-9]+\.[0-9]+\.[0-9]+(:[0-9]+)?/<адрес>/g'
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1; }
r 'date -u +%Y-%m-%dT%H:%M:%SZ'
r 'sudo docker compose logs --since 10m -t app | wc -l'
r 'sudo docker compose logs --since 10m -t app | grep -c "127.0.0.1"'
r "sudo docker compose logs --since 10m -t app 2>&1 | grep -E '(/status|/auth/me)' | grep -v 127.0.0.1 | sed -E '$M'"
r 'sudo docker compose logs --since 10m -t app 2>&1 | grep -Ei "warning|error|critical|timeout" || echo "совпадений нет"'
r 'sudo docker compose logs --since 10m -t notification db 2>&1 | grep -Ei "warning|error|fatal|critical|timeout" || echo "совпадений нет"'
r "sudo tail -n 400 /var/log/nginx/cloudapp.access.log | grep -E '\"GET /(status|auth/me) ' | tail -4 | sed -E '$M'"
r "sudo tail -n 400 /var/log/nginx/cloudapp.access.log | grep -E '\"GET /(status|auth/me) ' | awk '{print \$9}' | sort | uniq -c"
r 'sudo docker compose logs --since 168h -t db 2>&1 | grep -Ei "error|fatal|warning|panic" | cut -c1-160 | tail -8 || echo "совпадений нет"'
r 'sudo docker compose logs --since 168h -t db 2>&1 | grep -Eio "(ERROR|FATAL|WARNING|PANIC):" | sort | uniq -c'
