$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot "..\.venv\Scripts\python.exe") (Join-Path $PSScriptRoot "project.py") build
if ($LASTEXITCODE -ne 0) { throw "CreatureLab build failed ($LASTEXITCODE)." }
