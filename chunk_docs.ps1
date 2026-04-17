param(
    [string]$DocRoot = 'C:\trabajo\extraerAyuda\docs',
    [string]$OutputPath = 'C:\trabajo\extraerAyuda\docs\chunks.jsonl',
    [int]$ChunkSize = 900,
    [int]$ChunkOverlap = 150
)

$headingRegex = New-Object System.Text.RegularExpressions.Regex('^(#+)\s+(.+)$', [System.Text.RegularExpressions.RegexOptions]::Multiline)

function Split-Sections {
    param([string]$Text)

    $matches = $headingRegex.Matches($Text)
    if ($matches.Count -eq 0) {
        return ,@(@{ Title = ''; Content = $Text.Trim() })
    }

    $sections = @()
    for ($i = 0; $i -lt $matches.Count; $i++) {
        $match = $matches[$i]
        $title = $match.Groups[2].Value.Trim()
        $start = $match.Index + $match.Length
        if ($i -lt $matches.Count - 1) {
            $end = $matches[$i + 1].Index
        }
        else {
            $end = $Text.Length
        }
        $content = $Text.Substring($start, $end - $start).Trim()
        $sections += @{ Title = $title; Content = $content }
    }
    return ,$sections
}

function Chunk-Content {
    param([string]$Content)

    $clean = [System.Text.RegularExpressions.Regex]::Replace($Content, '\s+', ' ').Trim()
    if ([string]::IsNullOrEmpty($clean)) {
        return @()
    }

    $chunks = @()
    $start = 0
    while ($start -lt $clean.Length) {
        $end = [Math]::Min($clean.Length, $start + $ChunkSize)
        $chunkText = $clean.Substring($start, $end - $start).Trim()
        if ($chunkText.Length -gt 0) {
            $chunks += $chunkText
        }
        if ($end -ge $clean.Length) { break }
        $start = $end - $ChunkOverlap
        if ($start -lt 0) { $start = 0 }
    }
    return ,$chunks
}

if (Test-Path $OutputPath) {
    Remove-Item $OutputPath
}

$docRootPath = [System.IO.Path]::GetFullPath($DocRoot)
$outStream = New-Object System.IO.StreamWriter($OutputPath, $false, [System.Text.Encoding]::UTF8)

try {
    Get-ChildItem -Path $DocRoot -Filter '*.md' -Recurse | ForEach-Object {
        $relPath = $_.FullName.Substring($docRootPath.Length).TrimStart('\')
        $parts = $relPath -split '\\'
        if ($parts.Length -lt 3) { return }
        $version = $parts[0]
        $module = ($parts[1..($parts.Length - 2)] -join '/').Trim('/')
        $process = [System.IO.Path]::GetFileNameWithoutExtension($_.Name)
        $text = Get-Content -LiteralPath $_.FullName -Raw
        $sections = Split-Sections -Text $text
        foreach ($section in $sections) {
            $chunks = Chunk-Content -Content $section.Content
            for ($i = 0; $i -lt $chunks.Count; $i++) {
                $record = [ordered]@{
                    version = $version
                    module = $module
                    process = $process
                    section = $section.Title
                    chunk_index = $i
                    text = $chunks[$i]
                    source = $relPath.Replace('\\', '/')
                }
                $json = $record | ConvertTo-Json -Depth 4 -Compress
                $outStream.WriteLine($json)
            }
        }
    }
}
finally {
    $outStream.Dispose()
}
