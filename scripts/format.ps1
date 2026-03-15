$ErrorActionPreference = "Stop"
$Python = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    $Python = "python"
}

Write-Host "==> Aplicando formatacao de codigo com Ruff"
& $Python -m ruff check . --fix
if ($LASTEXITCODE -ne 0) {
    throw "Falha ao aplicar correcoes Ruff."
}
& $Python -m ruff format .
if ($LASTEXITCODE -ne 0) {
    throw "Falha na formatacao Ruff."
}

Write-Host "==> Formatacao concluida"
