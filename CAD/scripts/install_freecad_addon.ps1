# Install the neka-nat FreeCADMCP addon into the current user's FreeCAD Mod folder.
# Does not install FreeCAD or uv. Safe to re-run.

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Src = Join-Path $Root "vendor\FreeCADMCP"

if (-not (Test-Path (Join-Path $Src "InitGui.py"))) {
    throw "Addon source missing: $Src\InitGui.py"
}

$candidates = @(
    (Join-Path $env:APPDATA "FreeCAD\v1-1\Mod"),
    (Join-Path $env:APPDATA "FreeCAD\Mod")
)
$ModDir = $candidates | Where-Object { Test-Path (Split-Path $_) } | Select-Object -First 1
if (-not $ModDir) {
    $ModDir = Join-Path $env:APPDATA "FreeCAD\Mod"
    Write-Host "FreeCAD user folder not found. Copying to $ModDir"
}

New-Item -ItemType Directory -Force -Path $ModDir | Out-Null
$Dest = Join-Path $ModDir "FreeCADMCP"
if (Test-Path $Dest) {
    Remove-Item -Recurse -Force $Dest
}
Copy-Item -Recurse $Src $Dest

if (-not (Test-Path (Join-Path $Dest "InitGui.py"))) {
    throw "Install failed: $Dest\InitGui.py is missing"
}

Write-Host "Installed FreeCADMCP to $Dest"
Write-Host "Next: start FreeCAD, select workbench MCP Addon, click Start RPC Server."
Write-Host "RPC default: 127.0.0.1:9875"
