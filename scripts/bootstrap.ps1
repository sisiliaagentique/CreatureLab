$ErrorActionPreference = 'Stop'
py -3.12 (Join-Path $PSScriptRoot "project.py") bootstrap
if ($LASTEXITCODE -ne 0) { throw "CreatureLab bootstrap failed ($LASTEXITCODE)." }
