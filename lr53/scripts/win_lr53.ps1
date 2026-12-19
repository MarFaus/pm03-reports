# ЛР 53: два запроса чтения без токена
param([string]$Log)
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$ip = [regex]::Match((wsl -d Ubuntu-22.04 -- ip -4 -o addr show eth0 | Out-String), 'inet (\d+\.\d+\.\d+\.\d+)').Groups[1].Value
$url = "https://cloudapp.test"; $ca = "$env:USERPROFILE\Downloads\cloudapp-lab-ca.crt"; $r443 = "cloudapp.test:443:$ip"
$out = @('PS> $url = "https://cloudapp.test"', 'PS> $ca = "$env:USERPROFILE\Downloads\cloudapp-lab-ca.crt"', ('PS> $r443 = "cloudapp.test:443:' + $ip + '"'))
$out += ""; $out += 'PS> (Get-Date).ToUniversalTime().ToString("o")'; $out += (Get-Date).ToUniversalTime().ToString("o")
$out += ""; $out += 'PS> curl.exe --cacert "$ca" --ssl-no-revoke --resolve $r443 -sS -o NUL -w "%{http_code}\n" "$url/status"'
$out += (curl.exe --cacert "$ca" --ssl-no-revoke --resolve $r443 -sS -o NUL -w "%{http_code}\n" "$url/status")
$out += ""; $out += 'PS> curl.exe --cacert "$ca" --ssl-no-revoke --resolve $r443 -sS -o NUL -w "%{http_code}\n" "$url/auth/me"'
$out += (curl.exe --cacert "$ca" --ssl-no-revoke --resolve $r443 -sS -o NUL -w "%{http_code}\n" "$url/auth/me")
$out | Set-Content -Path $Log -Encoding UTF8
