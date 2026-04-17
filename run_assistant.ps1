param(
    [Parameter(Mandatory)][string]$Question,
    [string]$Version,
    [string]$Module,
    [int]$TopK = 5,
    [string]$ChunksFile = 'C:\trabajo\extraerAyuda\docs\chunks.jsonl',
    [string]$Model = 'gpt-4.1-mini'
)

if (-not (Test-Path $ChunksFile)) {
    throw "No encuentro $ChunksFile. Ejecutá chunk_docs.ps1 primero."
}

$apiKey = $env:OPENAI_API_KEY
if (-not $apiKey) {
    throw "Definí la variable OPENAI_API_KEY en esta sesión para poder llamar al modelo."
}

function Get-Tokens {
    param([string]$Text)
    return ($Text -split '[^\p{L}\p{Nd}]' | Where-Object { $_.Length -gt 2 })
}

$tokens = Get-Tokens $Question
if ($tokens.Count -eq 0) {
    throw "La pregunta debe tener al menos una palabra significativa."
}

Write-Host "Cargando chunks y buscando coincidencias..."
$top = New-Object System.Collections.Generic.List[object]

Get-Content -LiteralPath $ChunksFile | ForEach-Object {
    if ([string]::IsNullOrWhiteSpace($_)) { return }
    $chunk = $_ | ConvertFrom-Json
    if ($Version -and ($chunk.version -ne $Version)) { return }
    if ($Module -and ($chunk.module -notlike "$Module*")) { return }

    $score = 0
    foreach ($token in $tokens) {
        $regex = [regex]::Escape($token)
        $score += [regex]::Matches($chunk.text, $regex, [System.Text.RegularExpressions.RegexOptions]::IgnoreCase).Count
    }
    if ($score -eq 0) { return }
    $chunk | Add-Member -NotePropertyName score -NotePropertyValue $score
    $top.Add($chunk)
}

if ($top.Count -eq 0) {
    throw "No encontré chunks relevantes con los filtros indicados."
}

$context = $top | Sort-Object score -Descending | Select-Object -First $TopK

function Format-Context {
    param($Chunks)
    $index = 1
    $lines = foreach ($chunk in $Chunks) {
        "${index}. Proceso: $($chunk.process) | Versión: $($chunk.version) | Sección: $($chunk.section)`nFuente: $($chunk.source)`nTexto: $($chunk.text)`n"
        $index++
    }
    return ($lines -join "`n")
}

$contextText = Format-Context -Chunks $context

$systemPrompt = @"
Eres un asistente para usuarios de Nucleus RH. Respondé en español con pasos claros.
Usa esta plantilla:
Proceso: <nombre> (vX)
1. Paso...
Notas versión: (solo si aplica)
Fuente: ruta
Si el usuario no dio versión, inferí la mínima del contexto y mencionála.
No inventes datos fuera del contexto.
"@

$userPrompt = "Pregunta: $Question`n`nContexto disponible:`n$contextText"

$payload = @{ model = $Model; temperature = 0.2; messages = @(@{role='system';content=$systemPrompt}, @{role='user';content=$userPrompt}) }

Write-Host "Consultando al modelo $Model..."
$response = Invoke-RestMethod -Uri 'https://api.openai.com/v1/chat/completions' -Method Post -Headers @{ Authorization = "Bearer $apiKey" } -Body ($payload | ConvertTo-Json -Depth 6) -ContentType 'application/json'

$answer = $response.choices[0].message.content
Write-Host "--- Respuesta ---" -ForegroundColor Cyan
Write-Output $answer
