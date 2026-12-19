#!/bin/bash
# Лекция 35: фиксация исходного состояния перед обновлением app (только чтение, обновление не выполняется)
cd /opt/cloud-application/deploy || exit 1
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1; }
r 'docker compose ps -a --format "table {{.Service}}\t{{.Image}}\t{{.Status}}"'
r 'docker compose images app'
r 'docker image ls cloud-application --format "table {{.Repository}}:{{.Tag}}\t{{.ID}}\t{{.CreatedSince}}"'
r 'docker image inspect cloud-application:0.8 --format "{{.Id}}"'
r 'docker inspect cloudapp-lr38-app-1 --format "{{.Image}}"'
r 'docker compose config --quiet && echo "config OK"'
r 'docker compose config --images'
r 'grep -n "image:" compose.yaml'
r 'docker compose exec -T app alembic current 2>&1 | tail -1'
r 'curl -s --max-time 5 http://127.0.0.1:8080/status/dependencies'
