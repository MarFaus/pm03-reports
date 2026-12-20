# ЛР 54. Настройка сбора системных и прикладных метрик

Отчёт: `ПМ03_Отчёт_ЛР-54_Сбор_метрик.docx`. Выполнено 20.12.2026 в упрощённом режиме на учебной VM WSL2.

Что сделано: exporter из комплекта monitor54-56, Prometheus 2.55.1, две цели (system, application), три замера через API.

- Результаты: logs/lr54.log (реальные прогоны), скриншоты — `shots/` (`b*` — браузер, `t*` — терминал по логам).
- Скрипты: scripts/setup.sh, scripts/lr54.sh, scripts/run_exporter.py, scripts/promq.py.
- Репозиторий: https://github.com/MarFaus/Cloud-Application/tree/release/0.8 — `docs/testing/metrics54.md`, `docs/screenshots/`, `deploy/monitoring/` (коммит 715256c).

Сборка отчёта (из папки PM03):

```
python -I tools/make_spec_mon.py
python -I tools/make_report.py lr54 "ПМ03_Отчёт_ЛР-54_Сбор_метрик.docx"
```

Не делалось: SSH-туннели и отдельный стенд преподавателя; подробности — в разделе «Что не делалось» отчёта.
