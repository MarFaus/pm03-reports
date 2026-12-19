# ЛР 52, задание 2: два запроса чтения без токена с фиксацией времени UTC
param([string]$Log)
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$out = New-Object System.Collections.Generic.List[string]
function Show-Run([string]$cmd) {
    $out.Add(""); $out.Add("PS> $cmd")
    $res = Invoke-Expression $cmd 2>&1 | ForEach-Object { "$_" } | Out-String -Width 200
    foreach ($l in ($res -split "`r?`n")) { if ($l.Trim()) { $out.Add($l.TrimEnd()) } }
}
$ip = [regex]::Match((wsl -d Ubuntu-22.04 -- ip -4 -o addr show eth0 | Out-String), 'inet (\d+\.\d+\.\d+\.\d+)').Groups[1].Value
$url = "https://cloudapp.test"; $ca = "$env:USERPROFILE\Downloads\cloudapp-lab-ca.crt"; $r443 = "cloudapp.test:443:$ip"
$out.Add('PS> $url = "https://cloudapp.test"'); $out.Add('PS> $ca = "$env:USERPROFILE\Downloads\cloudapp-lab-ca.crt"')
$out.Add('PS> $r443 = "cloudapp.test:443:' + $ip + '"   # hosts не изменялся')
Show-Run '(Get-Date).ToUniversalTime().ToString("o")'
Show-Run 'curl.exe --cacert "$ca" --ssl-no-revoke --resolve $r443 -sS -o NUL -w "%{http_code}\n" "$url/status"'
Show-Run '(Get-Date).ToUniversalTime().ToString("o")'
Show-Run 'curl.exe --cacert "$ca" --ssl-no-revoke --resolve $r443 -sS -o NUL -w "%{http_code}\n" "$url/auth/me"'
Show-Run '(Get-Date).ToUniversalTime().ToString("o")'
$out | Set-Content -Path $Log -Encoding UTF8
