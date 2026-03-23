param(
    [string]$Horarios = "17:00",
    [string]$Canal = "terminal",
    [string]$Fonte = "portal",
    [switch]$Simulacao
)

$ErrorActionPreference = "Stop"

Write-Host "Iniciando CecilIA em modo automatico..."
Write-Host "Fonte: $Fonte | Canal: $Canal | Horarios: $Horarios | Simulacao: $($Simulacao.IsPresent)"

$env:MODO_EXECUCAO = "scheduler"
$env:SCHEDULER_ENABLED = "true"
$env:HORARIOS_AGENDADOS = $Horarios
$env:FONTE_DADOS = $Fonte
$env:CANAL_SAIDA = $Canal
$env:MODO_SIMULADO = if ($Fonte -eq "mock") { "true" } else { "false" }
$env:SIMULAR_ENVIO = if ($Simulacao.IsPresent) { "true" } else { "false" }

if ($Canal -eq "whatsapp_web" -and -not $Simulacao.IsPresent) {
    $env:HEADLESS = "false"
}

& ".\.venv\Scripts\python.exe" "main.py"
