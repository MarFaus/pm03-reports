# ЛР 56. Настройка мониторинга и уведомлений

Отчёт: `ПМ03_Отчёт_ЛР-56_Мониторинг_и_уведомления.docx`. Выполнено 20.12.2026 в упрощённом режиме на учебной VM WSL2.

Что сделано: правила rules-lab56.yml, Alertmanager → receiver.py; остановка exporter дала firing через 46 с, возобновление — resolved через 14 с.

- Результаты: logs/lr56a.log, logs/lr56b.log (реальные прогоны), скриншоты — `shots/` (`b*` — браузер, `t*` — терминал по логам).
- Скрипты: scripts/lr56a.sh, scripts/lr56b.sh.
- Репозиторий: https://github.com/MarFaus/Cloud-Application/tree/release/0.8 — `docs/testing/alerts56.md`, `docs/screenshots/`, `deploy/monitoring/` (коммит 715256c).

Сборка отчёта (из папки PM03):

```
python -I tools/make_spec_mon.py
python -I tools/make_report.py lr56 "ПМ03_Отчёт_ЛР-56_Мониторинг_и_уведомления.docx"
```

Не делалось: SSH-туннели и отдельный стенд преподавателя; подробности — в разделе «Что не делалось» отчёта.
