#!/usr/bin/env bash
# ЛР 45: проверка целостности резервных копий и контрольное восстановление.
# Запуск (root в WSL): bash lr45.sh > ../logs/lr45.log
r() { echo; echo "\$ $*"; bash -c "$*" 2>&1; }
export S=/mnt/d/Проекты/PM03/lr45/scripts
export REPO=/mnt/d/Проекты/PM03/cloud-application/deploy/scripts
export CA=/etc/cloud-application/pki/ca/ca.crt
export VM_IP=$(ip -4 -o addr show eth0 | awk '{print $4}' | cut -d/ -f1)
cd /opt/cloud-application/deploy
umask 077

echo "########## 2. Исходное состояние"
r 'sudo docker compose ps --format "table {{.Service}}\t{{.Image}}\t{{.Status}}"'
r 'systemctl is-active nginx'
r 'sudo ufw status | head -4'
r 'curl -s --cacert $CA --resolve cloudapp.test:443:$VM_IP -i https://cloudapp.test/status; echo'

echo "########## 2. Параметры PostgreSQL"
export DB_USER=$(sudo docker compose exec -T db printenv POSTGRES_USER)
export DB_NAME=$(sudo docker compose exec -T db sh -c 'printf "%s" "${POSTGRES_DB:-$POSTGRES_USER}"')
r 'DB_USER=$(sudo docker compose exec -T db printenv POSTGRES_USER); DB_NAME=$(sudo docker compose exec -T db sh -c '"'"'printf "%s" "${POSTGRES_DB:-$POSTGRES_USER}"'"'"'); printf "Database: %s\nUser: %s\n" "$DB_NAME" "$DB_USER"'
r 'sudo docker compose exec -T db psql --version'
r 'sudo docker compose exec -T db pg_isready -U "$DB_USER" -d "$DB_NAME"'
r 'sudo docker compose exec -T db psql -U "$DB_USER" -d "$DB_NAME" -c "SELECT * FROM lr44_lab.backup_test ORDER BY id;"'

echo "########## 2. Существующие резервные копии"
r 'sudo ls -lht backups/'
r 'sudo du -h backups/*'

echo "########## 2. Каталог проверочного эксперимента"
export RUN_ID=$(date -u +%Y%m%dT%H%M%SZ)
export CHECK_DIR="$PWD/backups/lr45_${RUN_ID}"
r 'RUN_ID=$(date -u +%Y%m%dT%H%M%SZ); umask 077; CHECK_DIR="$PWD/backups/lr45_${RUN_ID}"; mkdir -p "$CHECK_DIR"; chmod 700 "$CHECK_DIR"; printf "Verification directory: %s\n" "$CHECK_DIR"'
mkdir -p "$CHECK_DIR"; chmod 700 "$CHECK_DIR"
r 'ls -ld "$CHECK_DIR"; df -h "$CHECK_DIR"'

echo "########## 3. Эталонные данные"
r 'sudo docker compose exec -T db psql -X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$DB_NAME" -c "COPY (SELECT id, description, created_at AT TIME ZONE '"'"'UTC'"'"' AS created_at_utc FROM lr44_lab.backup_test ORDER BY id) TO STDOUT WITH (FORMAT CSV, HEADER TRUE);" > "$CHECK_DIR/expected_records.csv"'
r 'cat "$CHECK_DIR/expected_records.csv"'
r 'sudo docker compose exec -T db psql -X -At -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$DB_NAME" -c "SELECT COUNT(*) FROM lr44_lab.backup_test;" > "$CHECK_DIR/expected_count.txt"; cat "$CHECK_DIR/expected_count.txt"'
r 'sudo docker compose exec -T db psql -X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$DB_NAME" -c "COPY (SELECT ordinal_position, column_name, data_type, is_nullable, is_identity, identity_generation, character_maximum_length, column_default FROM information_schema.columns WHERE table_schema = '"'"'lr44_lab'"'"' AND table_name = '"'"'backup_test'"'"' ORDER BY ordinal_position) TO STDOUT WITH (FORMAT CSV, HEADER TRUE);" > "$CHECK_DIR/expected_structure.csv"'
r 'cat "$CHECK_DIR/expected_structure.csv"'

echo "########## 3. Эталонный архив"
export BACKUP_FILE="$CHECK_DIR/cloudapp_reference.dump"
r 'BACKUP_FILE="$CHECK_DIR/cloudapp_reference.dump"; if sudo docker compose exec -T db pg_dump -U "$DB_USER" -d "$DB_NAME" -Fc > "${BACKUP_FILE}.tmp"; then mv "${BACKUP_FILE}.tmp" "$BACKUP_FILE"; echo "Reference backup created"; else rm -f "${BACKUP_FILE}.tmp"; echo "Backup failed"; fi'
r 'ls -lh "$BACKUP_FILE"; test -s "$BACKUP_FILE" && echo "Reference archive exists"'

echo "########## 3. SHA-256"
r '(cd "$CHECK_DIR" || exit 1; sha256sum cloudapp_reference.dump expected_records.csv expected_count.txt expected_structure.csv > SHA256SUMS)'
r 'cat "$CHECK_DIR/SHA256SUMS"'
r '(cd "$CHECK_DIR" || exit 1; sha256sum -c SHA256SUMS); echo "exit code: $?"'

echo "########## 4. Состав архива"
r 'sudo docker compose exec -T db pg_restore --list < "$BACKUP_FILE" > "$CHECK_DIR/archive_contents.txt"; head -n 25 "$CHECK_DIR/archive_contents.txt"'
r 'grep "lr44_lab" "$CHECK_DIR/archive_contents.txt"'
r 'wc -l "$CHECK_DIR/archive_contents.txt"'

echo "########## 4. Изменённая копия (лишние байты в конце)"
r 'mkdir -p "$CHECK_DIR/modified"; cp "$BACKUP_FILE" "$CHECK_DIR/modified/cloudapp_reference.dump"; grep " cloudapp_reference.dump$" "$CHECK_DIR/SHA256SUMS" > "$CHECK_DIR/modified/SHA256SUMS"; printf "LR45 modified archive\n" >> "$CHECK_DIR/modified/cloudapp_reference.dump"'
r '(cd "$CHECK_DIR/modified" || exit 1; sha256sum -c SHA256SUMS); echo "exit code: $?"'
r 'sudo docker compose exec -T db pg_restore --list < "$CHECK_DIR/modified/cloudapp_reference.dump" | grep -c . ; echo "pg_restore exit code: ${PIPESTATUS[0]}"'

echo "########## 4. Повреждённый заголовок"
r 'mkdir -p "$CHECK_DIR/corrupted"; cp "$BACKUP_FILE" "$CHECK_DIR/corrupted/cloudapp_reference.dump"; grep " cloudapp_reference.dump$" "$CHECK_DIR/SHA256SUMS" > "$CHECK_DIR/corrupted/SHA256SUMS"; printf "BROKEN" | dd of="$CHECK_DIR/corrupted/cloudapp_reference.dump" bs=1 count=6 conv=notrunc status=none'
r '(cd "$CHECK_DIR/corrupted" || exit 1; sha256sum -c SHA256SUMS); echo "exit code: $?"'
r 'sudo docker compose exec -T db pg_restore --list < "$CHECK_DIR/corrupted/cloudapp_reference.dump"; echo "pg_restore exit code: $?"'
r 'head -c 16 "$BACKUP_FILE" | od -c | head -2; head -c 16 "$CHECK_DIR/corrupted/cloudapp_reference.dump" | od -c | head -2'
r 'ls -l "$BACKUP_FILE" "$CHECK_DIR/modified/cloudapp_reference.dump" "$CHECK_DIR/corrupted/cloudapp_reference.dump"'
r '(cd "$CHECK_DIR" || exit 1; sha256sum -c SHA256SUMS)'

echo "########## 5. Контрольная база"
export CHECK_DB="cloudapp_lr45_$(date +%Y%m%d_%H%M%S)"
r 'printf "Source database: %s\nVerification database: %s\n" "$DB_NAME" "$CHECK_DB"'
r 'sudo docker compose exec -T db createdb -U "$DB_USER" -T template0 "$CHECK_DB"'
r 'sudo docker compose exec -T db psql -U "$DB_USER" -d "$CHECK_DB" -c "SELECT current_database();"'
r '(cd "$CHECK_DIR" || exit 1; sha256sum -c SHA256SUMS)'

echo "########## 5. Контрольное восстановление"
r 'RESTORE_START=$(date +%s.%N); if sudo docker compose exec -T db pg_restore -U "$DB_USER" -d "$CHECK_DB" --no-owner --no-privileges --exit-on-error --single-transaction --verbose < "$BACKUP_FILE" > "$CHECK_DIR/restore.log" 2>&1; then echo "Control restore: SUCCESS"; else echo "Control restore: FAILED"; fi; RESTORE_END=$(date +%s.%N); printf "Restore duration: %.3f seconds\n" "$(echo "$RESTORE_END - $RESTORE_START" | bc)"'
r 'wc -l "$CHECK_DIR/restore.log"; tail -n 30 "$CHECK_DIR/restore.log"'

echo "########## 5. Структура восстановленной базы"
r 'sudo docker compose exec -T db psql -U "$DB_USER" -d "$CHECK_DB" -c "\dn"'
r 'sudo docker compose exec -T db psql -U "$DB_USER" -d "$CHECK_DB" -c "\dt public.*"'
r 'sudo docker compose exec -T db psql -U "$DB_USER" -d "$CHECK_DB" -c "\dt lr44_lab.*"'
r 'sudo docker compose exec -T db psql -U "$DB_USER" -d "$CHECK_DB" -c "\d+ lr44_lab.backup_test"'
r 'sudo docker compose exec -T db psql -X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$CHECK_DB" -c "COPY (SELECT ordinal_position, column_name, data_type, is_nullable, is_identity, identity_generation, character_maximum_length, column_default FROM information_schema.columns WHERE table_schema = '"'"'lr44_lab'"'"' AND table_name = '"'"'backup_test'"'"' ORDER BY ordinal_position) TO STDOUT WITH (FORMAT CSV, HEADER TRUE);" > "$CHECK_DIR/actual_structure.csv"'
r 'diff -u "$CHECK_DIR/expected_structure.csv" "$CHECK_DIR/actual_structure.csv"; echo "diff exit code: $?"'
r 'if cmp -s "$CHECK_DIR/expected_structure.csv" "$CHECK_DIR/actual_structure.csv"; then echo "Structure verification: PASS"; else echo "Structure verification: FAIL"; fi'

echo "########## 6. Количество и содержимое записей"
r 'sudo docker compose exec -T db psql -X -At -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$CHECK_DB" -c "SELECT COUNT(*) FROM lr44_lab.backup_test;" > "$CHECK_DIR/actual_count.txt"; diff -u "$CHECK_DIR/expected_count.txt" "$CHECK_DIR/actual_count.txt"; echo "diff exit code: $?"; cat "$CHECK_DIR/actual_count.txt"'
r 'sudo docker compose exec -T db psql -X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$CHECK_DB" -c "COPY (SELECT id, description, created_at AT TIME ZONE '"'"'UTC'"'"' AS created_at_utc FROM lr44_lab.backup_test ORDER BY id) TO STDOUT WITH (FORMAT CSV, HEADER TRUE);" > "$CHECK_DIR/actual_records.csv"'
r 'diff -u "$CHECK_DIR/expected_records.csv" "$CHECK_DIR/actual_records.csv"; echo "diff exit code: $?"'
r 'if cmp -s "$CHECK_DIR/expected_records.csv" "$CHECK_DIR/actual_records.csv"; then echo "Data verification: PASS"; else echo "Data verification: FAIL"; fi'

echo "########## 6. Ограничения целостности"
r 'sudo docker compose exec -T db psql -U "$DB_USER" -d "$CHECK_DB" -c "SELECT constraint_name, constraint_type FROM information_schema.table_constraints WHERE table_schema = '"'"'lr44_lab'"'"' AND table_name = '"'"'backup_test'"'"' ORDER BY constraint_name;"'
r 'sudo docker compose exec -T db psql -U "$DB_USER" -d "$CHECK_DB" -c "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid = '"'"'lr44_lab.backup_test'"'"'::regclass;"'
r 'cat $S/sql/1_not_null.sql'
r 'sudo docker compose exec -T db psql -X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$CHECK_DB" < $S/sql/1_not_null.sql'
r 'cat $S/sql/2_primary_key.sql'
r 'sudo docker compose exec -T db psql -X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$CHECK_DB" < $S/sql/2_primary_key.sql'
r 'cat $S/sql/3_identity.sql'
r 'sudo docker compose exec -T db psql -X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$CHECK_DB" < $S/sql/3_identity.sql'
r 'sudo docker compose exec -T db psql -U "$DB_USER" -d "$CHECK_DB" -c "SELECT COUNT(*) FROM lr44_lab.backup_test;"'

echo "########## 7. backup.sh с SHA-256"
r 'sudo cp -a scripts/backup.sh scripts/backup.sh.lr45.bak && sed "s/\r$//" $REPO/backup.sh | sudo tee scripts/backup.sh > /dev/null && diff -u scripts/backup.sh.lr45.bak scripts/backup.sh'
r 'bash -n scripts/backup.sh && echo "syntax OK"'
r 'sudo ./scripts/backup.sh'
r 'sudo ls -lht backups/ | head -6'
r 'NEW=$(ls -t backups/cloudapp_*.dump | head -1); cat "$NEW.sha256"; (cd backups && sha256sum -c "$(basename "$NEW").sha256")'

echo "########## 7. verify-constraints.sql и verify-backup.sh"
r 'sed "s/\r$//" $REPO/verify-constraints.sql | sudo tee scripts/verify-constraints.sql > /dev/null; sed "s/\r$//" $REPO/verify-backup.sh | sudo tee scripts/verify-backup.sh > /dev/null; grep -c "ROLLBACK" scripts/verify-constraints.sql'
r 'chmod +x scripts/verify-backup.sh && bash -n scripts/verify-backup.sh && echo "syntax OK" && ls -l scripts/'
r 'sudo ./scripts/verify-backup.sh "$CHECK_DIR"; echo "exit code: $?"'
r 'sudo ls -lt "$CHECK_DIR"'
r 'RUN=$(ls -td "$CHECK_DIR"/run_* | head -1); sudo ls -l "$RUN"; cat "$RUN/constraints.log"'

echo "########## 8. Самостоятельное 1: повреждённый архив"
export NEGATIVE_DIR="$CHECK_DIR/negative_hash"
r 'NEGATIVE_DIR="$CHECK_DIR/negative_hash"; mkdir -p "$NEGATIVE_DIR"; cp "$CHECK_DIR/cloudapp_reference.dump" "$CHECK_DIR/expected_records.csv" "$CHECK_DIR/expected_count.txt" "$CHECK_DIR/expected_structure.csv" "$CHECK_DIR/SHA256SUMS" "$NEGATIVE_DIR/"; printf "LR45 negative test\n" >> "$NEGATIVE_DIR/cloudapp_reference.dump"'
r 'sudo docker compose exec -T db psql -At -U "$DB_USER" -d postgres -c "SELECT count(*) FROM pg_database WHERE datname LIKE '"'"'cloudapp_lr45_%'"'"';"'
r 'sudo ./scripts/verify-backup.sh "$NEGATIVE_DIR"; echo "exit code: $?"'
r 'sudo docker compose exec -T db psql -At -U "$DB_USER" -d postgres -c "SELECT count(*) FROM pg_database WHERE datname LIKE '"'"'cloudapp_lr45_%'"'"';"'

echo "########## 8. Самостоятельное 2: логическое несоответствие"
export LOGICAL_DIR="$CHECK_DIR/negative_data"
r 'LOGICAL_DIR="$CHECK_DIR/negative_data"; mkdir -p "$LOGICAL_DIR"; cp "$CHECK_DIR/cloudapp_reference.dump" "$CHECK_DIR/expected_records.csv" "$CHECK_DIR/expected_count.txt" "$CHECK_DIR/expected_structure.csv" "$LOGICAL_DIR/"; EXPECTED_COUNT=$(cat "$LOGICAL_DIR/expected_count.txt"); printf "%s\n" "$((EXPECTED_COUNT + 1))" > "$LOGICAL_DIR/expected_count.txt"; cat "$LOGICAL_DIR/expected_count.txt"'
r '(cd "$LOGICAL_DIR" || exit 1; sha256sum cloudapp_reference.dump expected_records.csv expected_count.txt expected_structure.csv > SHA256SUMS)'
r 'sudo ./scripts/verify-backup.sh "$LOGICAL_DIR"; echo "exit code: $?"'

echo "########## 8. Повышенная сложность: изменено описание одной записи"
export CONTENT_DIR="$CHECK_DIR/negative_content"
r 'CONTENT_DIR="$CHECK_DIR/negative_content"; mkdir -p "$CONTENT_DIR"; cp "$CHECK_DIR/cloudapp_reference.dump" "$CHECK_DIR/expected_records.csv" "$CHECK_DIR/expected_count.txt" "$CHECK_DIR/expected_structure.csv" "$CONTENT_DIR/"; sed -i "s/контрольная запись 2/контрольная запись 2 (изменено)/" "$CONTENT_DIR/expected_records.csv"; diff "$CHECK_DIR/expected_records.csv" "$CONTENT_DIR/expected_records.csv"'
r '(cd "$CONTENT_DIR" || exit 1; sha256sum cloudapp_reference.dump expected_records.csv expected_count.txt expected_structure.csv > SHA256SUMS)'
r 'sudo ./scripts/verify-backup.sh "$CONTENT_DIR"; echo "exit code: $?"'

echo "########## 8. Самостоятельное 3: копии разных поколений"
export GEN_DB="cloudapp_lr45_gen_$(date +%Y%m%d_%H%M%S)"
r 'sudo ls -l backups/cloudapp_20261127_213020.dump backups/cloudapp_20261201_144227.dump'
r 'for f in cloudapp_20261127_213020.dump cloudapp_20261201_144227.dump; do echo "== $f"; sudo docker compose exec -T db pg_restore --list < backups/$f | grep -E "^; Archive created|^; Dump Version" ; sudo docker compose exec -T db pg_restore --list < backups/$f | grep -c "lr44_lab"; done'
r 'sudo docker compose exec -T db createdb -U "$DB_USER" -T template0 "$GEN_DB" && sudo docker compose exec -T db pg_restore -U "$DB_USER" -d "$GEN_DB" --no-owner --no-privileges --exit-on-error --single-transaction < backups/cloudapp_20261127_213020.dump && echo "Restore of old generation: SUCCESS"'
r 'sudo docker compose exec -T db psql -U "$DB_USER" -d "$GEN_DB" -c "\dn" -c "SELECT to_regclass('"'"'lr44_lab.backup_test'"'"') AS lr44_table;"'
r 'for db in "$GEN_DB" "$DB_NAME"; do printf "%-40s" "$db"; sudo docker compose exec -T db psql -At -U "$DB_USER" -d "$db" -c "SELECT (SELECT count(*) FROM information_schema.tables WHERE table_schema='"'"'public'"'"') AS public_tables, (SELECT count(*) FROM stored_objects) AS objects, (SELECT CASE WHEN to_regclass('"'"'lr44_lab.backup_test'"'"') IS NULL THEN '"'"'нет схемы lr44_lab'"'"' END);"; done'

echo "########## 8. Эксплуатационная проверка"
r 'sudo docker compose ps --format "table {{.Service}}\t{{.Status}}"'
r 'sudo docker compose exec -T db pg_isready -U "$DB_USER" -d "$DB_NAME"'
r 'sudo docker compose exec app python -c "import httpx; print(httpx.get('"'"'http://notification:9000/status'"'"').json())"'
r 'systemctl is-active nginx'
r 'sudo ufw status numbered'
r 'sudo docker compose exec -T db psql -U "$DB_USER" -d postgres -c "SELECT datname, pg_size_pretty(pg_database_size(datname)) FROM pg_database WHERE datname LIKE '"'"'cloudapp_lr45_%'"'"' ORDER BY datname;"'
r 'sudo du -sh "$CHECK_DIR"; date --iso-8601=seconds; uname -r'
