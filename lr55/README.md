# ЛР 55. Создание панели мониторинга состояния облачной системы

Отчёт: `ПМ03_Отчёт_ЛР-55_Панель_мониторинга.docx`. Выполнено 20.12.2026 в упрощённом режиме на учебной VM WSL2.

Что сделано: Grafana 11.3.0, источник Prometheus и dashboard из пяти панелей через API, сверка с Prometheus и GET /status. Экспорт: logs/dashboard55.json.

- Результаты: logs/lr55.log (реальные прогоны), скриншоты — `shots/` (`b*` — браузер, `t*` — терминал по логам).
- Скрипты: scripts/lr55.sh, scripts/dash55.py.
- Репозиторий: https://github.com/MarFaus/Cloud-Application/tree/release/0.8 — `docs/testing/dashboard55.md`, `docs/screenshots/`, `deploy/monitoring/` (коммит 715256c).

Сборка отчёта (из папки PM03):

```
python -I tools/make_spec_mon.py
python -I tools/make_report.py lr55 "ПМ03_Отчёт_ЛР-55_Панель_мониторинга.docx"
```

Не делалось: SSH-туннели и отдельный стенд преподавателя; подробности — в разделе «Что не делалось» отчёта.
