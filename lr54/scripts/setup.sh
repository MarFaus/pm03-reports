#!/bin/bash
# ЛР 54: развёртывание комплекта monitor54-56 в /opt/monitor54-56 (пароль Grafana генерируется здесь и не выводится)
set -e
D=/opt/monitor54-56
mkdir -p $D && cd $D
cp -n /mnt/d/Проекты/PM03/monitor-src/monitor54-56/{compose.yaml,prometheus.yml,alertmanager.yml,rules.yml,rules-lab56.yml,exporter.py,receiver.py,README.txt,.env.example} .
cp /mnt/d/Проекты/PM03/lr54/scripts/run_exporter.py .
sed -i 's/\r$//' *.py *.yml *.yaml .env.example
umask 077
if [ ! -f .env ]; then
  cp .env.example .env; chmod 600 .env
  sed -i "s#prom/prometheus:REPLACE_WITH_APPROVED_TAG#prom/prometheus:v2.55.1#; s#grafana/grafana:REPLACE_WITH_APPROVED_TAG#grafana/grafana:11.3.0#; s#prom/alertmanager:REPLACE_WITH_APPROVED_TAG#prom/alertmanager:v0.27.0#" .env
  sed -i "s#^GRAF_PASSWORD=.*#GRAF_PASSWORD=$(openssl rand -hex 16)#" .env
fi
grep -E "_IMAGE=" .env
ls -l .env
docker compose -p cloudapp-mon pull -q 2>&1 | tail -3
docker image ls --format "{{.Repository}}:{{.Tag}} {{.ID}}" | grep -E "prometheus|grafana|alertmanager"
