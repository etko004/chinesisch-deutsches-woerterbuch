$projectRoot = $PSScriptRoot
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    $python = Get-Command py -ErrorAction Stop
}
$pythonPath = $python.Source
$pythonw = Join-Path (Split-Path $pythonPath -Parent) "pythonw.exe"
if (Test-Path $pythonw) {
    $pythonPath = $pythonw
}
$desktop = [Environment]::GetFolderPath([Environment+SpecialFolder]::Desktop)
$shortcutPath = Join-Path $desktop "Chinesisch-deutsches Wörterbuch.lnk"
if (Test-Path $shortcutPath) {
    Remove-Item $shortcutPath -Force
}
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $pythonPath
$shortcut.Arguments = "-m woerterbuch --gui"
$shortcut.WorkingDirectory = $projectRoot
$shortcut.Description = "Chinesisch-deutsches Wörterbuch"
$iconPath = Join-Path $projectRoot "assets\orca.ico"
$shortcut.IconLocation = "$iconPath,0"
$shortcut.Save()
Write-Output "Desktop-Shortcut erstellt: $shortcutPath"
