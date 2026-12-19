# ЛР 48: подготовка окружения и запуски pytest на Windows-клиенте. Печатает "PS> команда" и реальный вывод.
# Запуск из корня репозитория cloud-application:
#   powershell -ExecutionPolicy Bypass -File <путь>\win_lr48.ps1 -Stage setup|runs|selfcheck -Log <файл>
param([string]$Stage, [string]$Log)
$ErrorActionPreference = 'Continue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$env:PYTHONIOENCODING = 'utf-8'
$out = New-Object System.Collections.Generic.List[string]
function Show-Run([string]$cmd) {
    $out.Add(""); $out.Add("PS> $cmd")
    $res = Invoke-Expression $cmd 2>&1 | Out-String -Width 160
    foreach ($l in ($res -split "`r?`n")) { $out.Add($l.TrimEnd()) }
    while ($out.Count -gt 0 -and $out[$out.Count-1] -eq "") { $out.RemoveAt($out.Count-1) }
}
$py = '.\.venv-test\Scripts\python.exe'
$vmIp = [regex]::Match((wsl -d Ubuntu-22.04 -- ip -4 -o addr show eth0 | Out-String), 'inet (\d+\.\d+\.\d+\.\d+)').Groups[1].Value
$env:CLOUDAPP_URL = "https://cloudapp.test"
$env:CLOUDAPP_CA = "$env:USERPROFILE\Downloads\cloudapp-lab-ca.crt"
$env:CLOUDAPP_RESOLVE = $vmIp

if ($Stage -eq 'setup') {
    Show-Run 'git rev-parse --short HEAD'
    Show-Run 'py -m venv .venv-test'
    Show-Run '.\.venv-test\Scripts\python.exe -m pip install -q pytest httpx'
    Show-Run '.\.venv-test\Scripts\python.exe -m pip list --format=freeze | Select-String -Pattern "^(pytest|httpx|httpcore|certifi)=="'
    Show-Run 'New-Item -ItemType Directory -Force tests | Select-Object Name'
    $out.Add(""); $out.Add('PS> $env:CLOUDAPP_URL = "https://cloudapp.test"')
    $out.Add('PS> $env:CLOUDAPP_CA = "$env:USERPROFILE\Downloads\cloudapp-lab-ca.crt"')
    $out.Add('PS> $env:CLOUDAPP_RESOLVE = "' + $vmIp + '"   # hosts не изменялся, аналог curl --resolve')
    Show-Run 'Test-Path $env:CLOUDAPP_CA'
}
elseif ($Stage -eq 'runs') {
    $out.Add(""); $out.Add("# Запуск 1")
    Show-Run "$py -m pytest tests/test_lr48_api.py -v"
    $out.Add(""); $out.Add("# Запуск 2")
    Show-Run "$py -m pytest tests/test_lr48_api.py -q"
    # Контролируемый отказ: временно 200 -> 201 в test_tc001_status
    $f = 'tests\test_lr48_api.py'
    $orig = [IO.File]::ReadAllText($f)
    $i = $orig.IndexOf('response = client.get("/status")')
    $j = $orig.IndexOf('assert response.status_code == 200', $i)
    $bad = $orig.Substring(0, $j) + 'assert response.status_code == 201' + $orig.Substring($j + 'assert response.status_code == 200'.Length)
    [IO.File]::WriteAllText($f, $bad)
    $out.Add(""); $out.Add("# Контролируемый отказ: в test_tc001_status ожидание временно изменено на 201")
    Show-Run 'Select-String -Path tests\test_lr48_api.py -Pattern "== 201"'
    Show-Run "$py -m pytest tests/test_lr48_api.py::test_tc001_status -v"
    [IO.File]::WriteAllText($f, $orig)
    $out.Add(""); $out.Add("# Ожидание возвращено (200), итоговый запуск")
    Show-Run 'Select-String -Path tests\test_lr48_api.py -Pattern "== 201" | Measure-Object | Select-Object Count'
    Show-Run "$py -m pytest tests/test_lr48_api.py -v -rA"
}
elseif ($Stage -eq 'selfcheck') {
    Show-Run "$py -m pytest tests/test_lr48_selfwork.py -v"
}
$out | Set-Content -Path $Log -Encoding UTF8
