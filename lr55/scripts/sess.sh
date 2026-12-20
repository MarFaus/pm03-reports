#!/bin/bash
# локальная сессия Grafana для снимков экрана (пароль из .env не печатается)
PW=$(grep '^GRAF_PASSWORD=' /opt/monitor54-56/.env | cut -d= -f2-)
curl -s -c /tmp/g.jar -o /dev/null -H 'Content-Type: application/json' -d "{\"user\":\"admin\",\"password\":\"$PW\"}" http://127.0.0.1:3000/login
awk '$6=="grafana_session"{print $7}' /tmp/g.jar
