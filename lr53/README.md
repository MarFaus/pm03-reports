# ЛР 53. Настройка централизованного журналирования

Отчёт: [ПМ03_Отчёт_ЛР-53_Централизованное_журналирование.docx](ПМ03_Отчёт_ЛР-53_Централизованное_журналирование.docx)

В репозитории приложения (ветка `release/0.8`, коммит `7c7a746`):
- сборщик <https://github.com/MarFaus/Cloud-Application/blob/release/0.8/deploy/collect53.py>
- отчёт <https://github.com/MarFaus/Cloud-Application/blob/release/0.8/docs/testing/central-logging.md>

## Коротко

- `collect53.py` (по листингу задания, только стандартная библиотека) читает
  `docker compose logs --since 24h --tail 100 -t` для app и db и складывает в SQLite только
  service, ts, level, event, status. Текст сообщений не хранится.
- Первый сбор: app 42, db 43. Три повтора через 15 с: app +3, +2, +3, db +0 — дубликатов нет.
- Запрос `/auth/me` с клиента найден в базе как `app http 404` с тем же временем.
- База `~/.cloudapp-lab53/events.sqlite3` (права 600) читается отдельным процессом с `mode=ro`,
  запись в этом режиме отклоняется.
- Отклонение: в VM WSL есть только root, поэтому сбор шёл от root. Отдельного пользователя
  с ограниченным sudo не заводил.

## Запуск

```bash
cd /opt/cloud-application/deploy
python3 collect53.py app db
```

## Файлы

| Путь | Что там |
| --- | --- |
| `scripts/lr53_1.sh` | проверка стенда, каталог хранилища, первый сбор |
| `scripts/lr53_2.sh` | три сбора через 15 с и выборки в режиме только чтения |
| `scripts/lr53_3.sh` | поиск 404 и FATAL в базе |
| `scripts/win_lr53.ps1` | два запроса с клиента |
| `tools/diagrams.py` | схема сбора |
| `logs/`, `shots/` | журналы и рисунки отчёта |
