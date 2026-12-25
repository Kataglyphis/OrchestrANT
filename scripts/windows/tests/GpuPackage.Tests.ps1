#requires -Version 7.0
using module ./WindowsSuite.Fixture.psm1
# The check of a candidate for its two receipts; a bundle with a real Python and stand-ins for the program, its model run and the hub's own checks.
$repo, $fixture = Initialize-TestSuite -FixturePrefix 'gpu-package-'
$hub = Get-TestSuiteHub
$root = Join-Path $fixture 'repo'
$rootHub = Join-Path $root 'third_party/ANTfrastructure'
$calls = Join-Path $fixture 'calls.txt'
Copy-TestFile -From $repo -To $root -RelativePath 'scripts/windows/Test-GpuPackage.ps1', 'scripts/windows/Initialize-HubScript.ps1', 'tests/unit/detector/two_cats_golden.json'
Copy-TestFile -From $hub -To $rootHub -RelativePath 'windows/scripts/modules/WindowsGpuPackageCheck.Common.psm1', 'shared/python/compare_detector_parity.py'

# Both write down how they were called; the self-test answers with the CPU's detections, or with others.
Write-TestFileTree -Root $rootHub -Files @{
    'windows/scripts/python/Test-PythonAppSelfTest.ps1'    = @'
param($Bundle, $Command, $Root)
Add-Content -LiteralPath $env:CHECK_CALLS "self-test $($Command -join ' ') in $Bundle under $Root"
if ($env:CHECK_FAILS -eq 'self-test') { throw 'The self-test failed.' }
$detected = Get-Content -LiteralPath (Join-Path $PSScriptRoot '../../../../../tests/unit/detector/two_cats_golden.json') -Raw | ConvertFrom-Json -AsHashtable
if ($env:CHECK_FAILS -eq 'detections') { $detected.detections[0].class++ }
return @{ ok = $true; detected = $detected }
'@
    'windows/scripts/build/Test-InstalledPackages.ps1'     = @'
param($Path, $Arch, $Command)
Add-Content -LiteralPath $env:CHECK_CALLS "installed $Path $Arch $Command"
if ($env:CHECK_FAILS -eq 'installed') { throw 'An installed package failed.' }
'@
    'linux/scripts/lib/fetch-data-lock.py'                 = @'
import os, pathlib, sys
pathlib.Path(sys.argv[4], sys.argv[6]).write_text("photo")
with open(os.environ["CHECK_CALLS"], "a") as calls:
    print("fetch", *sys.argv[1:], file=calls)
sys.exit(os.environ["CHECK_FAILS"] == "fetch")
'@
}

# The hub starts the check with its own Python on PATH; the bundle has another one.
$bundle = Join-Path $fixture 'tree/orchestrant-directml-amd-1.0-windows-x64'
$python = (Get-Command python -CommandType Application)[0].Source
& $python -m venv --without-pip (Join-Path $bundle 'runtime')
if ($LASTEXITCODE -ne 0) { throw 'Cannot make the bundle fixture' }
Copy-Item -LiteralPath (Join-Path $bundle 'runtime/Scripts/python.exe') -Destination (Join-Path $bundle 'runtime/python.exe')
Write-TestFileTree -Root $bundle -Files @{
    'bundle.json'                                                = '{}'
    'runtime/Lib/site-packages/orchestrant/paths.py'             = @'
import os

def default_model_path():
    if os.environ["CHECK_FAILS"] == "model":
        raise FileNotFoundError("no model")
    return os.path.join(os.environ["ORCHESTRANT_DATA_DIR"], "model.onnx")
'@
    'runtime/Lib/site-packages/orchestrant/smoke/directml.py'    = @'
import os, sys

def main():
    with open(os.environ["CHECK_CALLS"], "a") as calls:
        print("directml", *sys.argv[1:], file=calls)
    print('{"providers": {"DmlExecutionProvider": 3}}')
    return int(os.environ["CHECK_FAILS"] == "directml")
'@
}
$packages = New-FixtureDirectory -RelativePath 'candidate/packages'
[IO.Compression.ZipFile]::CreateFromDirectory((Join-Path $fixture 'tree'), (Join-Path $packages 'orchestrant-directml-amd-1.0-windows-x64.zip'))
$stage = Join-Path $fixture 'candidate/unpacked'
$evidence = Join-Path $fixture 'candidate/evidence'
$app = Join-Path $stage 'app'

# Runs the check as the hub does, in a process of its own, and returns its exit code and output.
function Invoke-Check([switch]$Gpu, [string]$Fails = 'nothing') {
    foreach ($folder in $stage, $evidence) { Remove-TestDir -Path $folder }
    Set-Content -LiteralPath $calls -Value @()
    $null = New-Item -ItemType Directory -Path $evidence
    $variables = @{
        GPU_PACKAGE_DIR = $packages; GPU_VENDOR = 'amd'; GPU_PROVIDER = $Gpu ? 'directml' : $null
        GPU_EVIDENCE_DIR = $Gpu ? $evidence : $null; CHECK_CALLS = $calls; CHECK_FAILS = $Fails
    }
    Invoke-WithEnv -Vars $variables -Body {
        $output = pwsh -NoProfile -NonInteractive -File (Join-Path $root 'scripts/windows/Test-GpuPackage.ps1') 2>&1 | Out-String -Width 1000
        return @{ Code = $LASTEXITCODE; Output = $output }
    }
}
function Get-Called { return @(Get-Content -LiteralPath $calls) }
function Assert-Refused([hashtable]$Run, [string]$Reason, [string]$Last) {
    Assert-True ($Run.Code -ne 0) "Accepted, although: $Reason"
    Assert-Match ([regex]::Escape($Reason)) $Run.Output
    Assert-Match "^$Last" "$(@(Get-Called)[-1])"
}

Invoke-TestSuite -ExpectedCount 5 -Body {
    Describe 'Windows GPU package check' {
        It 'starts the bundle and every installer on the CPU on a clean host' {
            $run = Invoke-Check
            Assert-Equal 0 $run.Code $run.Output
            $expected = @(
                "self-test yolo-monitor --self-test --device cpu in $app under $app"
                "installed $packages amd64 Assert-InstalledProgram . yolo-monitor.exe '--self-test', '--device', 'cpu'"
            )
            Assert-Equal ($expected -join "`n") ((Get-Called) -join "`n")
        }
        It 'stops when a package fails on a clean host' {
            Assert-Refused (Invoke-Check -Fails 'self-test') 'The self-test failed.' 'self-test'
            Assert-Refused (Invoke-Check -Fails 'installed') 'An installed package failed.' 'installed'
        }
        It 'runs the model on the GPU, compares its detections and keeps both reports' {
            $run = Invoke-Check -Gpu
            Assert-Equal 0 $run.Code $run.Output
            $photo = Join-Path $stage 'two_cats.jpg'
            $expected = @(
                "directml $(Join-Path $app 'share/orchestrant')\model.onnx amd"
                "fetch --lock $(Join-Path $root 'scripts/linux/ai-regression.lock') --dest $stage --only two_cats.jpg"
                "self-test yolo-monitor --self-test --self-test-image $photo --device directml in $app under $app"
            )
            Assert-Equal ($expected -join "`n") ((Get-Called) -join "`n")
            Assert-Equal 'detections.json directml-profile.json' ((Get-ChildItem -LiteralPath $evidence).Name -join ' ')
            Assert-Match 'DmlExecutionProvider' (Get-Content -LiteralPath (Join-Path $evidence 'directml-profile.json') -Raw)
            Assert-Match '"detected"' (Get-Content -LiteralPath (Join-Path $evidence 'detections.json') -Raw)
        }
        It 'installs nothing on the machine with the GPU' {
            $null = Invoke-Check -Gpu
            Assert-Equal 0 @(Get-Called | Where-Object { $_ -like 'installed*' }).Count
        }
        It 'stops when the GPU run or its detections fail' {
            Assert-Refused (Invoke-Check -Gpu -Fails 'model') 'The package does not name its model.' ''
            Assert-Refused (Invoke-Check -Gpu -Fails 'directml') 'The package cannot run its model on the GPU.' 'directml'
            Assert-Refused (Invoke-Check -Gpu -Fails 'fetch') 'Cannot fetch the two-cats photo.' 'fetch'
            Assert-Refused (Invoke-Check -Gpu -Fails 'self-test') 'The self-test failed.' 'self-test'
            Assert-Refused (Invoke-Check -Gpu -Fails 'detections') 'The package does not detect the same on the GPU as on the CPU.' 'self-test'
        }
    }
}
