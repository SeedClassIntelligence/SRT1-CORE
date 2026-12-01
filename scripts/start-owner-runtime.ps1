param(
    [string]$Repository = (Split-Path -Parent $PSScriptRoot),
    [int]$Port = 7504
)

$ErrorActionPreference = "Stop"
$repositoryPath = (Resolve-Path -LiteralPath $Repository).Path
$secureOwnerKey = Read-Host "Forge owner key (private; never sent to the browser)" -AsSecureString
$keyPointer = [IntPtr]::Zero
$ownerKey = $null

try {
    $keyPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureOwnerKey)
    $ownerKey = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($keyPointer)
    if ($ownerKey -notmatch '^[0-9a-fA-F]{64}$') {
        throw "The Forge owner key must be the 64-character value produced by forge keygen."
    }

    $logDirectory = Join-Path $repositoryPath ".srt1\logs"
    New-Item -ItemType Directory -Force -Path $logDirectory | Out-Null
    $standardLog = Join-Path $logDirectory "owner-runtime.log"
    $errorLog = Join-Path $logDirectory "owner-runtime.error.log"

    # Start-Process inherits this process environment. The key is never an argument.
    $env:FORGE_OWNER_KEY = $ownerKey
    $process = Start-Process -FilePath "python" `
        -ArgumentList @("-m", "srt1_platform.cli", "start", "--repo", $repositoryPath, "--port", "$Port") `
        -WorkingDirectory $repositoryPath `
        -WindowStyle Hidden `
        -RedirectStandardOutput $standardLog `
        -RedirectStandardError $errorLog `
        -PassThru

    Write-Host "SRT-1 owner signing session started (PID $($process.Id))."
    Write-Host "Open http://127.0.0.1:$Port/experience.html?start=1"
    Write-Host "The child process will erase its key after one activation attempt."
    Write-Host "Logs: $standardLog"
}
finally {
    Remove-Item Env:FORGE_OWNER_KEY -ErrorAction SilentlyContinue
    $ownerKey = $null
    $secureOwnerKey = $null
    if ($keyPointer -ne [IntPtr]::Zero) {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($keyPointer)
    }
}
