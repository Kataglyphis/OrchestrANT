#requires -Version 7.0
using module ./WindowsSuite.Fixture.psm1
# A candidate's runtime bytes must survive wheel selection and ZIP packaging.
$repo, $fixture = Initialize-TestSuite -FixturePrefix 'directml-runtime-'
$hub = Get-TestSuiteHub
Import-Module (Join-Path $hub 'windows/scripts/tests/WindowsMsiDatabase.Fixture.psm1') -ErrorAction Stop
$root = Join-Path $fixture 'repo'
$bundle = Join-Path $fixture 'bundle'
$ort = Join-Path $bundle 'runtime/Lib/site-packages/onnxruntime'
$capi = Join-Path $ort 'capi'
$genAiMembers = 'runtime/Lib/site-packages/onnxruntime_genai'
$genAiDir = Join-Path $bundle $genAiMembers
$genAiInfo = Join-Path $bundle 'runtime/Lib/site-packages/onnxruntime_genai_cuda-0.19.0.dist-info'
$genAiNames = 'onnxruntime-genai.dll', 'onnxruntime-genai-cuda.dll', 'D3D12Core.dll', 'onnxruntime_genai.cp315-win_amd64.pyd'
$monitorDir = Join-Path $bundle 'runtime/Lib/site-packages/orchestrant/yolo'
$monitorName = 'monitor.cp315-win_amd64.pyd'
$monitor = Join-Path $monitorDir $monitorName
$modelDir = Join-Path $bundle 'share/orchestrant/models'
$vendorMarker = Join-Path $bundle 'share/orchestrant/directml-vendor.txt'
$modelNames = @('deim_dfine_n_coco.onnx', 'deim_dfine_n_coco.LICENSE', 'deim_dfine_n_coco.NOTICE')
$lockDir = New-FixtureDirectory -RelativePath 'repo/resources/models'
$wheels = New-FixtureDirectory -RelativePath 'wheels'
$packages = New-FixtureDirectory -RelativePath 'packages'
$null = New-Item -ItemType Directory -Force -Path $capi, $monitorDir, $modelDir, $genAiDir, $genAiInfo
[IO.File]::WriteAllText($vendorMarker, 'nvidia')
$hubModules = 'WindowsDataLock.Common', 'WindowsOrtLicense.Common', 'WindowsOrtProvenance.Common', 'WindowsMsiLicense.Common', 'WindowsPackageBinary.Common', 'WindowsPythonWheel.Common', 'WindowsScripts.Shared', 'WindowsTargetArch.Common'
Copy-TestFile -From $hub -To (Join-Path $root 'third_party/ANTfrastructure') -RelativePath (@($hubModules | ForEach-Object { "windows/scripts/modules/$_.psm1" }) + 'linux/scripts/verify_package_binary.py', 'linux/scripts/verify_package_license.py', 'shared/python/verify_locked_files.py', 'linux/scripts/lib/fetch-data-lock.py')
$lockRows = foreach ($name in $modelNames) {
    $file = Join-Path $modelDir $name
    [IO.File]::WriteAllText($file, "fixture $name")
    '{0}  {1}  https://example.invalid/{1}' -f (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLowerInvariant(), $name
}
[IO.File]::WriteAllLines((Join-Path $lockDir 'models.lock'), [string[]]$lockRows)
$checker = Join-Path $root 'scripts/windows/Test-DirectMLRuntime.ps1'
Copy-TestFile -From $repo -To $root -RelativePath 'scripts/windows/Test-DirectMLRuntime.ps1', 'scripts/windows/Initialize-HubScript.ps1'
$names = @('onnxruntime.dll', 'onnxruntime_pybind11_state.pyd', 'DirectML.dll', 'onnxruntime_providers_shared.dll')
foreach ($name in $names) { [IO.File]::WriteAllText((Join-Path $capi $name), "original $name") }
foreach ($name in 'LICENSE', 'ThirdPartyNotices.txt') { [IO.File]::WriteAllText((Join-Path $ort $name), "original $name") }
$wheelMembers = [ordered]@{}
foreach ($name in $names) { $wheelMembers["onnxruntime/capi/$name"] = Join-Path $capi $name }
foreach ($name in 'LICENSE', 'ThirdPartyNotices.txt') { $wheelMembers["onnxruntime/$name"] = Join-Path $ort $name }
New-TestZipFile -Path (Join-Path $wheels 'onnxruntime-1.31.0-cp315-cp315-win_amd64.whl') -Member $wheelMembers -FileValues
foreach ($name in $genAiNames) { [IO.File]::WriteAllText((Join-Path $genAiDir $name), "original $name") }
$genAiWheelMembers = [ordered]@{}
foreach ($name in $genAiNames) { $genAiWheelMembers["onnxruntime_genai/$name"] = Join-Path $genAiDir $name }
New-TestZipFile -Path (Join-Path $wheels 'onnxruntime_genai_cuda-0.19.0-cp315-cp315-win_amd64.whl') -Member $genAiWheelMembers -FileValues
[IO.File]::WriteAllText((Join-Path $wheels 'onnxruntime_genai_cuda-0.19.0-cp315-cp315t-win_amd64.whl'), 'the free-threaded twin')
[IO.File]::WriteAllText($monitor, 'original compiled monitor')
$appWheel = Join-Path $fixture 'orchestrant-1.0-cp315-cp315-win_amd64.whl'
New-TestZipFile -Path $appWheel -Member @{ "orchestrant/yolo/$monitorName" = $monitor } -FileValues
$stem = 'orchestrant-directml-nvidia-1.0-windows-x64'
$zip = Join-Path $packages "$stem.zip"
function Get-FixtureSource([bool]$Tampered, [string]$Source) { if ($Tampered) { Join-Path $ort 'LICENSE' } else { $Source } }
$capiMembers = 'runtime/Lib/site-packages/onnxruntime/capi'
$modelMembers = 'share/orchestrant/models'
function Get-PackageMembers([string]$Wrong = '', [switch]$ExtraProvider, [switch]$WrongMonitor, [string]$WrongModel = '', [switch]$NestedRuntime, [switch]$WrongVendor, [switch]$StrayGenAi) {
    $members = [ordered]@{}
    foreach ($name in $names) { $members["$capiMembers/$name"] = Get-FixtureSource ($name -eq $Wrong) (Join-Path $capi $name) }
    foreach ($name in $genAiNames) { $members["$genAiMembers/$name"] = Get-FixtureSource ($name -eq $Wrong) (Join-Path $genAiDir $name) }
    if ($StrayGenAi) { $members["$capiMembers/onnxruntime-genai.dll"] = Join-Path $genAiDir 'onnxruntime-genai.dll' }
    if ($ExtraProvider) { $members["$capiMembers/onnxruntime_providers_cuda.dll"] = Get-FixtureSource $true }
    $members["runtime/Lib/site-packages/orchestrant/yolo/$monitorName"] = Get-FixtureSource $WrongMonitor $monitor
    $members['share/orchestrant/directml-vendor.txt'] = Get-FixtureSource $WrongVendor $vendorMarker
    foreach ($name in $modelNames) { $members["$modelMembers/$name"] = Get-FixtureSource ($name -eq $WrongModel) (Join-Path $modelDir $name) }
    if ($NestedRuntime) { $members["$modelMembers/onnxruntime.dll"] = Join-Path $capi 'onnxruntime.dll' }
    return $members
}
function Write-PackageArchive([string]$Path, [string]$Prefix, [switch]$Duplicate) {
    Reset-TestFile -Path $Path
    $payload = Get-PackageMembers @args
    $members = [ordered]@{}
    foreach ($entry in $payload.GetEnumerator()) { $members["$Prefix$($entry.Key)"] = $entry.Value }
    $duplicates = if ($Duplicate) { @("$Prefix$capiMembers/onnxruntime.dll") } else { @() }
    New-TestZipFile -Path $Path -Member $members -FileValues -DuplicateName $duplicates
}
function Write-Package { Write-PackageArchive -Path $zip -Prefix "$stem/" @args }
function Invoke-Checker { & $checker -Bundle $bundle -WheelDir $wheels -AppWheel $appWheel -PackageDirectory $packages -InventoryOnly }
function Write-Msix { Write-PackageArchive -Path (Join-Path $packages "$stem.msix") -Prefix '' @args }
function Write-Msi {
    $root = Join-Path $fixture 'msi-work'
    $null = New-Item -ItemType Directory -Force -Path $root
    $directoryIds = @{ $capiMembers = 'capi'; $genAiMembers = 'genai'; 'runtime/Lib/site-packages/orchestrant/yolo' = 'yolo'; $modelMembers = 'models'; 'share/orchestrant' = 'orchshare' }
    $payload = Get-PackageMembers @args
    $items = @(); $index = 0
    foreach ($entry in $payload.GetEnumerator()) {
        $parent, $name = $entry.Key -split '/(?=[^/]+$)'
        $items += @{ Id = "f$index"; Name = $name; Dir = $directoryIds[$parent]; Source = $entry.Value }
        $index++
    }
    $cab = New-TestMsiCabinet -Directory $root -Item $items
    New-TestMsi -Path (Join-Path $packages "$stem.msi") -Cabinet $cab -Item $items -Directory ([ordered]@{
            INSTALLFOLDER = 'TARGETDIR', 'OrchestrANT DirectML'
            runtime       = 'INSTALLFOLDER', 'runtime'
            lib           = 'runtime', 'Lib'
            site          = 'lib', 'site-packages'
            ort           = 'site', 'onnxruntime'
            capi          = 'ort', 'capi'
            genai         = 'site', 'onnxruntime_genai'
            orch          = 'site', 'orchestrant'
            yolo          = 'orch', 'yolo'
            share         = 'INSTALLFOLDER', 'share'
            orchshare     = 'share', 'orchestrant'
            models        = 'orchshare', 'models'
        })
}
function Invoke-FullChecker { & $checker -Bundle $bundle -WheelDir $wheels -AppWheel $appWheel -PackageDirectory $packages }
Invoke-TestSuite -ExpectedCount 28 -Body {
    Describe 'DirectML finished runtime provenance' {
        It 'accepts a ZIP whose core, DirectML, bridge and Python extension match one wheel' {
            Write-Package
            Invoke-Checker
        }
        It 'wants one ZIP, and installers only outside inventory mode' {
            Write-Package
            Assert-Throws { Invoke-FullChecker } -MessagePattern 'Expected one DirectML ZIP'
            foreach ($extension in 'msi', 'msix') {
                $installer = Join-Path $packages "$stem.$extension"
                [IO.File]::WriteAllText($installer, 'an installer')
                try { Assert-Throws { Invoke-Checker } -MessagePattern 'Expected one DirectML ZIP' }
                finally { Remove-Item -LiteralPath $installer }
            }
            Remove-Item -LiteralPath $zip
            Assert-Throws { Invoke-Checker } -MessagePattern 'Expected one DirectML ZIP'
        }
        It 'rejects a modified runtime in the finished ZIP' {
            Write-Package -Wrong 'onnxruntime_providers_shared.dll'
            Assert-Throws { Invoke-Checker }
        }
        It 'rejects a changed GenAI file in the finished ZIP' {
            foreach ($name in $genAiNames) {
                Write-Package -Wrong $name
                Assert-Throws { Invoke-Checker } -MessagePattern 'package binary verification failed'
            }
            Write-Package
        }
        It 'rejects a second GenAI library beside ONNX Runtime' {
            Write-Package -StrayGenAi
            Assert-Throws { Invoke-Checker } -MessagePattern 'unexpected.*ORT family'
            Write-Package
        }
        It 'rejects a GenAI file of the bundle that is not the one of its wheel' {
            $file = Join-Path $genAiDir 'onnxruntime-genai-cuda.dll'
            [IO.File]::WriteAllText($file, 'another build')
            try { Assert-Throws { Invoke-Checker } -MessagePattern 'package binary verification failed' }
            finally { [IO.File]::WriteAllText($file, 'original onnxruntime-genai-cuda.dll') }
        }
        It 'wants the wheel of exactly the GenAI flavour in the bundle' {
            $wanted = @{ 'onnxruntime_genai_directml-0.19.0.dist-info' = 'Expected one GenAI wheel for onnxruntime_genai_directml-0.19.0'; 'unnamed' = 'exactly one ONNX Runtime GenAI distribution' }
            foreach ($name in $wanted.Keys) {
                Rename-Item -LiteralPath $genAiInfo -NewName $name
                try { Assert-Throws { Invoke-Checker } -MessagePattern $wanted[$name] }
                finally { Rename-Item -LiteralPath (Join-Path (Split-Path -Parent $genAiInfo) $name) -NewName (Split-Path -Leaf $genAiInfo) }
            }
        }
        It 'rejects a missing, wrong or differently packaged vendor marker' {
            Write-Package -WrongVendor
            Assert-Throws { Invoke-Checker } -MessagePattern 'package binary verification failed'
            Write-Package
            [IO.File]::WriteAllText($vendorMarker, 'amd')
            try { Assert-Throws { Invoke-Checker } -MessagePattern 'vendor marker' }
            finally { [IO.File]::WriteAllText($vendorMarker, 'nvidia') }
            Remove-Item -LiteralPath $vendorMarker
            try { Assert-Throws { Invoke-Checker } -MessagePattern 'vendor marker' }
            finally { [IO.File]::WriteAllText($vendorMarker, 'nvidia') }
        }
        It 'rejects a modified compiled monitor in the finished ZIP' {
            Write-Package -WrongMonitor
            Assert-Throws { Invoke-Checker } -MessagePattern 'package binary verification failed'
        }
        It 'rejects a compiled monitor that differs from the application wheel' {
            Write-Package
            [IO.File]::WriteAllText($monitor, 'tampered monitor')
            try { Assert-Throws { Invoke-Checker } -MessagePattern 'package binary verification failed' }
            finally { [IO.File]::WriteAllText($monitor, 'original compiled monitor') }
        }
        It 'rejects an uncompiled or ambiguous monitor in the bundle' {
            Write-Package
            $extra = Join-Path $monitorDir 'monitor.py'
            [IO.File]::WriteAllText($extra, 'unexpected source')
            try { Assert-Throws { Invoke-Checker } -MessagePattern 'exactly one nonempty compiled' }
            finally { Remove-Item -LiteralPath $extra -Force }
        }
        It 'rejects a duplicate archive member' {
            Write-Package -Duplicate
            Assert-Throws { Invoke-Checker }
        }
        It 'rejects an extra provider added only to the finished ZIP' {
            Write-Package -ExtraProvider
            Assert-Throws { Invoke-Checker } -MessagePattern 'unexpected.*ORT family'
        }
        It 'rejects a changed DirectML runtime in the bundle' {
            Write-Package
            $file = Join-Path $capi 'DirectML.dll'
            [IO.File]::WriteAllText($file, 'changed directml')
            Assert-Throws { Invoke-Checker } -MessagePattern 'DirectML runtime differs'
            [IO.File]::WriteAllText($file, 'original DirectML.dll')
        }
        It 'rejects a provider absent from the matching wheel' {
            $file = Join-Path $capi 'onnxruntime_providers_cuda.dll'
            [IO.File]::WriteAllText($file, 'unproven cuda')
            Assert-Throws { Invoke-Checker } -MessagePattern 'matched 0 entries'
            Remove-Item -LiteralPath $file
        }
        It 'rejects missing or changed staged locked model files' {
            Write-Package
            foreach ($name in $modelNames) {
                $path = Join-Path $modelDir $name
                $backup = [IO.File]::ReadAllBytes($path)
                try {
                    Remove-Item -LiteralPath $path
                    Assert-Throws { Invoke-Checker } -MessagePattern 'model files do not match'
                    [IO.File]::WriteAllText($path, 'changed')
                    Assert-Throws { Invoke-Checker } -MessagePattern 'model files do not match'
                } finally { [IO.File]::WriteAllBytes($path, $backup) }
            }
        }
        It 'rejects changed model files in the finished ZIP' {
            foreach ($name in $modelNames) {
                Write-Package -WrongModel $name
                Assert-Throws { Invoke-Checker } -MessagePattern 'package binary verification failed'
            }
            Write-Package
        }
        It 'rejects matching tampered model files in both bundle and ZIP' {
            $path = Join-Path $modelDir $modelNames[0]
            $backup = [IO.File]::ReadAllBytes($path)
            try {
                [IO.File]::WriteAllText($path, 'matching but changed')
                Write-Package
                Assert-Throws { Invoke-Checker } -MessagePattern 'model files do not match'
            } finally { [IO.File]::WriteAllBytes($path, $backup); Write-Package }
        }
        It 'rejects an extra ORT DLL outside the runtime directory in the bundle' {
            $extra = Join-Path $modelDir 'onnxruntime.dll'
            try {
                Copy-Item -LiteralPath (Join-Path $capi 'onnxruntime.dll') -Destination $extra
                Assert-Throws { Invoke-Checker } -MessagePattern 'unexpected.*ORT family'
            } finally { Remove-Item -LiteralPath $extra -Force -ErrorAction SilentlyContinue }
        }
        It 'rejects an extra ORT DLL outside the runtime directory in ZIP' {
            Write-Package -NestedRuntime
            Assert-Throws { Invoke-Checker } -MessagePattern 'unexpected.*ORT family'
            Write-Package
        }
    }
    Describe 'DirectML compiled monitor in finished installers' {
        It 'accepts the monitor from the same wheel in ZIP, MSI and MSIX' {
            if (-not (Get-Command 7z -ErrorAction SilentlyContinue)) { $env:PATH = "$env:ProgramFiles\7-Zip;$env:PATH" }
            $null = Get-Command 7z, makecab.exe -ErrorAction Stop
            Write-Package; Write-Msix; Write-Msi
            Invoke-FullChecker
        }
        It 'rejects a changed vendor marker in MSI and MSIX' {
            Write-Package; Write-Msix; Write-Msi -WrongVendor
            Assert-Throws { Invoke-FullChecker } -MessagePattern 'package binary verification failed'
            Write-Msi; Write-Msix -WrongVendor
            Assert-Throws { Invoke-FullChecker } -MessagePattern 'package binary verification failed'
            Write-Msix
        }
        It 'rejects a changed compiled monitor in MSI' {
            Write-Msi -WrongMonitor
            Assert-Throws { Invoke-FullChecker } -MessagePattern 'package binary verification failed'
            Write-Msi
        }
        It 'rejects a changed compiled monitor in MSIX' {
            Write-Msix -WrongMonitor
            Assert-Throws { Invoke-FullChecker } -MessagePattern 'package binary verification failed'
        }
        It 'rejects a changed locked model in MSI' {
            Write-Msix; Write-Msi -WrongModel $modelNames[0]
            Assert-Throws { Invoke-FullChecker } -MessagePattern 'package binary verification failed'
            Write-Msi
        }
        It 'rejects a changed locked notice in MSIX' {
            Write-Msix -WrongModel $modelNames[2]
            Assert-Throws { Invoke-FullChecker } -MessagePattern 'package binary verification failed'
            Write-Msix
        }
        It 'rejects a duplicate ORT DLL in MSI' {
            Write-Msi -NestedRuntime
            Assert-Throws { Invoke-FullChecker } -MessagePattern 'unexpected or duplicate MSI ORT family'
            Write-Msi
        }
        It 'rejects an extra ORT DLL outside the runtime directory in MSIX' {
            Write-Msix -NestedRuntime
            Assert-Throws { Invoke-FullChecker } -MessagePattern 'unexpected.*ORT family'
        }
    }
}
