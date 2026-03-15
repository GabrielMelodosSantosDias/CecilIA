$ErrorActionPreference = "Stop"
$Python = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    $Python = "python"
}

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    $gitPadrao = "C:\Program Files\Git\cmd"
    if (Test-Path "$gitPadrao\git.exe") {
        $env:Path = "$gitPadrao;$env:Path"
    }
}

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "Git nao encontrado no PATH. Instale o Git para usar pre-commit."
}

if (-not (Test-Path ".git")) {
    throw "Repositorio Git nao encontrado nesta pasta."
}

Write-Host "==> Instalando hooks pre-commit no repositorio"
& $Python -m pre_commit install
if ($LASTEXITCODE -ne 0) {
    throw "Falha ao instalar hooks pre-commit."
}

Write-Host "==> Executando hooks em todos os arquivos"
& $Python -m pre_commit run --all-files
if ($LASTEXITCODE -ne 0) {
    throw "Falha na execucao dos hooks pre-commit."
}

Write-Host "==> Pre-commit configurado com sucesso"
