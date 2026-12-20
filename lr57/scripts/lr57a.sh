#!/bin/bash
# ЛР 57, этап A: исходная проверка, учебный отказ (stop app), диагностика
cd /opt/cloud-application/deploy || exit 1
IP=$(ip -4 -o addr show eth0 | awk '{print $4}' | cut -d/ -f1)
P=cloudapp-lr38; F=compose.yaml
dc() { docker compose -p "$P" -f "$F" "$@"; }
export -f dc; export P F
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1 | sed -E "s/$IP/<IP VM>/g; "; }
st() { curl -s --cacert /etc/cloud-application/pki/ca/ca.crt --resolve cloudapp.test:443:$IP --max-time 5 -o /dev/null -w "GET https://cloudapp.test/status -> %{http_code}, %{time_total} с\n" https://cloudapp.test/status; }
export -f st; export IP
echo "# 1. Исходная проверка"
r 'date -u'
r 'dc config --quiet && echo "config OK"; dc config --services'
r 'dc ps -a --format "table {{.Service}}\t{{.Status}}"'
r 'st'
r 'curl -s --cacert /etc/cloud-application/pki/ca/ca.crt --resolve cloudapp.test:443:$IP --max-time 5 https://cloudapp.test/objects | head -c 300; echo'
r 'python3 /opt/monitor54-56/promq.py lab_api_probe_success'
echo; echo "# 2. Учебный инцидент (роль преподавателя): dc stop app"
T0=$(date -u +%H:%M:%S); dc stop app 2>&1 | tail -1; echo "$T0" > /tmp/lr57_t0
echo "# ожидание 60 с (опросы мониторинга)"; sleep 60
echo; echo "# 3. Локализация"
r 'st'
r 'date -u'
r 'dc ps -a --format "table {{.Service}}\t{{.Status}}"'
r 'dc logs --since 10m --tail 15 -t app | cut -c1-170'
r 'dc logs --since 10m --tail 5 -t db | cut -c1-170'
r 'ID=$(dc ps -aq app); if [ -n "$ID" ]; then docker inspect -f "{{.State.Status}} {{.State.ExitCode}} {{.State.FinishedAt}}" "$ID"; fi'
r 'dc exec -T db pg_isready'
r 'python3 /opt/monitor54-56/promq.py lab_api_probe_success; python3 /opt/monitor54-56/promq.py lab_api_http_status'
r 'curl -s http://127.0.0.1:9090/api/v1/alerts | python3 -c "import sys,json; [print(a[\"labels\"][\"alertname\"], a[\"state\"], a[\"activeAt\"][11:19]) for a in json.load(sys.stdin)[\"data\"][\"alerts\"]]"'
r 'tail -3 /var/log/receiver56.log'
