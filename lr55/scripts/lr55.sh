#!/bin/bash
# ЛР 55: Grafana, источник данных, dashboard, сверка с Prometheus
cd /opt/monitor54-56 || exit 1
IP=$(ip -4 -o addr show eth0 | awk '{print $4}' | cut -d/ -f1)
m() { docker compose -p cloudapp-mon "$@"; }
export -f m
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1 | sed -E "s/$IP/<IP VM>/g"; }
cp /mnt/d/Проекты/PM03/lr55/scripts/dash55.py . && sed -i 's/\r$//' dash55.py
pgrep -f run_exporter.py >/dev/null || setsid nohup python3 run_exporter.py "$IP" --url https://cloudapp.test/status --ca /etc/cloud-application/pki/ca/ca.crt > /var/log/exporter54.log 2>&1 < /dev/null &
r 'm config --quiet && echo "config OK"'
r 'python3 promq.py up'
r 'm up -d --no-build --pull never grafana'
for i in $(seq 1 30); do curl -s -o /dev/null http://127.0.0.1:3000/api/health && break; sleep 2; done
r 'm ps -a --format "table {{.Service}}\t{{.Image}}\t{{.Status}}"'
r 'm logs --tail 40 grafana | grep -E "HTTP Server Listen|migrations completed" | cut -c1-170'
r 'curl -s http://127.0.0.1:3000/api/health'
r 'python3 dash55.py'
r 'curl -s -o /dev/null -w "без входа /api/dashboards/uid/cloudapp-lab55 -> %{http_code}\n" http://127.0.0.1:3000/api/dashboards/uid/cloudapp-lab55'
cp /tmp/dashboard55.json /mnt/d/Проекты/PM03/lr55/logs/dashboard55.json
echo; echo '# наблюдение 60 с'; sleep 60
echo; echo "\$ # сверка, $(date -u +%H:%M:%S) UTC"
echo "CPU %:    $(python3 promq.py '100*(1-rate(lab_cpu_idle_ticks_total[1m])/rate(lab_cpu_total_ticks_total[1m]))')"
echo "RAM %:    $(python3 promq.py '100*lab_memory_used_ratio')"
echo "Диск %:   $(python3 promq.py '100*lab_disk_used_ratio')"
echo "API 0/1:  $(python3 promq.py 'lab_api_probe_success')"
echo "Проба мс: $(python3 promq.py '1000*lab_api_probe_duration_seconds')"
r 'curl -s --cacert /etc/cloud-application/pki/ca/ca.crt --resolve cloudapp.test:443:'$IP' --max-time 5 -o /dev/null -w "GET /status -> %{http_code}, %{time_total} с\n" https://cloudapp.test/status'
