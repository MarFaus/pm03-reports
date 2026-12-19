"""Создаёт lr45/tools/term_shots.py из рендерера ЛР 44 с набором снимков прогона ЛР 45."""
from pathlib import Path

src = Path(__file__).resolve().parents[2] / "lr44/tools/term_shots.py"
s = src.read_text(encoding="utf-8")
a = s.index('L = "lr44_gaps.log"'); b = s.index('PROGRESS =')
new = r'''L = "lr45.log"
W = "win_lr45.log"
ALL = "*"
P = 'sudo docker compose exec -T db psql '
SHOTS = {
    "t01-state": (L, ['sudo docker compose ps --format "table {{.Service}}\\t{{.Image}}', "systemctl is-active nginx", "sudo ufw status | head", "curl -s --cacert"]),
    "t02-params": (L, ["DB_USER=", P + "--version", "sudo docker compose exec -T db pg_isready", P + '-U "$DB_USER" -d "$DB_NAME" -c "SELECT *']),
    "t03-backups": (L, ["sudo ls -lht backups/", "sudo du -h backups/*", "RUN_ID=", 'ls -ld "$CHECK_DIR"']),
    "t04-expected": (L, [P + '-X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$DB_NAME" -c "COPY (SELECT id', 'cat "$CHECK_DIR/expected_records.csv"',
                         P + '-X -At -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$DB_NAME"', 'cat "$CHECK_DIR/expected_structure.csv"']),
    "t05-reference-sha": (L, ['BACKUP_FILE=', 'ls -lh "$BACKUP_FILE"', '(cd "$CHECK_DIR" || exit 1; sha256sum cloudapp', 'cat "$CHECK_DIR/SHA256SUMS"',
                              '(cd "$CHECK_DIR" || exit 1; sha256sum -c SHA256SUMS); echo']),
    "t06-list": (L, ['sudo docker compose exec -T db pg_restore --list < "$BACKUP_FILE"', 'grep "lr44_lab"', 'wc -l "$CHECK_DIR/archive']),
    "t07-modified": (L, ['mkdir -p "$CHECK_DIR/modified"', '(cd "$CHECK_DIR/modified"', 'sudo docker compose exec -T db pg_restore --list < "$CHECK_DIR/modified']),
    "t08-corrupted": (L, ['mkdir -p "$CHECK_DIR/corrupted"', '(cd "$CHECK_DIR/corrupted"', 'sudo docker compose exec -T db pg_restore --list < "$CHECK_DIR/corrupted',
                          "head -c 16", 'ls -l "$BACKUP_FILE"', ('(cd "$CHECK_DIR" || exit 1; sha256sum -c SHA256SUMS)', 1)]),
    "t09-checkdb": (L, ['printf "Source', "sudo docker compose exec -T db createdb", P + '-U "$DB_USER" -d "$CHECK_DB" -c "SELECT current',
                        ('(cd "$CHECK_DIR" || exit 1; sha256sum -c SHA256SUMS)', 2), "RESTORE_START"]),
    "t10-restore-log": (L, [('wc -l "$CHECK_DIR/restore.log"', 1, 22)]),
    "t11-restored-objects": (L, [P + '-U "$DB_USER" -d "$CHECK_DB" -c "\\dn"', P + '-U "$DB_USER" -d "$CHECK_DB" -c "\\dt public', P + '-U "$DB_USER" -d "$CHECK_DB" -c "\\dt lr44']),
    "t12-structure": (L, [P + '-U "$DB_USER" -d "$CHECK_DB" -c "\\d+', P + '-X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$CHECK_DB" -c "COPY (SELECT ordinal',
                          'diff -u "$CHECK_DIR/expected_structure', "if cmp -s \"$CHECK_DIR/expected_structure"]),
    "t13-data": (L, [P + '-X -At -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$CHECK_DB"', P + '-X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$CHECK_DB" -c "COPY (SELECT id',
                     'diff -u "$CHECK_DIR/expected_records', 'if cmp -s "$CHECK_DIR/expected_records']),
    "t14-constraints": (L, [P + '-U "$DB_USER" -d "$CHECK_DB" -c "SELECT constraint_name', P + '-U "$DB_USER" -d "$CHECK_DB" -c "SELECT conname']),
    "t15-sql-checks": (L, ['cat $S/sql/1_not_null.sql', P + '-X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$CHECK_DB" < $S/sql/1',
                           P + '-X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$CHECK_DB" < $S/sql/2', P + '-X -v ON_ERROR_STOP=1 -U "$DB_USER" -d "$CHECK_DB" < $S/sql/3',
                           P + '-U "$DB_USER" -d "$CHECK_DB" -c "SELECT COUNT']),
    "t16-backup-sh": (L, ["sudo cp -a scripts/backup.sh", "bash -n scripts/backup.sh", "sudo ./scripts/backup.sh", "sudo ls -lht backups/ | head", "NEW="]),
    "t17-verify-pass": (L, ["sed \"s/\\r$//\" $REPO/verify-constraints", "chmod +x", 'sudo ./scripts/verify-backup.sh "$CHECK_DIR"']),
    "t18-run-files": (L, ['sudo ls -lt "$CHECK_DIR"', "RUN="]),
    "t19-neg-hash": (L, ["NEGATIVE_DIR=", (P + '-At -U "$DB_USER" -d postgres', 1), 'sudo ./scripts/verify-backup.sh "$NEGATIVE_DIR"', (P + '-At -U "$DB_USER" -d postgres', 2)]),
    "t20-neg-data": (L, ["LOGICAL_DIR=", '(cd "$LOGICAL_DIR"', 'sudo ./scripts/verify-backup.sh "$LOGICAL_DIR"']),
    "t21-neg-content": (L, ["CONTENT_DIR=", '(cd "$CONTENT_DIR"', 'sudo ./scripts/verify-backup.sh "$CONTENT_DIR"']),
    "t22-generations": (L, ["sudo ls -l backups/cloudapp_2026", "for f in", 'sudo docker compose exec -T db createdb -U "$DB_USER" -T template0 "$GEN_DB"',
                            P + '-U "$DB_USER" -d "$GEN_DB"', "for db in"]),
    "t23-ops": (L, ['sudo docker compose ps --format "table {{.Service}}\\t{{.Status}}"', ("sudo docker compose exec -T db pg_isready", 2),
                    "sudo docker compose exec app python", ("systemctl is-active nginx", 2), "sudo ufw status numbered"]),
    "t24-test-dbs": (L, [P + '-U "$DB_USER" -d postgres -c "SELECT datname', "sudo du -sh"]),
    "w01-client": (W, ALL),
    "g01-git": ("git_lr45.log", ["git status --short", "git diff --stat", "git add", "git diff --cached | grep", "git commit", "git push"]),
}

'''
s = s[:a] + new + s[b:]
s = s.replace("ЛР 44", "ЛР 45")
Path(__file__).with_name("term_shots.py").write_text(s, encoding="utf-8")
print("ok")
