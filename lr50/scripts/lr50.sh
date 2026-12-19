#!/bin/bash
# ЛР 50: журналы за интервал P10 (ЛР 49) и проверка конфигурации. Только чтение.
cd /opt/cloud-application/deploy || exit 1
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1; }
S="2026-12-17T16:45:50+05:00"; U="2026-12-17T16:46:52+05:00"
r "sudo docker compose logs --no-log-prefix --since $S --until $U app | wc -l"
r "sudo docker compose logs --no-log-prefix --since $S --until $U app | grep -c '\"GET /status HTTP/1.0\" 200'"
r "sudo docker compose logs --no-log-prefix --since $S --until $U app | grep -oE '\" [0-9]{3} ' | sort | uniq -c"
r "sudo docker compose logs --no-log-prefix --since $S --until $U app | grep -c '127.0.0.1'"
r "sudo docker compose logs --no-log-prefix --since $S --until $U app | grep -viE 'GET /status|GET /objects' | head -5"
r "sudo docker compose logs --no-log-prefix --since $S --until $U app | grep 'GET /status' | sed -E 's/[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+:[0-9]+/<клиент>/' | head -3"
r "sudo docker compose logs --no-log-prefix --since $S --until $U notification | wc -l"
r "sudo docker compose logs --no-log-prefix --since $S --until $U db | wc -l"
r "sudo docker inspect cloudapp-lr38-app-1 --format 'NanoCpus={{.HostConfig.NanoCpus}} Memory={{.HostConfig.Memory}}'"
r "sudo docker inspect cloudapp-lr38-app-1 --format '{{json .Config.Healthcheck}}'"
r "sudo nginx -T 2>/dev/null | grep -nE 'proxy_pass|proxy_http_version|keepalive|upstream'"
