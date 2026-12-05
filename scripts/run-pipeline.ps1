<#
.SYNOPSIS
Runs beesum-min over the lectures listed in data/lectures.json.

.DESCRIPTION
For every lecture: download the VTT once, measure the cleanup with
--provider transcript-only, then summarize with each model and write one
markdown note, one timestamped process log, and one line in metrics/runs.jsonl.

.EXAMPLE
./scripts/run-pipeline.ps1 -BeesumMin "C:\src\beesum-min\src\Beesum.Min.Cli\bin\Release\net10.0\beesum-min.exe" `
    -YtDlp "C:\src\beesum-min\artifacts\bin\yt-dlp.exe" -Limit 4
#>
[CmdletBinding()]
param(
    [string] $BeesumMin = 'beesum-min',
    [string] $YtDlp = 'yt-dlp',
    [string] $OllamaUrl = 'http://127.0.0.1:11435',
    [string[]] $Models = @('qwen3:8b', 'gemma3:4b'),
    [int] $Limit = 4,
    [string] $CookiesFromBrowser = 'firefox',
    [switch] $SkipDownload
)

$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $PSScriptRoot
$lectures = Get-Content (Join-Path $root 'data/lectures.json') -Raw | ConvertFrom-Json
$env:OLLAMA_HOST = $OllamaUrl -replace '^https?://', ''

foreach ($dir in 'data', 'notes', 'logs', 'metrics', 'gifs') {
    New-Item -ItemType Directory -Force (Join-Path $root $dir) | Out-Null
}

$runsPath = Join-Path $root 'metrics/runs.jsonl'
if (Test-Path $runsPath) {
    # Keep the previous pass; drop only runs this invocation is about to repeat.
    $runsPath = Join-Path $root ('metrics/runs-{0}.jsonl' -f (Get-Date -Format 'yyyyMMdd-HHmmss'))
}

function Get-SafeName([string] $model) { $model -replace '[:/]', '-' }

foreach ($lecture in ($lectures | Select-Object -First $Limit)) {
    $slug = $lecture.slug
    $vtt = Join-Path $root "data/$slug.en.vtt"

    if (-not (Test-Path $vtt)) {
        if ($SkipDownload) { Write-Warning "missing $vtt, skipping $slug"; continue }
        Write-Host "[$($lecture.index)] downloading subtitles for $slug"
        $ytArgs = @('--write-auto-subs', '--sub-langs', 'en', '--sub-format', 'vtt', '--skip-download',
            '-o', (Join-Path $root "data/$slug"), "https://www.youtube.com/watch?v=$($lecture.id)")
        if ($CookiesFromBrowser) { $ytArgs = @('--cookies-from-browser', $CookiesFromBrowser) + $ytArgs }
        & $YtDlp @ytArgs | Out-Null
    }

    $statsPath = Join-Path $root "metrics/$slug.stats.json"
    if (-not (Test-Path $statsPath)) {
        Write-Host "[$($lecture.index)] measuring cleanup for $slug"
        $raw = Join-Path $root "metrics/$slug.full.json"
        & $BeesumMin '--local-vtt' $vtt '--provider' 'transcript-only' '--json' '-o' $raw | Out-Null
        # Keep the numbers, drop the transcript text that --json also carries.
        $parsed = Get-Content $raw -Raw | ConvertFrom-Json
        $parsed.stats | ConvertTo-Json -Depth 4 | Set-Content $statsPath -Encoding utf8
        Remove-Item $raw -Force
    }
    $stats = (Get-Content $statsPath -Raw | ConvertFrom-Json)

    foreach ($model in $Models) {
        $safe = Get-SafeName $model
        New-Item -ItemType Directory -Force (Join-Path $root "notes/$safe") | Out-Null
        New-Item -ItemType Directory -Force (Join-Path $root "logs/$safe") | Out-Null
        $note = Join-Path $root "notes/$safe/$slug.md"
        $log = Join-Path $root "logs/$safe/$slug.log"
        $maxTokens = if ($model -like 'qwen3*') { 2048 } else { 1024 }

        Write-Host "[$($lecture.index)] $model -> $slug"
        $sw = [Diagnostics.Stopwatch]::StartNew()
        & $BeesumMin '--local-vtt' $vtt '--provider' 'ollama' '--ollama-url' $OllamaUrl `
            '--ollama-model' $model '--format' 'markdown' '--style' 'historian' `
            '--max-tokens' $maxTokens '-o' $note 2>&1 |
            ForEach-Object {
                # PowerShell 5.1 wraps native stderr in an ErrorRecord with a
                # multi-line message. Keep the message, drop the decoration.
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
        Write-Host ("    {0:N0}s, {1} words" -f $seconds, $words)
    }
}

Write-Host "runs written to $runsPath"
