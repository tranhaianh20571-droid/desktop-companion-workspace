param([Parameter(Mandatory=$true)][string]$ArchivePath)
$ErrorActionPreference = 'Stop'
$expectedHash = '8b73842504be6748d6a458c066b84cfc4da7d945363fce9bc48c3bed134cced8'
$archive = Get-Item -LiteralPath $ArchivePath
$actualHash = (Get-FileHash -LiteralPath $archive.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
if ($actualHash -ne $expectedHash) { throw 'Release archive SHA-256 does not match GitHub release metadata.' }
$installPath = Join-Path $env:LOCALAPPDATA 'Programs\notice-hub-v1.1.0'
if (Test-Path -LiteralPath $installPath) { throw 'Installation destination already exists; refusing to overwrite.' }
Add-Type -AssemblyName System.IO.Compression.FileSystem
$zip = [System.IO.Compression.ZipFile]::OpenRead($archive.FullName)
try {
    $root = [System.IO.Path]::GetFullPath($installPath) + [System.IO.Path]::DirectorySeparatorChar
    foreach ($entry in $zip.Entries) {
        $destination = [System.IO.Path]::GetFullPath((Join-Path $installPath $entry.FullName))
        if (-not $destination.StartsWith($root, [StringComparison]::OrdinalIgnoreCase)) { throw 'Unsafe archive entry.' }
        if ($entry.FullName -match '(^|[/\\])\.env$') { throw 'Archive unexpectedly contains an environment file.' }
    }
} finally { $zip.Dispose() }
New-Item -ItemType Directory -Path $installPath | Out-Null
Expand-Archive -LiteralPath $archive.FullName -DestinationPath $installPath
$launcher = Join-Path $installPath 'QQ-Notice-Hub.exe'
$service = Join-Path $installPath 'qq-live-digest.exe'
if (-not (Test-Path -LiteralPath $launcher) -or -not (Test-Path -LiteralPath $service)) { throw 'Release executable missing.' }
function New-LocalToken {
    $bytes = New-Object byte[] 32
    $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
    try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
    return [Convert]::ToBase64String($bytes).TrimEnd('=').Replace('+','-').Replace('/','_')
}
$webToken = New-LocalToken
$onebotToken = New-LocalToken
$config = @"
# Configured locally. No group content is sent to cloud services.
QQ_DIGEST_WEB=1
QQ_DIGEST_WEB_HOST=127.0.0.1
QQ_DIGEST_WEB_PORT=8766
QQ_DIGEST_WEB_TOKEN=$webToken
QQ_DIGEST_ONEBOT_ENABLED=1
QQ_DIGEST_ONEBOT_HOST=127.0.0.1
QQ_DIGEST_ONEBOT_PORT=8765
QQ_DIGEST_ONEBOT_TOKEN=$onebotToken
QQ_DIGEST_OFFICIAL_BOT_ENABLED=0
QQ_DIGEST_NAPCAT_API_TOKEN=
QQ_DIGEST_NAPCAT_API_URL=http://127.0.0.1:3001
QQ_DIGEST_NAPCAT_QR_PATH=
QQ_DIGEST_GROUPS=
QQ_DIGEST_GROUP_ALIASES=
QQ_DIGEST_LLM=0
QQ_DIGEST_LLM_BACKEND=openai
QQ_DIGEST_LLM_MODEL=
QQ_DIGEST_LLM_ENDPOINT=
QQ_DIGEST_LLM_API_KEY=
QQ_DIGEST_VISION=0
QQ_DIGEST_HOSTING_QUIT_QQ=0
QQ_DIGEST_HOSTING_RESTORE_QQ=0
QQ_DIGEST_QUIT_RESTORE_QQ=0
QQ_DIGEST_HOSTING_AUTO_ON_START=0
QQ_DIGEST_AUTOSTART=0
NOTICEHUB_DINGTALK_ENABLED=0
NOTICEHUB_DINGTALK_GROUP_WHITELIST=
NOTICEHUB_WECHAT_ENABLED=0
NOTICEHUB_WECHAT_GROUP_WHITELIST=
NOTICEHUB_WECHAT_GROUP_ALIASES=
NOTICEHUB_WECHAT_SCAN_INTERVAL_SECONDS=300
QQ_DIGEST_DATA_DIR=$installPath\data
QQ_DIGEST_LOG_DIR=$installPath\logs
"@
[IO.File]::WriteAllText((Join-Path $installPath '.env'), $config, (New-Object Text.UTF8Encoding($false)))
$userSid = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
& icacls.exe (Join-Path $installPath '.env') /inheritance:r /grant:r "*${userSid}:(F)" '*S-1-5-18:(F)' | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'Could not restrict environment-file permissions.' }
$desktop = [Environment]::GetFolderPath('Desktop')
$shortcutPath = Join-Path $desktop 'notice-hub.lnk'
$shortcutCreated = $false
if (-not (Test-Path -LiteralPath $shortcutPath)) {
    $shell = New-Object -ComObject WScript.Shell
    $shortcut = $shell.CreateShortcut($shortcutPath)
    $shortcut.TargetPath = $launcher
    $shortcut.WorkingDirectory = $installPath
    $shortcut.IconLocation = "$launcher,0"
    $shortcut.Description = 'notice-hub'
    $shortcut.Save()
    $shortcutCreated = $true
}
[pscustomobject]@{ InstallPath=$installPath; ArchiveHash=$actualHash; LauncherBytes=(Get-Item $launcher).Length; ServiceBytes=(Get-Item $service).Length; ShortcutCreated=$shortcutCreated } | ConvertTo-Json
