# ЛР 47: ручное выполнение TC-001..TC-010 через curl.exe. Печатает "PS> команда" и реальный вывод.
param([string]$Stage, [string]$Log)
$ErrorActionPreference = 'Continue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$out = New-Object System.Collections.Generic.List[string]
function Show-Run([string]$cmd, [switch]$Head) {
    $out.Add(""); $out.Add("PS> $cmd")
    $res = Invoke-Expression $cmd 2>&1 | Out-String -Width 160
    $lines = $res -split "`r?`n" | Where-Object { $_ -notmatch '^(date|server|content-length): ' }
    foreach ($l in $lines) { $out.Add($l.TrimEnd()) }
    while ($out.Count -gt 0 -and $out[$out.Count-1] -eq "") { $out.RemoveAt($out.Count-1) }
}
function Note([string]$t) { $out.Add(""); $out.Add("# $t") }
$vmIp = [regex]::Match((wsl -d Ubuntu-22.04 -- ip -4 -o addr show eth0 | Out-String), 'inet (\d+\.\d+\.\d+\.\d+)').Groups[1].Value
$ca = "$env:USERPROFILE\Downloads\cloudapp-lab-ca.crt"
$r443 = "cloudapp.test:443:$vmIp"
$u = "https://cloudapp.test"
$work = Join-Path $PSScriptRoot "..\work"
Set-Location $work
function cnt { (curl.exe -s --ssl-no-revoke --cacert $ca --resolve $r443 "$u/objects" | ConvertFrom-Json).Count }

if ($Stage -eq 'prep') {
    $out.Add('PS> $ca = "$env:USERPROFILE\Downloads\cloudapp-lab-ca.crt"')
    $out.Add('PS> $r443 = "cloudapp.test:443:<IP VM>"   # hosts не менялся')
    Show-Run '(Get-Date).ToUniversalTime().ToString("yyyy-MM-dd HH:mm:ss \U\T\C")'
    Show-Run 'git -C ..\..\cloud-application rev-parse --short HEAD'
    Show-Run '(curl.exe -s --ssl-no-revoke --cacert $ca --resolve $r443 "$u/openapi.json" | ConvertFrom-Json).paths.PSObject.Properties.Name'
    Show-Run '[IO.File]::WriteAllText("$PWD\lr47-ok.txt", "LR47 test object for API`r`n"); (Get-Item lr47-ok.txt).Length'
    Show-Run 'fsutil file createnew lr47-1000000.bin 1000000'
    Show-Run 'fsutil file createnew lr47-1100000.bin 1100000'
}
elseif ($Stage -eq 'pos') {
    Note 'TC-001'
    Show-Run 'curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i "$u/status"'
    Note 'TC-002'
    Show-Run 'curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -v -o NUL "$u/status" 2>&1 | Select-String "subject:|issuer:|expire date|SSL connection|HTTP/1.1 200"'
    Show-Run 'curl.exe --resolve $r443 -s -o NUL "$u/status"; "exit code: $LASTEXITCODE"'
    Note 'TC-003'
    Show-Run 'curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -o NUL -w "/docs %{http_code} %{content_type}`n" "$u/docs"'
    Show-Run '(curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s "$u/docs" | Select-String "<title>").Line.Trim()'
    Show-Run '$api = curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s "$u/openapi.json" | ConvertFrom-Json; $api.info.version; ($api.paths.PSObject.Properties.Name -contains "/objects")'
    Note 'TC-005 / TD-01'
    Show-Run 'cnt'
    Show-Run 'curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i -F "file=@lr47-ok.txt;type=text/plain" "$u/objects"'
    Note 'TC-005 / TD-05 (граничное значение)'
    Show-Run 'curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i -F "file=@lr47-1000000.bin" "$u/objects"'
    Show-Run 'curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s "$u/objects" | ConvertFrom-Json | Select-Object id, original_name, size_bytes | Format-Table -AutoSize'
}
elseif ($Stage -eq 'neg') {
    $ids = curl.exe -s --ssl-no-revoke --cacert $ca --resolve $r443 "$u/objects" | ConvertFrom-Json; $id = ($ids | Where-Object original_name -eq "lr47-ok.txt" | Select-Object -Last 1).id; $big = ($ids | Where-Object original_name -eq "lr47-1000000.bin" | Select-Object -Last 1).id
    Note "TC-004 (id объекта из TC-005 / TD-01 = $id)"
    Show-Run ("curl.exe --ssl-no-revoke --cacert `$ca --resolve `$r443 -s -i `"`$u/objects/" + $id + "`"")
    Show-Run ("curl.exe --ssl-no-revoke --cacert `$ca --resolve `$r443 -s `"`$u/objects/" + $id + "/download`"")
    Note 'TC-006: сначала убедиться, что id 999999 нет'
    Show-Run '(curl.exe -s --ssl-no-revoke --cacert $ca --resolve $r443 "$u/objects" | ConvertFrom-Json).id -contains 999999'
    Show-Run 'curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i "$u/objects/999999"'
    Note 'TC-007: число объектов до'
    Show-Run 'cnt'
    Note 'TC-007 / TD-02: поле document вместо file'
    Show-Run 'curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i -F "document=@lr47-ok.txt" "$u/objects"'
    Note 'TC-007 / TD-03: без тела'
    Show-Run 'curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i -X POST "$u/objects"'
    Note 'TC-007 / TD-04: object_id не число'
    Show-Run 'curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i "$u/objects/abc"'
    Note 'TC-007 / TD-06: 1 100 000 байт, больше лимита Nginx'
    Show-Run 'curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i -F "file=@lr47-1100000.bin" "$u/objects" | Select-Object -First 3'
    Note 'TC-007: число объектов после'
    Show-Run 'cnt'
    Note 'TC-008'
    Show-Run 'curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s -i "$u/auth/me"'
    Note "TC-009: удаление объекта TD-01 (id $id)"
    Show-Run ("curl.exe --ssl-no-revoke --cacert `$ca --resolve `$r443 -s -i -X DELETE `"`$u/objects/" + $id + "`"")
    Show-Run ("curl.exe --ssl-no-revoke --cacert `$ca --resolve `$r443 -s -o NUL -w `"GET после удаления: %{http_code}``n`" `"`$u/objects/" + $id + "`"")
    Note 'TC-010: повторное удаление'
    Show-Run ("curl.exe --ssl-no-revoke --cacert `$ca --resolve `$r443 -s -i -X DELETE `"`$u/objects/" + $id + "`"")
    Note "Очистка: объект TD-05 (id $big)"
    Show-Run ("curl.exe --ssl-no-revoke --cacert `$ca --resolve `$r443 -s -X DELETE `"`$u/objects/" + $big + "`"")
    Show-Run 'cnt'
    Show-Run 'curl.exe --ssl-no-revoke --cacert $ca --resolve $r443 -s "$u/status"'
}
$out | Set-Content -Path $Log -Encoding UTF8
