#requires -Version 7.0
# Proves that the files of the ORT and GenAI wheels and the compiled monitor survive packaging byte for byte.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Bundle,
    [Parameter(Mandatory)][string]$WheelDir,
    [Parameter(Mandatory)][string]$AppWheel,
    [Parameter(Mandatory)][string]$PackageDirectory,
    [switch]$InventoryOnly
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Initialize-HubScript.ps1') -HubModule 'WindowsDataLock.Common', 'WindowsOrtLicense.Common', 'WindowsPackageBinary.Common', 'WindowsMsiLicense.Common'
$lock = Join-Path $repo 'resources/models/models.lock'
$modelNames = Get-DataLockFile -Lock $lock
$modelDirectory = Join-Path $Bundle 'share/orchestrant/models'
function Assert-LockedDetectorModel {
    & python -I (Join-Path $hub 'shared/python/verify_locked_files.py') --root $Bundle `
        --directory $modelDirectory --lock $lock
    if ($LASTEXITCODE -ne 0) { throw 'The bundled model files do not match models.lock.' }
}
Assert-LockedDetectorModel
$ort = Join-Path $Bundle 'runtime/Lib/site-packages/onnxruntime/capi'
function Get-DirectMlProviderNames([string]$Directory) {
    return @(Get-ChildItem -LiteralPath $Directory -Filter 'onnxruntime_providers_*.dll' -File | ForEach-Object {
        if ($_.Name -cnotmatch '^onnxruntime_providers_([a-z0-9_]+)\.dll$') { throw "Invalid ORT provider name: $($_.Name)" }
        $Matches[1]
    })
}
$providers = @(Get-DirectMlProviderNames -Directory $ort)
if ($providers -cnotcontains 'shared') { throw 'The shared ONNX Runtime provider bridge is missing.' }
function Assert-BundleOrtWheel {
    $null = Resolve-PythonOrtLicenses -Bundle $Bundle -WheelDir $WheelDir -RequiredProvider $providers -RequirePythonExtension -RequireDirectMl
}
Assert-BundleOrtWheel
$relative = 'runtime/Lib/site-packages/onnxruntime/capi'
# Path in the bundle -> its proven file.
$payload = @{}
foreach ($name in @('onnxruntime.dll', 'onnxruntime_pybind11_state.pyd', 'DirectML.dll') + @($providers | ForEach-Object { "onnxruntime_providers_$_.dll" })) {
    $file = Get-Item -LiteralPath (Join-Path $ort $name) -ErrorAction Stop
    if ($file.PSIsContainer -or $file.Length -le 0) { throw "Missing or empty runtime file: $name" }
    $payload["$relative/$name"] = $file.FullName
}
$genAi = 'runtime/Lib/site-packages/onnxruntime_genai'
# The bundle's dist-info names the GenAI flavour and version, so another wheel of the store cannot stand in for it.
function Get-GenAiWheel {
    $info = @(Get-ChildItem -LiteralPath (Join-Path $Bundle 'runtime/Lib/site-packages') -Filter 'onnxruntime_genai*.dist-info' -Directory)
    if ($info.Count -ne 1) { throw 'The bundle must hold exactly one ONNX Runtime GenAI distribution.' }
    $name = $info[0].Name -replace '\.dist-info$', ''
    $wheels = @(Get-ChildItem -LiteralPath $WheelDir -Filter "$name-*-win_amd64.whl" -File | Where-Object Name -CMatch '-cp\d+-cp\d+-win_amd64\.whl$')
    if ($wheels.Count -ne 1) { throw "Expected one GenAI wheel for $name in $WheelDir, found $($wheels.Count)." }
    return $wheels[0].FullName
}
$genAiFiles = @(Get-ChildItem -LiteralPath (Join-Path $Bundle $genAi) -File | Where-Object Extension -In '.dll', '.pyd')
Assert-PackageBinary -Path (Get-GenAiWheel) -Member @($genAiFiles | ForEach-Object { "onnxruntime_genai/$($_.Name)" }) -SourcePath @($genAiFiles.FullName)
foreach ($file in $genAiFiles) { $payload["$genAi/$($file.Name)"] = $file.FullName }
$family = @($payload.Keys | Split-Path -Leaf | Where-Object { $_ -match '^(onnxruntime.*|DirectML)\.dll$' })
Assert-PackageOrtFamily -Path $Bundle -Directory $relative -GenAiDirectory $genAi -Name $family
function Get-CandidatePackage([string]$Extension, [int]$Count) {
    $packages = @(Get-ChildItem -LiteralPath $PackageDirectory -Filter "orchestrant-directml-*-windows-x64.$Extension" -File)
    if ($packages.Count -ne $Count) { throw 'Expected one DirectML ZIP and, outside inventory mode, one MSI and one MSIX.' }
    return $packages
}
$installers = $InventoryOnly ? 0 : 1
$zip = Get-CandidatePackage -Extension zip -Count 1
$msi = Get-CandidatePackage -Extension msi -Count $installers
$msix = Get-CandidatePackage -Extension msix -Count $installers
$prefix = [IO.Path]::GetFileNameWithoutExtension($zip.Name)
if ($prefix -cnotmatch '^orchestrant-directml-(amd|nvidia)-') { throw 'The candidate filename does not identify a supported GPU vendor.' }
$expectedVendor = $Matches[1]
$vendorMarker = Join-Path $Bundle 'share/orchestrant/directml-vendor.txt'
if (-not (Test-Path -LiteralPath $vendorMarker -PathType Leaf) -or
    (Get-Content -LiteralPath $vendorMarker -Raw).Trim() -cne $expectedVendor) {
    throw 'The DirectML bundle vendor marker is missing or disagrees with the candidate.'
}
$monitorDir = Join-Path $Bundle 'runtime/Lib/site-packages/orchestrant/yolo'
function Get-CompiledMonitor([string]$Directory) {
    $monitors = @(Get-ChildItem -LiteralPath $Directory -Filter 'monitor.*' -File)
    if ($monitors.Count -ne 1 -or $monitors[0].Name -cnotmatch '^monitor\.cp[0-9]+-win_amd64\.pyd$' -or
        ($monitors[0].Attributes -band [IO.FileAttributes]::ReparsePoint) -or $monitors[0].Length -le 0) {
        throw 'The bundle must contain exactly one nonempty compiled x64 monitor module.'
    }
    return $monitors[0]
}
$monitor = Get-CompiledMonitor -Directory $monitorDir
Assert-PackageBinary -Path $AppWheel -Member "orchestrant/yolo/$($monitor.Name)" -SourcePath $monitor.FullName
$payload["runtime/Lib/site-packages/orchestrant/yolo/$($monitor.Name)"] = $monitor.FullName
$payload['share/orchestrant/directml-vendor.txt'] = $vendorMarker
foreach ($name in $modelNames) { $payload["share/orchestrant/models/$name"] = Join-Path $modelDirectory $name }
Assert-PackagePayload -Path $zip.FullName -Prefix "$prefix/" -File $payload
if (-not $InventoryOnly) {
    Assert-PackagePayload -Path $msi.FullName -MsiRoot 'INSTALLFOLDER' -MsiRootName 'OrchestrANT DirectML' -File $payload
    Assert-PackagePayload -Path $msix.FullName -File $payload
}
Assert-BundleOrtWheel
Assert-LockedDetectorModel
Write-Host 'Finished DirectML candidate: ONNX Runtime, GenAI and the compiled monitor match their wheels; packaged model files match the lock.'
