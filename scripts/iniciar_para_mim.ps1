param(
    [string]$Comando = ""
)

$ErrorActionPreference = "Stop"

$env:FONTE_DADOS = "portal"
$env:MODO_SIMULADO = "false"
$env:CANAL_SAIDA = "whatsapp_web"
$env:SIMULAR_ENVIO = "false"
$env:MODO_EXECUCAO = "once"
$env:SCHEDULER_ENABLED = "false"
$env:DESTINATARIOS_EXTRA = ""
$env:DESTINATARIOS_GRUPOS = ""
$env:HEADLESS = "false"

if ($Comando) {
    & ".\.venv\Scripts\python.exe" "main.py" "comando" $Comando
}
else {
    & ".\.venv\Scripts\python.exe" "main.py" "interativo"
}
