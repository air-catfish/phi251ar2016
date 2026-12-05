<#
.SYNOPSIS
Writes a cleaned, timestamped transcript for every downloaded VTT.

.DESCRIPTION
The RAG index in rag/build_index.py reads these files instead of the raw VTT,
so both the notes and the retrieval see the same cleaned text.

.EXAMPLE
./scripts/make-transcripts.ps1 -BeesumMin "C:\src\beesum-min\...\beesum-min.exe"
#>
[CmdletBinding()]
param(
    [string] $BeesumMin = 'beesum-min',
    [int] $Limit = 4
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$lectures = Get-Content (Join-Path $root 'data/lectures.json') -Raw | ConvertFrom-Json

foreach ($lecture in ($lectures | Select-Object -First $Limit)) {
    $vtt = Join-Path $root "data/$($lecture.slug).en.vtt"
    if (-not (Test-Path $vtt)) { Write-Warning "missing $vtt"; continue }

    $out = Join-Path $root "data/$($lecture.slug).timestamps.txt"
    Write-Host "[$($lecture.index)] transcript for $($lecture.slug)"
    & $BeesumMin '--local-vtt' $vtt '--provider' 'transcript-only' '--timestamps' '-o' $out | Out-Null
}
