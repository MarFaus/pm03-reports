# ЛР 49: этапы на Windows-клиенте. Печатает "PS> команда" и реальный вывод.
#   -Stage setup | run | check   (run: -Name P1 -Users 1 -Time 30s [-File tests/load/locustfile.py])
param([string]$Stage, [string]$Log, [string]$Name, [int]$Users = 1, [string]$Time = "30s",
      [string]$File = "tests/load/locustfile.py")
$ErrorActionPreference = 'Continue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$env:PYTHONIOENCODING = 'utf-8'
$out = New-Object System.Collections.Generic.List[string]
function Show-Run([string]$cmd) {
    $out.Add(""); $out.Add("PS> $cmd")
    $res = Invoke-Expression $cmd 2>&1 | ForEach-Object { "$_" } | Out-String -Width 200
    foreach ($l in ($res -split "`r?`n")) { $out.Add($l.TrimEnd()) }
    while ($out.Count -gt 0 -and $out[$out.Count-1] -eq "") { $out.RemoveAt($out.Count-1) }
}
$vmIp = [regex]::Match((wsl -d Ubuntu-22.04 -- ip -4 -o addr show eth0 | Out-String), 'inet (\d+\.\d+\.\d+\.\d+)').Groups[1].Value
$env:CLOUDAPP_URL = "https://cloudapp.test"
$env:CLOUDAPP_CA = "$env:USERPROFILE\Downloads\cloudapp-lab-ca.crt"
$env:CLOUDAPP_RESOLVE = $vmIp

if ($Stage -eq 'setup') {
    Show-Run 'Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"'
    Show-Run 'git rev-parse --short HEAD'
    Show-Run '(Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors | Format-List | Out-String).Trim()'
    Show-Run '"RAM, ГБ: {0:N1}" -f ((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB)'
    $out.Add(""); $out.Add('PS> $env:CLOUDAPP_URL = "https://cloudapp.test"')
    $out.Add('PS> $env:CLOUDAPP_CA = "$env:USERPROFILE\Downloads\cloudapp-lab-ca.crt"')
    $out.Add('PS> $env:CLOUDAPP_RESOLVE = "' + $vmIp + '"   # hosts не изменялся')
    Show-Run 'Test-Path $env:CLOUDAPP_CA'
    Show-Run '.\.venv-test\Scripts\python.exe -m pytest tests/test_lr48_api.py::test_tc001_status -q'
    Show-Run '.\.venv-test\Scripts\python.exe -m pip install -q locust'
    Show-Run '.\.venv-test\Scripts\python.exe -m pip show locust | Select-String -Pattern "^(Name|Version|Requires):"'
    Show-Run 'New-Item -ItemType Directory -Force tests/load | Select-Object Name'
    Show-Run 'New-Item -ItemType Directory -Force docs/testing/load-results | Select-Object Name'
}
elseif ($Stage -eq 'run') {
    $locust = ".\.venv-test\Scripts\locust.exe"
    $cfg = @("-f", $File, "--host", $env:CLOUDAPP_URL, "--headless", "-r", "1", "--stop-timeout", "5s")
    $dir = "docs/testing/load-results"
    $out.Add(""); $out.Add("# " + (Get-Date -Format "HH:mm:ss") + " старт $Name")
    $out.Add("PS> & `$locust @cfg -u $Users -t $Time --csv `"`$dir/$Name`"")
    $res = & $locust @cfg -u $Users -t $Time --csv "$dir/$Name" 2>&1 | ForEach-Object { "$_" }
    foreach ($l in $res) { if ($l -eq "System.Management.Automation.RemoteException") { $l = "" }; $out.Add($l.TrimEnd()) }
    $out.Add("# " + (Get-Date -Format "HH:mm:ss") + " конец $Name, код выхода $LASTEXITCODE")
}
elseif ($Stage -eq 'check') {
    Show-Run '.\.venv-test\Scripts\python.exe -m pytest tests/test_lr48_api.py::test_tc001_status -q'
}
$out | Set-Content -Path $Log -Encoding UTF8
