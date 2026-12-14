$ErrorActionPreference = 'Stop'
$install = 'C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0'
$desktop = [Environment]::GetFolderPath('Desktop')
$linkPath = Join-Path $desktop 'QQ + notice-hub.lnk'
if (Test-Path -LiteralPath $linkPath) { throw 'New desktop shortcut already exists; refusing to overwrite' }
$shell = New-Object -ComObject WScript.Shell
$link = $shell.CreateShortcut($linkPath)
$link.TargetPath = "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe"
$link.Arguments = '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "' + "$install\Start-Desktop-QQ.ps1" + '"'
$link.WorkingDirectory = $install
$link.IconLocation = 'D:\QQ.exe,0'
$link.Description = 'Desktop QQ with Framework listener and NoticeHub; reuse one QQ session.'
$link.Save()
$saved = $shell.CreateShortcut($linkPath)
if ($saved.TargetPath -ne $link.TargetPath -or $saved.Arguments -ne $link.Arguments) { throw 'Shortcut verification failed' }
Write-Output "Created and verified: $linkPath"
$oldEngine = Join-Path $install 'data\napcat'
$disabledEngine = Join-Path $install 'disabled-shell-backup-20261117'
if ((Test-Path $oldEngine) -and -not (Test-Path $disabledEngine)) {
    Move-Item -LiteralPath $oldEngine -Destination $disabledEngine
    Write-Output 'Preserved Shell engine outside automatic discovery path'
}
