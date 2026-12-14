$ErrorActionPreference = 'Stop'
$launcher = 'C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0\Start-Desktop-QQ.ps1'
$tokens = $null
$errors = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile($launcher, [ref]$tokens, [ref]$errors)
if ($errors.Count) { throw 'Launcher syntax failed' }
$functionAst = $ast.Find({param($node) $node -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $node.Name -eq 'Get-DesktopQQMainProcess'}, $true)
if (-not $functionAst) { throw 'Main-process detection function missing' }
Invoke-Expression $functionAst.Extent.Text
$fixture = @(
    [pscustomobject]@{ProcessId=100;ParentProcessId=200;ExecutablePath='D:\QQ.exe';CommandLine='"D:\QQ.exe"'},
    [pscustomobject]@{ProcessId=200;ParentProcessId=100;ExecutablePath='D:\QQ.exe';CommandLine='"D:\QQ.exe" --type=renderer'},
    [pscustomobject]@{ProcessId=300;ParentProcessId=100;ExecutablePath='D:\QQ.exe';CommandLine='"D:\QQ.exe" --type=gpu-process'},
    [pscustomobject]@{ProcessId=400;ParentProcessId=0;ExecutablePath='D:\QQ.exe';CommandLine=$null}
)
$matched = @(Get-DesktopQQMainProcess $fixture)
if ($matched.Count -ne 1 -or $matched[0].ProcessId -ne 100) { throw 'Reused parent PID regression failed' }
$two = @($fixture[0], [pscustomobject]@{ProcessId=500;ParentProcessId=0;ExecutablePath='D:\QQ.exe';CommandLine='"D:\QQ.exe" -q 1'})
if (@(Get-DesktopQQMainProcess $two).Count -ne 2) { throw 'Multiple sessions detection failed' }
function Main-Pids {
    @(Get-DesktopQQMainProcess @(Get-CimInstance Win32_Process | Where-Object {$_.ExecutablePath -eq 'D:\QQ.exe'}) | ForEach-Object {$_.ProcessId})
}
$before = @(Main-Pids)
if ($before.Count -ne 1) { throw 'Expected one existing desktop QQ session for repeat-launch check' }
for ($round = 1; $round -le 2; $round++) {
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $launcher
    if ($LASTEXITCODE -ne 0) { throw "Launcher round $round failed" }
    $after = @(Main-Pids)
    if ($after.Count -ne 1 -or $after[0] -ne $before[0]) { throw "Launcher round $round started another QQ session" }
    $loaded = @((Get-Process -Id $after[0]).Modules | Where-Object {$_.FileName -like '*notice-hub-v1.1.0\desktop-qq-framework\napiloader.dll'})
    if (-not $loaded.Count) { throw 'Framework module not loaded' }
    Write-Output "ROUND $round PASS: reused desktop QQ PID=$($after[0]); Framework loaded"
}
Write-Output 'PASS: syntax, reused-parent-PID regression, multiple-session detection, two live repeat launches'
