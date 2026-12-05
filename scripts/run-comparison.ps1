<#
.SYNOPSIS
Runs the comparison models over the lectures and appends metrics/runs.jsonl.

.DESCRIPTION
Same flags for every run: historian style, markdown, 6000-token chunks, 2048
output tokens, no timestamps. Writes notes/<model>/<slug>.md and
logs/<model>/<slug>.log. Existing notes are skipped unless -Force is passed.
#>
[CmdletBinding()]
param(
    [string] $BeesumMin = 'E:\shindows\active\catalog\beesum-min\src\Beesum.Min.Cli\bin\Release\net10.0\beesum-min.exe',
    [string] $OllamaUrl = 'http://127.0.0.1:11435',
    [string[]] $Models = @('qwen3-8b-16k', 'llama3.1:8b', 'command-r7b'),
    [int] $Limit = 4,
    [int] $MaxTokens = 2048,
    [int] $ChunkTokens = 6000,
    [switch] $Force
)

$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $PSScriptRoot
$lectures = Get-Content (Join-Path $root 'data/lectures.json') -Raw | ConvertFrom-Json
$env:OLLAMA_HOST = $OllamaUrl -replace '^https?://', ''

foreach ($dir in 'notes', 'logs', 'metrics') {
    New-Item -ItemType Directory -Force (Join-Path $root $dir) | Out-Null
}

$runsPath = Join-Path $root 'metrics/runs.jsonl'

function Get-SafeName([string] $model) { $model -replace '[:/]', '-' }

foreach ($model in $Models) {
    $safe = Get-SafeName $model
    New-Item -ItemType Directory -Force (Join-Path $root "notes/$safe") | Out-Null
    New-Item -ItemType Directory -Force (Join-Path $root "logs/$safe") | Out-Null

    foreach ($lecture in ($lectures | Select-Object -First $Limit)) {
        $slug = $lecture.slug
        $vtt = Join-Path $root "data/$slug.en.vtt"
        $note = Join-Path $root "notes/$safe/$slug.md"
        $log = Join-Path $root "logs/$safe/$slug.log"

        if ((Test-Path $note) -and -not $Force -and (Get-Item $note).Length -gt 0) {
            Write-Host "[$($lecture.index)] $model already has $slug, skipping"
            continue
        }

        Write-Host "[$($lecture.index)] $model -> $slug"
        $sw = [Diagnostics.Stopwatch]::StartNew()
        & $BeesumMin '--local-vtt' $vtt '--provider' 'ollama' '--ollama-url' $OllamaUrl `
            '--ollama-model' $model '--style' 'historian' '--format' 'markdown' `
            '--chunk-tokens' $ChunkTokens '--max-tokens' $MaxTokens '-o' $note 2>&1 |
            ForEach-Object {
                $text = if ($_ -is [System.Management.Automation.ErrorRecord]) { "$($_.TargetObject)" } else { "$_" }
                $text = ($text -replace '^\w[\w.-]*\.exe : ', '').Trim()
                if ($text -and $text -notmatch '^(At line|At E:|\s*\+ |\s*\+ CategoryInfo|\s*\+ FullyQualifiedErrorId)') {
                    $elapsed = $sw.Elapsed.TotalSeconds.ToString('0.0', [System.Globalization.CultureInfo]::InvariantCulture)
                    '{0,7}s  {1}' -f $elapsed, $text
                }
            } |
            Set-Content -Path $log -Encoding utf8
        $exit = $LASTEXITCODE
        $seconds = [math]::Round($sw.Elapsed.TotalSeconds, 1)

        $chars = 0
        $words = 0
        if (Test-Path $note) {
            $text = Get-Content $note -Raw
            $chars = $text.Length
            $words = ($text -split '\s+' | Where-Object { $_ }).Count
        }

        $ps = & ollama ps 2>$null
        $processor = ($ps | Select-String -Pattern '(\d+% (GPU|CPU))' |
            ForEach-Object { $_.Matches[0].Value } | Select-Object -First 1)

        $stats = (Get-Content (Join-Path $root "metrics/$slug.stats.json") -Raw | ConvertFrom-Json)
        $entry = [ordered]@{
            lecture    = $lecture.index
            slug       = $slug
            model      = $model
            seconds    = $seconds
            exitCode   = $exit
            noteChars  = $chars
            noteWords  = $words
            rawChars   = $stats.rawCharacters
            cleanChars = $stats.cleanCharacters
            savedPct   = $stats.savedPercent
            processor  = $processor
        }
        ($entry | ConvertTo-Json -Compress) | Add-Content -Path $runsPath -Encoding utf8
        Write-Host ("    {0:N1}s, {1} words, exit {2}" -f $seconds, $words, $exit)
    }
}

Write-Host "runs written to $runsPath"
