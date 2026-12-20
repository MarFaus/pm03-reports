#!/bin/bash
# ЛР 56, этап A: приёмник, Alertmanager, правила, остановка exporter до firing
cd /opt/monitor54-56 || exit 1
IP=$(ip -4 -o addr show eth0 | awk '{print $4}' | cut -d/ -f1)
m() { docker compose -p cloudapp-mon "$@"; }
export -f m
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1 | sed -E "s/$IP/<IP VM>/g"; }
pgrep -f run_exporter.py >/dev/null || setsid nohup python3 run_exporter.py "$IP" --url https://cloudapp.test/status --ca /etc/cloud-application/pki/ca/ca.crt > /var/log/exporter54.log 2>&1 < /dev/null &
sleep 1
r 'python3 promq.py up; python3 promq.py lab_api_probe_success'
echo; echo '$ python3 receiver.py   # в отдельном терминале, к строкам добавлено время UTC'
pgrep -f "receiver.py" >/dev/null || setsid nohup bash -c 'python3 -u receiver.py 2>&1 | while read -r l; do echo "$(date -u +%H:%M:%S) $l"; done > /var/log/receiver56.log' < /dev/null > /dev/null 2>&1 &
sleep 1; pgrep -af "python3 -u receiver.py" | grep -v bash | sed 's/^[0-9]* /pid /'
r 'cp -n rules.yml rules-before56.yml; cp rules-lab56.yml rules.yml; cat rules.yml'
r 'm up -d --no-build --pull never alertmanager'
r 'm exec -T prometheus promtool check rules /etc/prometheus/rules.yml && m restart prometheus'
sleep 8
r 'm ps -a --format "table {{.Service}}\t{{.Image}}\t{{.Status}}"'
r 'curl -s http://127.0.0.1:9093/-/ready; echo; curl -s http://127.0.0.1:9090/api/v1/rules | python3 -c "import sys,json; [print(x[\"name\"], x[\"health\"], x[\"state\"]) for g in json.load(sys.stdin)[\"data\"][\"groups\"] for x in g[\"rules\"]]"'
sleep 20
echo; echo "\$ kill <pid exporter>   # аналог Ctrl+C в терминале exporter"
T0=$(date -u +%H:%M:%S); pkill -INT -f run_exporter.py; sleep 1; pgrep -f run_exporter.py || echo "exporter остановлен в $T0 UTC"
echo "$T0" > /tmp/lr56_t0
st() { curl -s http://127.0.0.1:9090/api/v1/alerts | python3 -c "import sys,json; a=json.load(sys.stdin)['data']['alerts']; print(' '.join(sorted(set(x['labels']['alertname']+':'+x['state'] for x in a))) or 'нет активных')"; }
P=""; for i in $(seq 1 40); do
  s=$(st)
  if [ "$s" != "$P" ]; then echo "$(date -u +%H:%M:%S) Prometheus alerts: $s | up: $(python3 promq.py up)"; P="$s"; fi
  grep -q firing /var/log/receiver56.log && break
  sleep 5
done
r 'cat /var/log/receiver56.log'
r 'curl -s http://127.0.0.1:9093/api/v2/alerts | python3 -c "import sys,json; [print(a[\"labels\"][\"alertname\"], a[\"labels\"][\"job\"], a[\"status\"][\"state\"], a[\"startsAt\"][11:19]) for a in json.load(sys.stdin)]"'
