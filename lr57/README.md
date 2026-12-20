# ЛР 57. Диагностика отказа облачного приложения

Отчёт: `ПМ03_Отчёт_ЛР-57_Диагностика_отказа.docx`. Выполнено 20.12.2026 в упрощённом режиме на учебной VM WSL2.

Что сделано: учебный отказ dc stop app, диагностика: 502, Exited (0), журнал, pg_isready, метрика и оповещение; затем восстановление.

- Результаты: logs/lr57a.log, logs/lr57b.log (реальные прогоны), скриншоты — `shots/` (`b*` — браузер, `t*` — терминал по логам).
- Скрипты: scripts/lr57a.sh, scripts/lr57b.sh.
- Репозиторий: https://github.com/MarFaus/Cloud-Application/tree/release/0.8 — `docs/testing/incident57.md`, `docs/screenshots/`, `deploy/monitoring/` (коммит 715256c).

Сборка отчёта (из папки PM03):

```
python -I tools/make_spec_mon.py
python -I tools/make_report.py lr57 "ПМ03_Отчёт_ЛР-57_Диагностика_отказа.docx"
```

Не делалось: SSH-туннели и отдельный стенд преподавателя; подробности — в разделе «Что не делалось» отчёта.
