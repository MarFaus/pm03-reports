#!/bin/bash
# Последовательные прогоны ЛР 49 с паузой и проверкой доступности между ними. Запуск из Git Bash.
cd /d/Проекты/PM03/cloud-application || exit 1
P='D:/Проекты/PM03/lr49'
L=/d/Проекты/PM03/lr49/logs
run() { powershell -NoProfile -ExecutionPolicy Bypass -File "$P/scripts/win_lr49.ps1" -Stage run -Name "$1" -Users "$2" -Time "$3" -File "${5:-tests/load/locustfile.py}" -Log "$P/logs/$4"; }
check() { sleep 15; powershell -NoProfile -ExecutionPolicy Bypass -File "$P/scripts/win_lr49.ps1" -Stage check -Log "$P/logs/$1"; grep -q "1 passed" "$L/$1" || { echo "STOP: $1"; exit 1; }; }
stats() { sleep "$2"; MSYS_NO_PATHCONV=1 wsl -d Ubuntu-22.04 -u root -- bash -c "sed 's/\r$//' /mnt/d/Проекты/PM03/lr49/scripts/stats.sh > /tmp/s.sh && bash /tmp/s.sh $1" > "$L/lr49_stats_$1.log" 2>&1; }
check win3_check_after_P0.log
run P1 1 30s win4_P1.log;                       check win5_check_after_P1.log
stats P5 35 & run P5 5 60s win6_P5.log; wait;    check win7_check_after_P5.log
stats P10 40 & run P10 10 60s win8_P10.log; wait; check win9_check_after_P10.log
stats P5b 35 & run P5b 5 60s wina_P5b.log; wait; check winb_check_after_P5b.log
stats O5 35 & run O5 5 60s winc_O5.log tests/load/locustfile_objects.py; wait
check wind_check_final.log
echo DONE
