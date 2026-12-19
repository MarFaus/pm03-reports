# ЛР 45: эксплуатационная проверка Cloud Application с Windows-клиента после контрольного восстановления.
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
Show-Run 'curl.exe -s --ssl-no-revoke --cacert $ca --resolve $r443 -i https://cloudapp.test/status'
Show-Run 'curl.exe -s -o NUL -w "HTTPS /docs -> %{http_code}`n" --ssl-no-revoke --cacert $ca --resolve $r443 https://cloudapp.test/docs'
Show-Run 'curl.exe -s --ssl-no-revoke --cacert $ca --resolve $r443 https://cloudapp.test/status/dependencies'
Show-Run 'curl.exe -s --ssl-no-revoke --cacert $ca --resolve $r443 https://cloudapp.test/services/'
Show-Run 'curl.exe -s --ssl-no-revoke --cacert $ca --resolve $r443 https://cloudapp.test/objects'
Show-Run 'Test-NetConnection -ComputerName $vmIp -Port 443 -WarningAction SilentlyContinue | Select-Object RemotePort,TcpTestSucceeded | Format-List'
Show-Run 'Test-NetConnection -ComputerName $vmIp -Port 5432 -WarningAction SilentlyContinue | Select-Object RemotePort,TcpTestSucceeded | Format-List'
$out | Set-Content -Path $Log -Encoding UTF8
