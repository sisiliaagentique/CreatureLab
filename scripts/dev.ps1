$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot "..\.venv\Scripts\python.exe") (Join-Path $PSScriptRoot "project.py") dev
if ($LASTEXITCODE -ne 0) { throw "CreatureLab dev failed ($LASTEXITCODE)." }
