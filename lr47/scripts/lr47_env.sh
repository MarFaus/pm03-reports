#!/bin/bash
# ЛР 47, задание 1: состояние стенда (только чтение)
cd /opt/cloud-application/deploy || exit 1
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1 | sed -E 's/(172|10|192)\.[0-9]+\.[0-9]+\.[0-9]+(\/[0-9]+)?/<адрес>/g'; }
r 'sudo docker compose ps --format "table {{.Service}}\t{{.Status}}"'
r 'systemctl is-active nginx'
r 'sudo ufw status'
