#!/bin/bash
# Снимок ресурсов контейнеров во время прогона ЛР 49 (выполняется на сервере, каталог deploy)
cd /opt/cloud-application/deploy || exit 1
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1; }
echo "# снимок $1, $(date '+%H:%M:%S')"
r 'sudo docker compose ps --format "table {{.Service}}\t{{.Status}}"'
r 'sudo docker stats --no-stream'
