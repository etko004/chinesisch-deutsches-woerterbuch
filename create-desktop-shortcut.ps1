$projectRoot = $PSScriptRoot
$batchPath = Join-Path $projectRoot "start-woerterbuch.bat"
$desktop = [Environment]::GetFolderPath([Environment+SpecialFolder]::Desktop)
$shortcutPath = Join-Path $desktop "Chinesisch-deutsches Wörterbuch.lnk"
$shortcut = $WScript.CreateObject("WScript.Shell").CreateShortcut($shortcutPath)
$shortcut.TargetPath = $batchPath
$shortcut.WorkingDirectory = $projectRoot
$shortcut.Description = "Chinesisch-deutsches Wörterbuch"
$shortcut.Save()
Write-Output "Desktop-Shortcut erstellt: $shortcutPath"
