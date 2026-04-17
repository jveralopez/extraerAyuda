param(
    [string]$SourceRoot = 'C:\Proyectos\Base',
    [string]$TargetRoot = 'C:\trabajo\extraerAyuda\docs'
)

function Convert-DokuToMd {
    param([string]$Text)

    if (-not $Text) { return '' }

    $Text = $Text -replace '\r',''
    $Text = [regex]::Replace($Text,'\{\{wiki:(.+?)\}\}',{
        param($m) "![image]($($m.Groups[1].Value))"
    })
    $Text = [regex]::Replace($Text,'\[\[wiki:([^\]|]+)\|([^\]]+)\]\]',{
        param($m) "[$($m.Groups[2].Value)](wiki:$($m.Groups[1].Value))"
    })
    $Text = [regex]::Replace($Text,'\[\[wiki:([^\]]+)\]\]',{
        param($m) "[$($m.Groups[1].Value)](wiki:$($m.Groups[1].Value))"
    })

    $Lines = $Text -split "`n"
    $Converted = foreach ($Line in $Lines) {
        if ($Line -match '^(=+)\s*(.+?)\s*\1\s*$') {
            $Len = $Matches[1].Length
            $Level = 7 - $Len
            if ($Level -lt 1) { $Level = 1 }
            if ($Level -gt 6) { $Level = 6 }
            ('#' * $Level) + ' ' + $Matches[2]
        }
        else {
            $Line -replace '\\\\','  '
        }
    }

    return ($Converted -join "`n")
}

if (-not (Test-Path $TargetRoot)) {
    New-Item -ItemType Directory -Path $TargetRoot | Out-Null
}

$Utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$Versions = Get-ChildItem -Path $SourceRoot -Directory | Where-Object { $_.Name -match '^[0-9]' } | Sort-Object Name | Select-Object -ExpandProperty Name

foreach ($Version in $Versions) {
    $SrcDocs = Join-Path (Join-Path $SourceRoot $Version) 'Document'
    if (-not (Test-Path $SrcDocs)) { continue }
    $DestVersion = Join-Path $TargetRoot $Version

    foreach ($File in Get-ChildItem -Path $SrcDocs -Filter '*.wiki' -Recurse) {
        $RelPath = $File.FullName.Substring($SrcDocs.Length + 1)
        $DestPath = Join-Path $DestVersion $RelPath
        $DestPath = [System.IO.Path]::ChangeExtension($DestPath, '.md')
        $DestDir = Split-Path $DestPath
        if (-not (Test-Path $DestDir)) {
            New-Item -ItemType Directory -Path $DestDir -Force | Out-Null
        }

        $Raw = Get-Content -LiteralPath $File.FullName -Raw
        $Converted = Convert-DokuToMd $Raw
        [System.IO.File]::WriteAllText($DestPath, $Converted, $Utf8NoBom)
    }
}
