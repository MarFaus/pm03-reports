#!/bin/bash
# ЛР 53, задания 1-2: проверка стенда, каталог хранилища, первый сбор
cd /opt/cloud-application/deploy || exit 1
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1; }
install -m 644 /mnt/d/Проекты/PM03/cloud-application/deploy/collect53.py collect53.py && sed -i 's/\r$//' collect53.py
r 'sudo docker compose config --services'
r 'sudo docker compose ps -a --format "table {{.Service}}\t{{.Status}}"'
r 'python3 --version'
r 'sudo -v && echo "sudo: ok"; whoami'
r 'umask 077; mkdir -p "$HOME/.cloudapp-lab53"; chmod 700 "$HOME/.cloudapp-lab53"; ls -ld "$HOME/.cloudapp-lab53"'
r 'ls -l collect53.py; sha256sum collect53.py | cut -c1-16'
r 'python3 collect53.py app db'
