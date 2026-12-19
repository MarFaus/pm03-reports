# ЛР 46: пробное выполнение TC-001 и TC-006 с Windows-клиента.
# Печатает "PS> команда" и реальный вывод. Запуск: powershell -File win_lr45.ps1 -Log <файл>
param([string]$Log)
$ErrorActionPreference = 'Continue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$vmIp = [regex]::Match((wsl -d Ubuntu-22.04 -- ip -4 -o addr show eth0 | Out-String), 'inet (\d+\.\d+\.\d+\.\d+)').Groups[1].Value
$ca = "$env:USERPROFILE\Downloads\cloudapp-lab-ca.crt"
$out = New-Object System.Collections.Generic.List[string]
function Show-Run([string]$cmd) {
    $out.Add(""); $out.Add("PS> $cmd")
    $res = Invoke-Expression $cmd 2>&1 | Out-String -Width 160
    foreach ($l in ($res -split "`r?`n")) { $out.Add($l.TrimEnd()) }
    while ($out.Count -gt 0 -and $out[$out.Count-1] -eq "") { $out.RemoveAt($out.Count-1) }
}
Show-Run ('$vmIp = "' + $vmIp + '"')
$r443 = "cloudapp.test:443:$vmIp"
$out.Add(""); $out.Add('PS> $r443 = "cloudapp.test:443:$vmIp"; $ca = "$env:USERPROFILE\Downloads\cloudapp-lab-ca.crt"')
# TC-001: положительный тест состояния приложения
$out.Add(""); $out.Add("# TC-001 (REQ-02): GET /status, ожидается HTTP 200")
Show-Run 'curl.exe -s --ssl-no-revoke --cacert $ca --resolve $r443 -i https://cloudapp.test/status'
# Проверка предусловия TC-006: объекта с id 999999 нет
$out.Add(""); $out.Add("# Предусловие TC-006: список объектов")
Show-Run 'curl.exe -s --ssl-no-revoke --cacert $ca --resolve $r443 https://cloudapp.test/objects'
# TC-006: отрицательный тест несуществующего объекта
$out.Add(""); $out.Add("# TC-006 (REQ-06): GET /objects/999999, ожидается HTTP 404")
Show-Run 'curl.exe -s --ssl-no-revoke --cacert $ca --resolve $r443 -i https://cloudapp.test/objects/999999'
$out | Set-Content -Path $Log -Encoding UTF8
