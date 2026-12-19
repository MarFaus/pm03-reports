# ЛР 51: запуск дополненных тестов pytest (стенд по HTTPS + изолированное окружение)
param([string]$Log)
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$env:PYTHONIOENCODING = 'utf-8'
$ip = [regex]::Match((wsl -d Ubuntu-22.04 -- ip -4 -o addr show eth0 | Out-String), 'inet (\d+\.\d+\.\d+\.\d+)').Groups[1].Value
$env:CLOUDAPP_URL = "https://cloudapp.test"; $env:CLOUDAPP_CA = "$env:USERPROFILE\Downloads\cloudapp-lab-ca.crt"; $env:CLOUDAPP_RESOLVE = $ip
$out = @("PS> .\.venv-test\Scripts\python.exe -m pytest tests/test_lr48_api.py::test_tc008_unauthenticated tests/test_lr48_selfwork.py::test_sec07_delete_requires_auth_local -v -p no:warnings")
$out += & .\.venv-test\Scripts\python.exe -m pytest tests/test_lr48_api.py::test_tc008_unauthenticated tests/test_lr48_selfwork.py::test_sec07_delete_requires_auth_local -v -p no:warnings 2>&1 | ForEach-Object { "$_" }
$out += ""
$out += "PS> .\.venv-test\Scripts\python.exe -m pytest tests -q -p no:warnings"
$out += & .\.venv-test\Scripts\python.exe -m pytest tests -q -p no:warnings 2>&1 | ForEach-Object { "$_" }
$out | Set-Content -Path $Log -Encoding UTF8
