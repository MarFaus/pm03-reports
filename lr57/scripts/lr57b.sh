#!/bin/bash
# ЛР 57, этап B: восстановление стенда после снятия доказательств (по сути задача ЛР 58)
cd /opt/cloud-application/deploy || exit 1
IP=$(ip -4 -o addr show eth0 | awk '{print $4}' | cut -d/ -f1)
dc() { docker compose -p cloudapp-lr38 -f compose.yaml "$@"; }
echo "\$ dc start app"; dc start app 2>&1 | tail -1
for i in $(seq 1 20); do c=$(curl -s --cacert /etc/cloud-application/pki/ca/ca.crt --resolve cloudapp.test:443:$IP --max-time 5 -o /dev/null -w "%{http_code}" https://cloudapp.test/status); [ "$c" = 200 ] && break; sleep 2; done
echo "$(date -u +%H:%M:%S) GET /status -> $c"
echo; echo "\$ dc ps -a"; dc ps -a --format "table {{.Service}}\t{{.Status}}"
sleep 45
echo; echo "\$ tail -4 /var/log/receiver56.log"; tail -4 /var/log/receiver56.log
echo "lab_api_probe_success: $(python3 /opt/monitor54-56/promq.py lab_api_probe_success)"
echo "отказ начат: $(cat /tmp/lr57_t0) UTC"
