# ЛР 47. Функциональное и API-тестирование

Отчёт: [ПМ03_Отчёт_ЛР-47_Функциональное_и_API-тестирование.docx](ПМ03_Отчёт_ЛР-47_Функциональное_и_API-тестирование.docx)

Результаты в репозитории приложения (коммит `00cf2a8`):
<https://github.com/MarFaus/Cloud-Application/blob/release/0.8/docs/testing/test-results.md>

Задание взято с Moodle (в УМК его не было), текст в `task.txt`.

## Коротко

- Тест-кейсы TC-001–TC-010 из ЛР 46 выполнены вручную через `curl.exe` на HTTPS-стенде 0.8.
  Users API в версии нет, TC-004–TC-007 идут на Objects API (так они описаны в ЛР 46).
- Итог по 8 обязательным: PASS 7, FAIL 1 (TC-008: `/auth/me` → 404 вместо 401, дефект DEF-001),
  доля успешных 87,5 %. TC-009 и TC-010 (СРСП) — PASS.
- Проверка 403 для роли viewer — BLOCKED: в 0.8 нет учётных записей.
- Тестовые объекты `lr47-*` удалены, в конце `GET /objects` → `[]`.

## Запуск

```powershell
powershell -ExecutionPolicy Bypass -File scripts\win_lr47.ps1 -Stage prep -Log logs\w_prep.log
powershell -ExecutionPolicy Bypass -File scripts\win_lr47.ps1 -Stage pos  -Log logs\w_pos.log
powershell -ExecutionPolicy Bypass -File scripts\win_lr47.ps1 -Stage neg  -Log logs\w_neg.log
```

Стадия `neg` удаляет созданные в `pos` объекты, поэтому запускать их по порядку.
