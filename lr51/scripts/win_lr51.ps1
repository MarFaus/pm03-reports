# ЛР 51: проверки безопасности с Windows-клиента (только чтение). Печатает "PS> команда" и вывод.
param([string]$Stage, [string]$Log)
$ErrorActionPreference = 'Continue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$out = New-Object System.Collections.Generic.List[string]
function Show-Run([string]$cmd) {
    $out.Add(""); $out.Add("PS> $cmd")
    $res = Invoke-Expression $cmd 2>&1 | ForEach-Object { "$_" } | Out-String -Width 200
    foreach ($l in ($res -split "`r?`n")) { $out.Add($l.TrimEnd()) }
    while ($out.Count -gt 0 -and $out[$out.Count-1] -eq "") { $out.RemoveAt($out.Count-1) }
}
$ip = [regex]::Match((wsl -d Ubuntu-22.04 -- ip -4 -o addr show eth0 | Out-String), 'inet (\d+\.\d+\.\d+\.\d+)').Groups[1].Value
$url = "https://cloudapp.test"
$ca = "$env:USERPROFILE\Downloads\cloudapp-lab-ca.crt"
# Schannel без доступа к CRL учебного CA: --ssl-no-revoke; имя не в hosts: --resolve (как в ЛР 42-50)
$r443 = "cloudapp.test:443:$ip"; $r80 = "cloudapp.test:80:$ip"

if ($Stage -eq 'api') {
    $out.Add('PS> $url = "https://cloudapp.test"')
    $out.Add('PS> $ca = "$env:USERPROFILE\Downloads\cloudapp-lab-ca.crt"')
    $out.Add('PS> $r443 = "cloudapp.test:443:' + $ip + '"; $r80 = "cloudapp.test:80:' + $ip + '"')
    $out.Add(""); $out.Add("# SEC-01")
    Show-Run 'curl.exe --cacert "$ca" --ssl-no-revoke --resolve $r443 -sS -o NUL -w "%{http_code}\n" "$url/auth/me"'
    Show-Run 'curl.exe --cacert "$ca" --ssl-no-revoke --resolve $r443 -sS "$url/auth/me"'
    Show-Run '(curl.exe --cacert "$ca" --ssl-no-revoke --resolve $r443 -sS "$url/openapi.json" | ConvertFrom-Json).paths.PSObject.Properties.Name'
    Show-Run '(curl.exe --cacert "$ca" --ssl-no-revoke --resolve $r443 -sS "$url/openapi.json" | ConvertFrom-Json).components.securitySchemes -eq $null'
    $out.Add(""); $out.Add("# SEC-04")
    Show-Run 'curl.exe --cacert "$ca" --ssl-no-revoke --resolve $r443 -sS -w "`n%{http_code}`n" "$url/objects"'
    Show-Run 'curl.exe --cacert "$ca" --ssl-no-revoke --resolve $r443 -sS -w "`n%{http_code}`n" "$url/objects/999999"'
    Show-Run 'curl.exe --cacert "$ca" --ssl-no-revoke --resolve $r443 -sS -w "`n%{http_code}`n" "$url/objects/invalid-id"'
    Show-Run 'curl.exe --cacert "$ca" --ssl-no-revoke --resolve $r443 -sS -w "`n%{http_code}`n" "$url/objects/-1"'
    Show-Run 'curl.exe --cacert "$ca" --ssl-no-revoke --resolve $r443 -sS -w "`n%{http_code}`n" "$url/objects/99999999999999999999"'
    Show-Run 'curl.exe --cacert "$ca" --ssl-no-revoke --resolve $r443 -sS -o NUL -w "%{http_code}\n" "$url/objects/999999"'
    $out.Add(""); $out.Add("# SEC-05")
    Show-Run 'curl.exe --cacert "$ca" --ssl-no-revoke --resolve $r443 -sS -o NUL -w "%{http_code}\n" "$url/status"; "LASTEXITCODE=$LASTEXITCODE"'
    Show-Run 'curl.exe --cacert "$ca" --ssl-no-revoke --resolve $r443 -sv -o NUL "$url/status" 2>&1 | Select-String -Pattern "subject:|issuer:|expire date|SSL connection using|ALPN"'
    Show-Run 'curl.exe --ssl-no-revoke --resolve $r443 -sS -o NUL -w "%{http_code}\n" "$url/status"; "LASTEXITCODE=$LASTEXITCODE"'
    Show-Run 'curl.exe --cacert "$ca" --ssl-no-revoke --resolve "wrong.test:443:$ip" -sS -o NUL -w "%{http_code}\n" "https://wrong.test/status"; "LASTEXITCODE=$LASTEXITCODE"'
    Show-Run 'curl.exe --resolve $r80 -sS -o NUL -w "%{http_code} -> %{redirect_url}\n" "http://cloudapp.test/status"'
    $out.Add(""); $out.Add("# SEC-06а, взгляд снаружи")
    Show-Run 'foreach ($p in 443, 80, 8080, 8000, 5432, 9000) { "{0,5} {1}" -f $p, (Test-NetConnection $ip -Port $p -WarningAction SilentlyContinue).TcpTestSucceeded }'
}
elseif ($Stage -eq 'git') {
    Show-Run 'git rev-parse --short HEAD'
    Show-Run 'git ls-files -- ".env" "*/.env" "*.key" "*.pem" "*.p12"'
    Show-Run 'git ls-files -- "*.env*" "*secret*" "*.crt" "*.csr" "secrets/*"'
    Show-Run 'git status --short'
    Show-Run 'git check-ignore -v .env secrets/lab_db_password secrets/auth_secret'
    Show-Run 'git log --all --name-only --format= | Select-String -Pattern "(^|/)\.env$|secrets/|\.key$|\.pem$|\.p12$" | Sort-Object -Unique'
    Show-Run 'Select-String -Path .env.example -Pattern "^[A-Z_]+=" | ForEach-Object { ($_.Line -split "=")[0] }'
    Show-Run 'Select-String -Path deploy/compose.yaml -Pattern "secrets|_FILE|password" | ForEach-Object { $_.Line.Trim() }'
}
$out | Set-Content -Path $Log -Encoding UTF8
