#!/bin/bash
# Паспорт сервера для ЛР 49 (только чтение)
cd /opt/cloud-application/deploy || exit 1
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1; }
r 'date "+%Y-%m-%d %H:%M:%S %Z"; hostname -I | cut -d" " -f1'
r 'lscpu | grep -E "^(Model name|CPU\(s\)):"; free -h | head -2'
r 'sudo docker compose ps --format "table {{.Service}}\t{{.Image}}\t{{.Status}}"'
r 'sudo docker image inspect cloud-application:0.8 --format "{{.Id}} {{.Created}}" | cut -c1-19,72-'
r 'sudo nginx -T 2>/dev/null | grep -cE "limit_req|limit_conn"'
r 'sudo docker compose exec -T app sh -c "ps -o args= 1 2>/dev/null || cat /proc/1/cmdline | tr \"\\0\" \" \""'
