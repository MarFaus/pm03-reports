#!/bin/bash
# ЛР 51, SEC-06а: просмотр сетевой конфигурации на сервере (только чтение)
cd /opt/cloud-application/deploy || exit 1
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1; }
r 'sudo docker compose ps'
r 'sudo ufw status verbose'
r 'sudo ss -tlnp | awk "NR==1 || /:(80|443|8080|8000|5432|9000) /" | sed -E "s/users:.*//"'
r 'sudo docker inspect cloudapp-lr38-db-1 --format "db PortBindings={{json .HostConfig.PortBindings}}"'
r 'sudo docker inspect cloudapp-lr38-app-1 --format "app PortBindings={{json .HostConfig.PortBindings}}"'
r 'sudo nft list chain ip filter DOCKER-USER 2>/dev/null | grep -E "jump|CLOUDAPP" ; sudo nft list chain ip filter CLOUDAPP-LR40 2>/dev/null | grep -vE "^\s*$"'
r 'ls -l /opt/cloud-application/secrets/ 2>/dev/null | awk "{print \$1, \$3, \$4, \$NF}"; stat -c "%a %U %n" /etc/cloud-application-container/db/postgres_password'
