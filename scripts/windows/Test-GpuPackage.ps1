#requires -Version 7.0
<#
.SYNOPSIS
  Checks the packages in GPU_PACKAGE_DIR for a receipt: with the CPU on a clean host, with the GPU on the owner's machine.
.DESCRIPTION
  ANTfrastructure starts it for both, see third_party/ANTfrastructure/docs/gpu-hand-receipts.md#run-the-check-on-your-machine.
  Only the machine with the GPU has a GPU_EVIDENCE_DIR, and the reports of the GPU runs go there. That check takes the
  ZIP alone: the build compares the runtime of all three packages, and an installer would change the owner's machine.
#>
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Initialize-HubScript.ps1') -HubModule 'WindowsGpuPackageCheck.Common'

$stage = Expand-GpuPackage
# Windows loads no DLL from a path over 259 characters, so the bundle gives up its long folder name.
Rename-Item -LiteralPath (Split-Path -Parent (Get-GpuPackageFile $stage 'bundle.json')) -NewName 'app'
$bundle = Join-Path $stage 'app'
$selfTest = Join-Path $hub 'windows/scripts/python/Test-PythonAppSelfTest.ps1'

if (-not $env:GPU_EVIDENCE_DIR) {
    $null = & $selfTest -Bundle $bundle -Root $bundle -Command 'yolo-monitor', '--self-test', '--device', 'cpu'
    & (Join-Path $hub 'windows/scripts/build/Test-InstalledPackages.ps1') -Path $env:GPU_PACKAGE_DIR -Arch amd64 `
        -Command "Assert-InstalledProgram . yolo-monitor.exe '--self-test', '--device', 'cpu'"
    return
}

# orchestrant.smoke.directml looks for the vendor's card itself, as the installed program does.
$python = Join-Path $bundle 'runtime/python.exe'
$env:ORCHESTRANT_DATA_DIR = Join-Path $bundle 'share/orchestrant'
$model = "$(& $python -I -c 'from orchestrant.paths import default_model_path; print(default_model_path())')".Trim()
if ($LASTEXITCODE -ne 0) { throw 'The package does not name its model.' }
& $python -I -c 'from orchestrant.smoke.directml import main; raise SystemExit(main())' $model $env:GPU_VENDOR |
    Tee-Object -FilePath (Join-Path $env:GPU_EVIDENCE_DIR 'directml-profile.json')
if ($LASTEXITCODE -ne 0) { throw 'The package cannot run its model on the GPU.' }

Invoke-GpuCheckPython 'Cannot fetch the two-cats photo.' @(
    (Join-Path $hub 'linux/scripts/lib/fetch-data-lock.py'), '--lock', (Join-Path $repo 'scripts/linux/ai-regression.lock')
    '--dest', $stage, '--only', 'two_cats.jpg')
$photo = Join-Path $stage 'two_cats.jpg'
$report = & $selfTest -Bundle $bundle -Root $bundle -Command 'yolo-monitor', '--self-test', '--self-test-image', $photo, '--device', $env:GPU_PROVIDER
$detections = Join-Path $env:GPU_EVIDENCE_DIR 'detections.json'
$report | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $detections
Invoke-GpuCheckPython 'The package does not detect the same on the GPU as on the CPU.' @(
    (Join-Path $hub 'shared/python/compare_detector_parity.py')
    (Join-Path $repo 'tests/unit/detector/two_cats_golden.json'), $detections)
