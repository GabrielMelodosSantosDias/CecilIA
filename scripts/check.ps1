param(
    [switch]$ComCobertura
)

$ErrorActionPreference = "Stop"
$Python = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    $Python = "python"
}

Write-Host "==> Compilando modulos Python"
& $Python -m compileall main.py config.py scraper core bot database scheduler tests
if ($LASTEXITCODE -ne 0) {
    throw "Falha na compilacao dos modulos."
}

Write-Host "==> Verificando consistencia com Ruff"
& $Python -m ruff check .
if ($LASTEXITCODE -ne 0) {
    throw "Falha na verificacao Ruff."
}

if ($ComCobertura) {
    Write-Host "==> Executando testes com cobertura"
    & $Python -m pytest --cov --cov-config=pyproject.toml --cov-report=term-missing
    if ($LASTEXITCODE -ne 0) {
        throw "Falha na execucao dos testes com cobertura."
    }
}
else {
    Write-Host "==> Executando testes"
    & $Python -m pytest
    if ($LASTEXITCODE -ne 0) {
        throw "Falha na execucao dos testes."
    }
}

Write-Host "==> Validacao concluida com sucesso"
