param(
    [string]$Project = (Split-Path -Parent $PSScriptRoot),
    [string]$ExpectedFingerprint = "5671ab5b2da5e705",
    [string]$Reason = "Replacement owner key was lost before it could be retained; founder authorized controlled recovery."
)

$ErrorActionPreference = "Stop"
$projectPath = (Resolve-Path -LiteralPath $Project).Path
$helperPath = Join-Path $projectPath "scripts\forge_owner_recovery.py"
$vaultDirectory = Join-Path $env:APPDATA "SRT1"
$vaultPath = Join-Path $vaultDirectory "forge-owner-key.clixml"

if (-not (Test-Path -LiteralPath $helperPath)) { throw "Recovery helper not found: $helperPath" }

# Generate the replacement in this process and never print it or pass it on the command line.
$bytes = New-Object byte[] 32
[Security.Cryptography.RandomNumberGenerator]::Fill($bytes)
$plainOwnerKey = [Convert]::ToHexString($bytes).ToLowerInvariant()
$secureOwnerKey = ConvertTo-SecureString $plainOwnerKey -AsPlainText -Force

New-Item -ItemType Directory -Path $vaultDirectory -Force | Out-Null
$secureOwnerKey | Export-Clixml -LiteralPath $vaultPath -Force

try {
    $env:FORGE_RECOVERY_NEW_OWNER_KEY = $plainOwnerKey
    & python $helperPath --project $projectPath --expected-fingerprint $ExpectedFingerprint --reason $Reason
    if ($LASTEXITCODE -ne 0) {
        Remove-Item -LiteralPath $vaultPath -Force -ErrorAction SilentlyContinue
        throw "Forge owner-key recovery failed; the newly generated vault entry was removed."
    }
}
finally {
    Remove-Item Env:FORGE_RECOVERY_NEW_OWNER_KEY -ErrorAction SilentlyContinue
    [Array]::Clear($bytes, 0, $bytes.Length)
    $plainOwnerKey = $null
    $secureOwnerKey = $null
}

Write-Host "Controlled recovery completed."
Write-Host "The new owner key is stored with Windows user-bound encryption at: $vaultPath"
Write-Host "The lost key is retired, cryptographic continuity is recorded as broken, and fresh acknowledgments are required."
