param(
    [string]$Python = "python"
)

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
& $Python (Join-Path $scriptDir "server.py")
