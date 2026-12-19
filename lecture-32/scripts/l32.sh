#!/bin/bash
# Лекция 32, задание 3: разовая проверка ресурсов (только чтение)
cd /opt/cloud-application/deploy || exit 1
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1; }
r 'free -h'
r 'df -h / /var/lib/docker | uniq'
r 'docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}\t{{.NetIO}}"'
r 'docker compose ps --format "table {{.Service}}\t{{.Status}}\t{{.Ports}}"'
r 'curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8080/metrics'
