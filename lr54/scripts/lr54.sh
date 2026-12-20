#!/bin/bash
# ЛР 54: exporter, Prometheus, три замера
cd /opt/monitor54-56 || exit 1
IP=$(ip -4 -o addr show eth0 | awk '{print $4}' | cut -d/ -f1)
CA=/etc/cloud-application/pki/ca/ca.crt
m() { docker compose -p cloudapp-mon "$@"; }
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1 | sed -E "s/$IP/<IP VM>/g"; }
export -f m
r 'm config --quiet && echo "config OK"'
r 'grep -E "_IMAGE=" .env; ls -l .env'
echo; echo '$ python3 exporter.py --url https://cloudapp.test/status --ca /etc/cloud-application/pki/ca/ca.crt &   # через run_exporter.py: cloudapp.test -> IP VM, без правки hosts'
pgrep -f run_exporter.py >/dev/null || setsid nohup python3 run_exporter.py "$IP" --url https://cloudapp.test/status --ca $CA > /var/log/exporter54.log 2>&1 < /dev/null &
sleep 2; pgrep -af run_exporter.py | sed -E "s/$IP/<IP VM>/g; s/^[0-9]+ /pid /"
r 'curl -s --max-time 5 http://127.0.0.1:9108/system'
r 'curl -s --max-time 5 http://127.0.0.1:9108/application'
r 'm up -d --no-build --pull never prometheus'
sleep 3
r 'm ps -a --format "table {{.Service}}\t{{.Image}}\t{{.Status}}"'
r 'm logs --tail 5 prometheus | cut -c1-160'
echo; echo '# ожидание накопления данных 75 с'; sleep 75
cp /mnt/d/Проекты/PM03/lr54/scripts/promq.py . && sed -i "s/\r$//" promq.py
q() { python3 promq.py "$1"; }
r 'curl -s http://127.0.0.1:9090/api/v1/targets | python3 -c "import sys,json; [print(t[\"labels\"][\"job\"], t[\"scrapeUrl\"], t[\"health\"], t[\"lastScrapeDuration\"]) for t in json.load(sys.stdin)[\"data\"][\"activeTargets\"]]"'
for i in 1 2 3; do
  echo; echo "\$ # замер $i, $(date -u +%H:%M:%S) UTC"
  echo "CPU %:    $(q '100 * (1 - rate(lab_cpu_idle_ticks_total[1m]) / rate(lab_cpu_total_ticks_total[1m]))')"
  echo "RAM %:    $(q '100 * lab_memory_used_ratio')"
  echo "Диск %:   $(q '100 * lab_disk_used_ratio')"
  echo "API 0/1:  $(q 'lab_api_probe_success')"
  echo "HTTP:     $(q 'lab_api_http_status')"
  echo "Проба мс: $(q '1000 * lab_api_probe_duration_seconds')"
  echo "up:       $(q 'up')"
  [ $i -lt 3 ] && sleep 20
done
