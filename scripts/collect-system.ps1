<#
.SYNOPSIS
Writes metrics/system.json with the hardware and tool versions behind the runs.
#>
[CmdletBinding()]
param(
    [string] $OllamaUrl = 'http://127.0.0.1:11435'
)

$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $PSScriptRoot
$env:OLLAMA_HOST = $OllamaUrl -replace '^https?://', ''

$cpu = Get-CimInstance Win32_Processor
$gpu = Get-CimInstance Win32_VideoController | Where-Object { $_.Name -match 'NVIDIA|AMD|Radeon' } | Select-Object -First 1
$os = Get-CimInstance Win32_OperatingSystem
$disk = Get-PSDrive C

# WMI reports AdapterRAM as uint32, so cards above 4 GB read as 4 GB.
$vramMb = $null
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
    $vramMb = (nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits 2>$null | Select-Object -First 1)
}

$models = & ollama list 2>$null | Select-Object -Skip 1 | ForEach-Object {
    $parts = $_ -split '\s{2,}'
    if ($parts.Count -ge 3) { [ordered]@{ name = $parts[0]; size = $parts[2] } }
}

$info = [ordered]@{
    capturedAt = (Get-Date).ToString('yyyy-MM-ddTHH:mm:ssK')
    os = $os.Caption.Trim()
    osVersion = $os.Version
    cpu = $cpu.Name.Trim()
    cpuCores = $cpu.NumberOfCores
    cpuThreads = $cpu.NumberOfLogicalProcessors
    ramGb = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB, 1)
    gpu = $gpu.Name
    vramGb = if ($vramMb) { [math]::Round([double]$vramMb / 1024, 0) } else { [math]::Round($gpu.AdapterRAM / 1GB, 0) }
    gpuDriver = $gpu.DriverVersion
    diskFreeGb = [math]::Round($disk.Free / 1GB, 1)
    dotnet = (& dotnet --version 2>$null)
    ollama = (& ollama --version 2>$null | Select-Object -First 1)
    ollamaModels = @($models)
}

$info | ConvertTo-Json -Depth 4 | Set-Content (Join-Path $root 'metrics/system.json') -Encoding utf8
Get-Content (Join-Path $root 'metrics/system.json')
