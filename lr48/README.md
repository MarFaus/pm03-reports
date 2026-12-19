# ЛР 48. Автоматизация тестирования

Отчёт: [ПМ03_Отчёт_ЛР-48_Автоматизация_тестирования.docx](ПМ03_Отчёт_ЛР-48_Автоматизация_тестирования.docx)

Тесты лежат в репозитории приложения:
<https://github.com/MarFaus/Cloud-Application/tree/release/0.8/tests>

## Что сделано

- `tests/test_lr48_api.py`: пять проверок pytest + httpx (TC-001, TC-002, две для TC-003, TC-008).
  Запросы идут на стенд по HTTPS, сертификат проверяется по учебному CA, `verify=False` нет.
- Итог прогонов: 4 passed, 1 failed. Падает TC-008: в версии 0.8 нет аутентификации, и `/auth/me`
  отвечает 404 вместо 401. Это записано как дефект DEF-001, ожидание в тесте не меняли.
- Контролируемый отказ: при ожидании `== 201` тест `test_tc001_status` падает с `assert 200 == 201`.
- Самостоятельная часть (`tests/test_lr48_selfwork.py`): TC-006 и TC-007 на изолированной SQLite
  через FastAPI TestClient и те же проверки на стенде без записи в базу. Результат 5 passed.

## Как запустить

Из корня репозитория Cloud-Application на Windows:

```powershell
py -m venv .venv-test
.\.venv-test\Scripts\python.exe -m pip install pytest httpx -r requirements.txt
$env:CLOUDAPP_URL = "https://cloudapp.test"
$env:CLOUDAPP_CA = "$env:USERPROFILE\Downloads\cloudapp-lab-ca.crt"
$env:CLOUDAPP_RESOLVE = "<IP сервера>"   # если cloudapp.test нет в hosts
.\.venv-test\Scripts\python.exe -m pytest tests -v
```

## Файлы

| Путь | Что там |
| --- | --- |
| `scripts/win_lr48.ps1` | подготовка окружения, запуски, контролируемый отказ (этапы `setup`, `runs`, `selfcheck`) |
| `logs/` | вывод pytest и git из этих запусков |
| `shots/` | рисунки отчёта |
| `tools/` | генераторы рисунков и текста отчёта |
