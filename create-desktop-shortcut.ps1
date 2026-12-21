$projectRoot = $PSScriptRoot
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    $python = Get-Command py -ErrorAction Stop
}
$desktop = [Environment]::GetFolderPath([Environment+SpecialFolder]::Desktop)
$shortcutPath = Join-Path $desktop "Chinesisch-deutsches Wörterbuch.lnk"
$shortcut = $WScript.CreateObject("WScript.Shell").CreateShortcut($shortcutPath)
$shortcut.TargetPath = $python.Source
$shortcut.Arguments = "-m woerterbuch --gui"
$shortcut.WorkingDirectory = $projectRoot
$shortcut.Description = "Chinesisch-deutsches Wörterbuch"
$shortcut.Save()
Write-Output "Desktop-Shortcut erstellt: $shortcutPath"
