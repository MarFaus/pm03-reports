#!/usr/bin/env bash
# ЛР 46: исходное состояние стенда и фактический контракт API (только чтение).
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1; }
export CA=/etc/cloud-application/pki/ca/ca.crt
export VM_IP=$(ip -4 -o addr show eth0 | awk '{print $4}' | cut -d/ -f1)
cd /opt/cloud-application/deploy
echo "########## Исходное состояние"
r 'sudo docker compose ps --format "table {{.Service}}\t{{.Image}}\t{{.Status}}"'
r 'systemctl is-active nginx'
echo "########## Контракт API по openapi.json"
r 'curl -s --cacert $CA --resolve cloudapp.test:443:$VM_IP https://cloudapp.test/openapi.json -o /tmp/lr46_openapi.json && python3 -c "
import json; d=json.load(open(\"/tmp/lr46_openapi.json\"))
print(\"title:\", d[\"info\"][\"title\"], \"version:\", d[\"info\"][\"version\"])
for path, ops in d[\"paths\"].items():
    for m, op in ops.items():
        print(m.upper().ljust(7), path.ljust(30), \"codes:\", \",\".join(op[\"responses\"]))
print(\"securitySchemes:\", d.get(\"components\", {}).get(\"securitySchemes\"))
"'
r 'python3 -c "
import json; d=json.load(open(\"/tmp/lr46_openapi.json\"))
s=d[\"components\"][\"schemas\"]
print(\"Body_upload_object_objects_post.required:\", s[\"Body_upload_object_objects_post\"][\"required\"])
print(\"StoredObjectResponse fields:\", list(s[\"StoredObjectResponse\"][\"properties\"]))
print(\"object_id:\", d[\"paths\"][\"/objects/{object_id}\"][\"get\"][\"parameters\"][0][\"schema\"])
"'
echo "########## Ограничения размера загрузки"
r 'sudo docker compose exec -T app python -c "from app.config import settings; print(\"max_upload_size =\", settings.max_upload_size)"'
r 'sudo nginx -T 2>/dev/null | grep -c client_max_body_size'
echo "########## Учебные данные"
r 'sudo docker compose exec -T db psql -U postgres -d cloud_application -c "SELECT count(*), max(id) FROM stored_objects;"'
