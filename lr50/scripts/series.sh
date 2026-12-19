#!/bin/bash
# Серия снимков docker stats: $1 — метка, $2 — число снимков. Каждый снимок занимает ~2 с.
cd /opt/cloud-application/deploy || exit 1
echo "\$ for i in \$(seq $2); do date +%T; sudo docker stats --no-stream --format '{{.Name}} {{.CPUPerc}} {{.MemUsage}}'; done   # $1"
for i in $(seq "$2"); do
  echo "$(date +%T)"
  docker stats --no-stream --format '{{.Name}} {{.CPUPerc}} {{.MemUsage}}' | sed 's/cloudapp-lr38-//; s/-1 / /' | sort
done
