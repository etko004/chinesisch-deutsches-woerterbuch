$projectRoot = $PSScriptRoot
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    $python = Get-Command py -ErrorAction Stop
}
$desktop = [Environment]::GetFolderPath([Environment+SpecialFolder]::Desktop)
$shortcutPath = Join-Path $desktop "Chinesisch-deutsches Wörterbuch.lnk"
if (Test-Path $shortcutPath) {
    Remove-Item $shortcutPath -Force
}
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $python.Source
$shortcut.Arguments = "-m woerterbuch --gui"
$shortcut.WorkingDirectory = $projectRoot
$shortcut.Description = "Chinesisch-deutsches Wörterbuch"
$shortcut.Save()
Write-Output "Desktop-Shortcut erstellt: $shortcutPath"
