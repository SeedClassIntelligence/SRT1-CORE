param(
    [string]$Project = (Split-Path -Parent $PSScriptRoot)
)

$ErrorActionPreference = "Stop"
$projectPath = (Resolve-Path -LiteralPath $Project).Path
$forgePath = Join-Path $projectPath ".forge\forge.py"
$statePath = Join-Path $projectPath ".forge\forge.json"

if (-not (Test-Path -LiteralPath $forgePath)) {
    throw "Forge executable not found: $forgePath"
}
if (-not (Test-Path -LiteralPath $statePath)) {
    throw "Forge state not found: $statePath"
}

function Invoke-Forge {
    param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Arguments)
    & python $forgePath @Arguments -p $projectPath
    if ($LASTEXITCODE -ne 0) {
        throw "Forge command failed: $($Arguments -join ' ')"
    }
}

function Get-AcknowledgementSet {
    $state = Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json
    $set = @{}
    foreach ($ack in @($state.acks)) {
        $set["$($ack.kind):$($ack.ref)"] = $true
    }
    return $set
}

$vaultPath = Join-Path (Join-Path $env:APPDATA "SRT1") "forge-owner-key.clixml"
if (Test-Path -LiteralPath $vaultPath) {
    $secureKey = Import-Clixml -LiteralPath $vaultPath
    Write-Host "Using the Windows user-bound Forge owner key vault."
}
else {
    $secureKey = Read-Host "Forge owner key" -AsSecureString
}
$keyPointer = [IntPtr]::Zero
$plainOwnerKey = $null

try {
    $keyPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureKey)
    $plainOwnerKey = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($keyPointer).Trim()
    if ($plainOwnerKey -match '^key:\s*([0-9a-fA-F]{64})$') {
        $plainOwnerKey = $Matches[1]
    }
    if ($plainOwnerKey -notmatch '^[0-9a-fA-F]{64}$') {
        throw "Enter the raw 64-character owner key or the complete 'key: <64 characters>' line from forge keygen. Do not enter '*', the 16-character fingerprint, or a placeholder."
    }
    $env:FORGE_OWNER_KEY = $plainOwnerKey

    $rebinds = @(
        @{ Ref = "C1:01fa2bba73c7"; Note = "Dispatch fixtures now explicitly declare Forge authority." },
        @{ Ref = "C1:102a0a581f2d"; Note = "The regression suite now includes mutation-strengthened governance protections." },
        @{ Ref = "C4:8cd0b1d4d07d"; Note = "Project creation stops for founder governance review before runtime launch." },
        @{ Ref = "C11:ae77de808418"; Note = "Tests independently prove strict mode and signed specification enforcement." },
        @{ Ref = "C12:5b18546e495f"; Note = "WorkCell readiness depends on Forge dispatch authorization." },
        @{ Ref = "C1:38c31b62a989"; Note = "The regression suite now verifies the canonical platform packaging boundary." },
        @{ Ref = "C1:4aed44957a32"; Note = "The canonical package test now verifies required runtime dependency metadata." },
        @{ Ref = "C19:0ba8ecdf92b4"; Note = "Custody attribution verification remains bound to accepted commit evidence." },
        @{ Ref = "C20:8c9c3604ad7b"; Note = "The local handoff test now uses a complete WorkCell package fixture." },
        @{ Ref = "C20:0c6879156ee0"; Note = "The native runtime regression fixture now matches the canonical WorkCell package contract." }
    )

    $acknowledged = Get-AcknowledgementSet
    foreach ($item in $rebinds) {
        $key = "rebind:$($item.Ref)"
        if ($acknowledged.ContainsKey($key)) {
            Write-Host "Already acknowledged: $($item.Ref)"
            continue
        }
        Invoke-Forge ack rebind $item.Ref --note $item.Note --by project_owner
        $acknowledged = Get-AcknowledgementSet
    }

    $statusOutput = (& python $forgePath status -p $projectPath | Out-String)
    if ($LASTEXITCODE -ne 0) {
        throw "Forge status failed."
    }
    Write-Host $statusOutput
    $match = [regex]::Match($statusOutput, 'spec ref:\s*([0-9a-f]{12})')
    if (-not $match.Success) {
        throw "Forge did not report a specification reference."
    }
    $specRef = $match.Groups[1].Value
    $acknowledged = Get-AcknowledgementSet
    if ($acknowledged.ContainsKey("spec:$specRef")) {
        Write-Host "Specification already acknowledged: $specRef"
    }
    else {
        Invoke-Forge ack spec $specRef --note "Reviewed and approved the current SRT-1 capability specification." --by project_owner
    }

    & python $forgePath signatures -p $projectPath
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Forge owner acknowledgments and available signatures verified."
    }
    else {
        Write-Warning "Owner acknowledgments completed. Auditor signature verification still requires FORGE_AUDITOR_KEY in the verification environment."
    }
}
finally {
    Remove-Item Env:FORGE_OWNER_KEY -ErrorAction SilentlyContinue
    $plainOwnerKey = $null
    $secureKey = $null
    if ($keyPointer -ne [IntPtr]::Zero) {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($keyPointer)
    }
}
