param(
    [string]$ChunksFile = 'C:\trabajo\extraerAyuda\docs\chunks.jsonl',
    [string]$OutputFile = 'C:\trabajo\extraerAyuda\docs\embeddings.jsonl',
    [string]$Model = 'text-embedding-3-large',
    [int]$BatchSize = 50
)

if (-not (Test-Path $ChunksFile)) {
    throw "Chunks file not found: $ChunksFile"
}

$apiKey = $env:OPENAI_API_KEY
if (-not $apiKey) {
    throw "Set OPENAI_API_KEY in the session before running this script."
}

if (Test-Path $OutputFile) {
    Remove-Item $OutputFile
}


function Invoke-Embedding {
    param(
        [Parameter(Mandatory)][Array]$Batch,
        [ref]$LineNumber,
        [Parameter(Mandatory)][System.IO.StreamWriter]$Writer,
        [Parameter(Mandatory)][string]$Uri,
        [Parameter(Mandatory)][hashtable]$Headers
    )

    $payload = @{ model = $Model; input = $Batch.text }
    $body = $payload | ConvertTo-Json -Depth 5
    $response = Invoke-RestMethod -Uri $Uri -Method Post -Headers $Headers -Body $body -ContentType 'application/json'
    for ($i = 0; $i -lt $response.data.Count; $i++) {
        $embedding = $response.data[$i].embedding
        $record = [ordered]@{
            id = ($LineNumber.Value)
            vector = $embedding
            version = $Batch[$i].version
            module = $Batch[$i].module
            process = $Batch[$i].process
            section = $Batch[$i].section
            chunk_index = $Batch[$i].chunk_index
            text = $Batch[$i].text
            source = $Batch[$i].source
        }
        $LineNumber.Value++
        $Writer.WriteLine(($record | ConvertTo-Json -Depth 6 -Compress))
    }
}

$headers = @{ Authorization = "Bearer $apiKey" }
$uri = 'https://api.openai.com/v1/embeddings'
$writer = New-Object System.IO.StreamWriter($OutputFile, $false, [System.Text.Encoding]::UTF8)

try {
    $buffer = @()
    $lineNumber = 0
    Get-Content -LiteralPath $ChunksFile | ForEach-Object {
        $line = $_
        if ([string]::IsNullOrWhiteSpace($line)) { return }
        $buffer += $line | ConvertFrom-Json
        if ($buffer.Count -ge $BatchSize) {
            Invoke-Embedding -Batch $buffer -LineNumber ([ref]$lineNumber) -Writer $writer -Uri $uri -Headers $headers
            $buffer = @()
        }
    }
    if ($buffer.Count -gt 0) {
        Invoke-Embedding -Batch $buffer -LineNumber ([ref]$lineNumber) -Writer $writer -Uri $uri -Headers $headers
    }
}
finally {
    $writer.Dispose()
}


function Invoke-Embedding {
    param(
        [Parameter(Mandatory)][Array]$Batch,
        [ref]$LineNumber
    )

    $payload = @{ model = $Model; input = $Batch.text }
    $body = $payload | ConvertTo-Json -Depth 5
    $response = Invoke-RestMethod -Uri $uri -Method Post -Headers $headers -Body $body -ContentType 'application/json'
    for ($i = 0; $i -lt $response.data.Count; $i++) {
        $embedding = $response.data[$i].embedding
        $record = [ordered]@{
            id = ($LineNumber.Value)
            vector = $embedding
            version = $Batch[$i].version
            module = $Batch[$i].module
            process = $Batch[$i].process
            section = $Batch[$i].section
            chunk_index = $Batch[$i].chunk_index
            text = $Batch[$i].text
            source = $Batch[$i].source
        }
        $LineNumber.Value++
        $writer.WriteLine(($record | ConvertTo-Json -Depth 6 -Compress))
    }
}
