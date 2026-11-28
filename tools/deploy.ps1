<#
.SYNOPSIS
  Deploys (or removes) Smart Sort mod folders into the UE4SS Mods directory.

.DESCRIPTION
  Copies mod\SmartSort (and optionally tools\discovery\SmartSortDiscovery) into
  <Win64>\ue4ss\Mods\. Loading is enabled through each mod's own enabled.txt, so the
  shared mods.txt is never edited.

  Safety rules:
  - Refuses to run while the game is running.
  - Only touches folders that carry the .smartsort-deployed marker written by this script;
    an unmarked folder with the same name is treated as third-party and left alone.
  - Never writes outside the target mod folders. Never touches saves or game files.

.EXAMPLE
  .\tools\deploy.ps1                 # deploy SmartSort
  .\tools\deploy.ps1 -Discovery      # deploy SmartSort + read-only discovery mod
  .\tools\deploy.ps1 -Uninstall      # remove what this script deployed
  .\tools\deploy.ps1 -WhatIf         # show what would happen
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [string]$GameWin64 = 'C:\Program Files (x86)\Steam\steamapps\common\SurrounDead\SurrounDead\Binaries\Win64',
    [switch]$Discovery,
    [switch]$Uninstall
)

$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
$modsDir = Join-Path $GameWin64 'ue4ss\Mods'
$marker = '.smartsort-deployed'

if (-not (Test-Path (Join-Path $GameWin64 'dwmapi.dll')) -or -not (Test-Path $modsDir)) {
    throw "UE4SS not found under '$GameWin64' (expected dwmapi.dll and ue4ss\Mods)."
}
if (Get-Process -Name 'SurrounDead*' -ErrorAction SilentlyContinue) {
    throw 'SurrounDead is running. Close the game before deploying.'
}

$mods = @(@{ Name = 'SmartSort'; Source = Join-Path $repo 'mod\SmartSort' })
if ($Discovery -or $Uninstall) {
    $mods += @{ Name = 'SmartSortDiscovery'; Source = Join-Path $repo 'tools\discovery\SmartSortDiscovery' }
}

foreach ($m in $mods) {
    $target = Join-Path $modsDir $m.Name
    $ours = Test-Path (Join-Path $target $marker)

    if ((Test-Path $target) -and -not $ours) {
        Write-Warning "'$target' exists but was not deployed by this script; skipping."
        continue
    }

    if ($Uninstall) {
        if ($ours -and $PSCmdlet.ShouldProcess($target, 'Remove')) {
            Remove-Item $target -Recurse -Force
            Write-Host "Removed $target"
        }
        continue
    }

    if (-not (Test-Path (Join-Path $m.Source 'Scripts\main.lua'))) {
        throw "Source '$($m.Source)' has no Scripts\main.lua."
    }
    if ($PSCmdlet.ShouldProcess($target, "Deploy from $($m.Source)")) {
        if ($ours) { Remove-Item $target -Recurse -Force }
        Copy-Item $m.Source $target -Recurse
        Set-Content -Path (Join-Path $target $marker) -Value "Deployed by tools\deploy.ps1 at $(Get-Date -Format o)" -Encoding utf8
        Write-Host "Deployed $($m.Name) -> $target"
    }
}
