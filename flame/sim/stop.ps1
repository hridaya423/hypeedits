param([string]$m)
Get-CimInstance Win32_Process | Where-Object { $_.Name -like 'python*' -and $_.CommandLine -match 's_[a-z]+\.py' -and $_.CommandLine -match $m } | ForEach-Object { Write-Output ("stopping " + $_.ProcessId + " " + $_.CommandLine); Stop-Process -Id $_.ProcessId -Force }
