param([string]$m)
if ($m -notmatch '^out/[a-z0-9]+-') { Write-Output 'give the output name, like out/f1-1440-2399'; exit 1 }
Get-CimInstance Win32_Process | Where-Object { $_.Name -like 'strobe*' -and $_.CommandLine -match 'aivideo-singularity/hf8' -and $_.CommandLine -match $m } | ForEach-Object { Write-Output ("stopping " + $_.ProcessId + " " + $_.CommandLine); Stop-Process -Id $_.ProcessId -Force }
