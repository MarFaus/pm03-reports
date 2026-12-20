#!/bin/bash
# ЛР 56, этап B: возобновление exporter до resolved
cd /opt/monitor54-56 || exit 1
IP=$(ip -4 -o addr show eth0 | awk '{print $4}' | cut -d/ -f1)
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1 | sed -E "s/$IP/<IP VM>/g"; }
echo; echo '$ python3 exporter.py --url https://cloudapp.test/status --ca /etc/cloud-application/pki/ca/ca.crt &'
T1=$(date -u +%H:%M:%S); setsid nohup python3 run_exporter.py "$IP" --url https://cloudapp.test/status --ca /etc/cloud-application/pki/ca/ca.crt > /var/log/exporter54.log 2>&1 < /dev/null &
echo "exporter запущен в $T1 UTC"
for i in $(seq 1 40); do grep -q resolved /var/log/receiver56.log && break; sleep 5; done
echo "$(date -u +%H:%M:%S) up: $(python3 promq.py up); lab_api_probe_success: $(python3 promq.py lab_api_probe_success)"
r 'cat /var/log/receiver56.log'
r 'curl -s http://127.0.0.1:9090/api/v1/alerts | python3 -c "import sys,json; print(len(json.load(sys.stdin)[\"data\"][\"alerts\"]), \"активных правил\")"'
echo; echo "остановка exporter: $(cat /tmp/lr56_t0), возобновление: $T1"
