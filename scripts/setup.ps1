$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
$python = Join-Path $PWD '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    & python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Could not create .venv with python.' }
}
& $python -c "import sys; assert sys.prefix != sys.base_prefix and sys.version_info >= (3, 13)"
if ($LASTEXITCODE -ne 0) { throw 'Use Python 3.13+ in .venv.' }
& $python -m pip install --disable-pip-version-check -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Could not install dependencies.' }
& $python -m pip check
if ($LASTEXITCODE -ne 0) { throw 'Dependency check failed.' }
& $python -c "import reportlab, pdfplumber, pypdfium2, PIL"
if ($LASTEXITCODE -ne 0) { throw 'PDF package import failed.' }
