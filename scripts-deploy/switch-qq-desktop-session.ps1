$ErrorActionPreference = 'Stop'
$desktopInstall = 'C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0'
$framework = Join-Path $desktopInstall 'desktop-qq-framework'
$backup = Join-Path $desktopInstall 'desktop-qq-backup-20261117'
$currentUser = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
& icacls.exe $backup /inheritance:r /grant:r "${currentUser}:(OI)(CI)F" 'SYSTEM:(OI)(CI)F' | Out-Null
& icacls.exe (Join-Path $framework 'config') /inheritance:r /grant:r "${currentUser}:(OI)(CI)F" 'SYSTEM:(OI)(CI)F' | Out-Null
$engine = Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -eq "$desktopInstall\data\napcat\NapCatWinBootMain.exe" }
foreach ($process in $engine) {
    & taskkill.exe /PID $process.ProcessId /T /F | Out-Null
    Write-Output "Stopped managed Shell engine pid=$($process.ProcessId)"
}
$qqRows = @(Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -eq 'D:\QQ.exe' })
$qqIds = @($qqRows.ProcessId)
$qqRoots = @($qqRows | Where-Object { $_.ParentProcessId -notin $qqIds })
foreach ($process in $qqRoots) {
    & taskkill.exe /PID $process.ProcessId /T /F | Out-Null
    Write-Output "Restarting authorized desktop QQ pid=$($process.ProcessId)"
}
$left = @(Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -eq 'D:\QQ.exe' })
if ($left.Count) { throw 'QQ is still running; not starting a second desktop session' }
