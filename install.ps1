# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT

<#
.SYNOPSIS
    Installs Mazin Engineering Standard (MES) v3.6 CLI wrappers, MES_HOME, and Antigravity plugin on Windows.
#>
$ErrorActionPreference = 'Stop'

$MesHome = (Resolve-Path $PSScriptRoot).Path
$PyCmd = Get-Command python -ErrorAction SilentlyContinue
if (-not $PyCmd) {
    throw 'Python 3.10+ is required on PATH.'
}
$PyExe = $PyCmd.Source
& $PyExe -c "import sys; assert sys.version_info >= (3, 10), 'MES requires Python 3.10+'"

# 1. Install portable CLI wrappers into $HOME\.local\share\mes-bin
$BinDir = Join-Path $HOME '.local\share\mes-bin'
New-Item -ItemType Directory -Path $BinDir -Force | Out-Null

$MesCmd = "@echo off`r`nsetlocal`r`nset `"MES_HOME=$MesHome`"`r`n`"$PyExe`" -X utf8 `"$MesHome\scripts\mes.py`" %*`r`nexit /b %ERRORLEVEL%`r`n"
$InitCmd = "@echo off`r`nsetlocal`r`nset `"MES_HOME=$MesHome`"`r`nset `"PYTHONPATH=$MesHome;%PYTHONPATH%`"`r`n`"$PyExe`" -X utf8 -m mes_cli.init_cli %*`r`nexit /b %ERRORLEVEL%`r`n"
$ValCmd = "@echo off`r`nsetlocal`r`n`"$PyExe`" -X utf8 `"$MesHome\scripts\mes_validate.py`" %*`r`nexit /b %ERRORLEVEL%`r`n"

[System.IO.File]::WriteAllText((Join-Path $BinDir 'mes.cmd'), $MesCmd, [System.Text.Encoding]::ASCII)
[System.IO.File]::WriteAllText((Join-Path $BinDir 'mazin-mes.cmd'), $MesCmd, [System.Text.Encoding]::ASCII)
[System.IO.File]::WriteAllText((Join-Path $BinDir 'mes-init.cmd'), $InitCmd, [System.Text.Encoding]::ASCII)
[System.IO.File]::WriteAllText((Join-Path $BinDir 'mes-validate.cmd'), $ValCmd, [System.Text.Encoding]::ASCII)

$MesSh = "#!/usr/bin/env bash`nset -euo pipefail`nexec python -X utf8 `"$($MesHome -replace '\\','/')/scripts/mes.py`" `"`$@`"`n"
$ValSh = "#!/usr/bin/env bash`nset -euo pipefail`nexec python -X utf8 `"$($MesHome -replace '\\','/')/scripts/mes_validate.py`" `"`$@`"`n"
[System.IO.File]::WriteAllText((Join-Path $BinDir 'mes'), $MesSh, (New-Object System.Text.UTF8Encoding($false)))
[System.IO.File]::WriteAllText((Join-Path $BinDir 'mazin-mes'), $MesSh, (New-Object System.Text.UTF8Encoding($false)))
[System.IO.File]::WriteAllText((Join-Path $BinDir 'mes-validate'), $ValSh, (New-Object System.Text.UTF8Encoding($false)))

# 2. Set User MES_HOME and update User PATH
[Environment]::SetEnvironmentVariable('MES_HOME', $MesHome, 'User')
$UserPath = [Environment]::GetEnvironmentVariable('Path', 'User')
$Parts = @()
if ($UserPath) { $Parts = $UserPath -split ';' | Where-Object { $_ -ne '' } }
if ($Parts -notcontains $BinDir) {
    [Environment]::SetEnvironmentVariable('Path', (($Parts + $BinDir) -join ';'), 'User')
}

# 3. Install Antigravity plugin if ~/.gemini/config exists (or create plugins dir)
$PluginSrc = Join-Path $MesHome 'antigravity-plugin\mazin-engineering-standard'
$PluginDst = Join-Path $HOME '.gemini\config\plugins\mazin-engineering-standard'
if (Test-Path $PluginSrc) {
    New-Item -ItemType Directory -Path $PluginDst -Force | Out-Null
    Copy-Item (Join-Path $PluginSrc '*') -Destination $PluginDst -Recurse -Force
    Write-Host "Installed Antigravity plugin to: $PluginDst"
}

Write-Host "MES_HOME=$MesHome"
Write-Host "CLI wrappers installed to: $BinDir"
Write-Host 'Open a new terminal and run: mes doctor'
