$ErrorActionPreference='Stop'
$installPath=Join-Path $env:LOCALAPPDATA 'Programs\notice-hub-v1.1.0'
$launcher=Join-Path $installPath 'QQ-Notice-Hub.exe'
if(-not(Test-Path -LiteralPath $launcher)){throw 'Launcher not found'}
$desktop=[Environment]::GetFolderPath('Desktop')
$shortcutPath=Join-Path $desktop 'notice-hub.lnk'
if(Test-Path -LiteralPath $shortcutPath){throw 'Shortcut already exists; not overwriting'}
$shell=New-Object -ComObject WScript.Shell
$shortcut=$shell.CreateShortcut($shortcutPath)
$shortcut.TargetPath=$launcher
$shortcut.WorkingDirectory=$installPath
$shortcut.IconLocation="$launcher,0"
$shortcut.Description='notice-hub'
$shortcut.Save()
[pscustomobject]@{Shortcut=$shortcutPath;Exists=(Test-Path -LiteralPath $shortcutPath)}|ConvertTo-Json
