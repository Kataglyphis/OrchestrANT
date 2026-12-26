#requires -Version 7.0
using module ./WindowsSuite.Fixture.psm1
# Checks project asset configuration and package wiring with fixture archives, not actual Windows Installer extraction.
$repo, $fixture = Initialize-TestSuite -FixturePrefix 'package-license-'
$hub = Get-TestSuiteHub
$root = Join-Path $fixture 'repo'
$fixtureHub = Join-Path $fixture 'hub'
$packages = New-FixtureDirectory -RelativePath 'packages[assets]'
$null = New-Item -ItemType Directory -Force -Path (Join-Path $root 'resources/models'), (Join-Path $root 'packaging/licenses')
Copy-TestFile -From $hub -To $fixtureHub -RelativePath 'linux/scripts/lib/fetch-data-lock.py', 'linux/scripts/verify_package_license.py', 'linux/scripts/06-packaging/third_party_notices_core.py', 'linux/scripts/06-packaging/third_party_notices_catalogue.py', 'shared/licenses/native-components.json', 'windows/scripts/modules/WindowsScripts.Shared.psm1', 'windows/scripts/modules/WindowsDataLock.Common.psm1', 'windows/scripts/modules/WindowsSourceBuild.Common.psm1', 'windows/scripts/modules/WindowsTargetArch.Common.psm1', 'windows/scripts/modules/WindowsMsiLicense.Common.psm1'
# Every stored text, so a text that the hub adds needs no edit here.
$stored = @(Get-ChildItem -LiteralPath (Join-Path $hub 'shared/licenses/texts/openssl') -File | ForEach-Object { "shared/licenses/texts/openssl/$($_.Name)" })
Copy-TestFile -From $hub -To $fixtureHub -RelativePath $stored
Copy-TestFile -From $repo -To $root -RelativePath 'scripts/third_party_notices.py', 'scripts/third_party_notices_binary.py', 'scripts/third_party_notices_crates.py', 'scripts/third_party_notices_source.py', 'scripts/check_launcher_icon.py', 'images/logo.png'
Copy-TestFile -From $hub -To (Join-Path $root 'third_party/ANTfrastructure') -RelativePath 'linux/scripts/06-packaging/third_party_notices_core.py', 'linux/scripts/06-packaging/third_party_notices_catalogue.py'
# A ZIP stands in for the MSI, so its table lookups return member names below the asked root folder.
@'

function Get-MsiInstalledFileId { param($Path, [string[]]$RelativePath, $RootDirectoryId) $RelativePath | ForEach-Object { "$RootDirectoryId/$_" } }
function Get-MsiCabinetPattern { param($Path, [string[]]$FileId) $FileId }
'@ | Add-Content -LiteralPath (Join-Path $fixtureHub 'windows/scripts/modules/WindowsMsiLicense.Common.psm1') -Encoding utf8
$utf8 = [Text.UTF8Encoding]::new($false)
$rows = foreach ($name in 'deim_dfine_n_coco.onnx', 'deim_dfine_n_coco.LICENSE', 'deim_dfine_n_coco.NOTICE') {
    $source = Join-Path $fixture $name
    [IO.File]::WriteAllText($source, "original $name`n", $utf8)
    $hash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLowerInvariant()
    "$hash  $name  $([Uri]::new($source).AbsoluteUri)"
}
$lock = Join-Path $root 'resources/models/models.lock'
[IO.File]::WriteAllLines($lock, [string[]]$rows, $utf8)
$notice = Join-Path $root 'packaging/THIRD-PARTY-NOTICES.txt'
[IO.File]::WriteAllText($notice, "Python distributions`n====`n`nNative components outside site-packages`n====`n- launcher | MIT | windows-x64`n    files: *.exe`n", $utf8)
$supplied = Join-Path $root 'packaging/licenses/example-LICENSE'
[IO.File]::WriteAllText($supplied, "supplied wheel licence`n", $utf8)
[IO.File]::WriteAllText((Join-Path $root 'packaging/third-party-native.toml'), "[[component]]`nid = `"openssl`"`nplatforms = [`"windows`"]`nfiles = [`"runtime/libssl-*.dll`"]`n", $utf8)
$nativeText = 'licenses/openssl/LICENSE.txt'
$native = Join-Path $fixture 'native'
& python -I (Join-Path $fixtureHub 'linux/scripts/06-packaging/third_party_notices_catalogue.py') (Join-Path $root 'packaging/third-party-native.toml') $native --platform windows --platform windows-python | Out-Null
$launcher = Join-Path $fixture 'app.exe'
$placeholder = Join-Path $fixture 'placeholder.exe'
$unlisted = Join-Path $fixture 'unlisted.dll'
$pe = Join-Path $repo 'scripts/windows/tests/new_icon_pe.py'
& python $pe (Join-Path $root 'images/logo.png') $launcher
& python $pe $notice $placeholder
& python $pe $notice $unlisted
$baseMembers = [ordered]@{
    'share/orchestrant/models/deim_dfine_n_coco.LICENSE' = Join-Path $fixture 'deim_dfine_n_coco.LICENSE'
    'share/orchestrant/models/deim_dfine_n_coco.NOTICE'  = Join-Path $fixture 'deim_dfine_n_coco.NOTICE'
    'THIRD-PARTY-NOTICES.txt'                            = $notice
    'licenses/example-LICENSE'                           = $supplied
    'yolo-monitor.exe'                                   = $launcher
}

foreach ($text in Get-ChildItem -LiteralPath $native -File -Recurse) {
    $baseMembers["licenses/$([IO.Path]::GetRelativePath($native, $text.FullName).Replace('\', '/'))"] = $text.FullName
}

function New-FixtureArchive([string]$Format, [string]$Missing = '', [hashtable]$Replace = @{}) {
    $target = Join-Path $packages "test-windows-x64.$Format"
    Reset-TestFile -Path $target
    $members = [ordered]@{}
    $prefix = @{ zip = 'fixture/'; msi = 'INSTALLFOLDER/'; msix = '' }[$Format]
    foreach ($entry in $baseMembers.GetEnumerator()) {
        if ($entry.Key -eq $Missing) { continue }
        $members["$prefix$($entry.Key)"] = $entry.Value
    }
    foreach ($entry in $Replace.GetEnumerator()) { $members["$prefix$($entry.Key)"] = $entry.Value }
    New-TestZipFile -Path $target -Member $members -FileValues
}
function Invoke-PackageFixture {
    & pwsh -NoProfile -File (Join-Path $repo 'scripts/windows/Test-PackageLicenses.ps1') -PackageDirectory $packages -Arch x64 -RepoRoot $root -HubRoot $fixtureHub 2>&1 | Out-Null
    return $LASTEXITCODE
}
foreach ($format in 'zip', 'msix', 'msi') { New-FixtureArchive -Format $format }
$config = Get-Content -LiteralPath (Join-Path $repo 'packaging/app.json') -Raw | ConvertFrom-Json

Invoke-TestSuite -ExpectedCount 19 -Body {
    Describe 'Licence, notice and logo checks for Windows package payloads' {
        It 'uses the project PNG as the configured launcher icon' {
            Assert-Equal 'images/logo.png' $config.icon
            $png = [IO.File]::ReadAllBytes((Join-Path $repo $config.icon))
            Assert-True ($png.Length -gt 8)
            Assert-Equal '89504E470D0A1A0A' ([Convert]::ToHexString([byte[]]$png[0..7]))
        }
        It 'uses the project license as the configured package license' {
            Assert-Equal 'LICENSE' $config.license_file
            Assert-True ((Get-Item -LiteralPath (Join-Path $repo $config.license_file)).Length -gt 0)
        }
        It 'ships the notice and every supplied licence text through app.json' {
            $shipped = @($config.data | ForEach-Object { "$($_.from)=$($_.to)" })
            Assert-True ($shipped -contains 'packaging/THIRD-PARTY-NOTICES.txt=THIRD-PARTY-NOTICES.txt')
            foreach ($text in @(Get-ChildItem -LiteralPath (Join-Path $repo 'packaging/licenses') -File)) {
                Assert-True ($shipped -contains "packaging/licenses/$($text.Name)=licenses/$($text.Name)")
            }
        }
        It 'accepts every text and the logo in all three artifact types' { Assert-Equal 0 (Invoke-PackageFixture) }
        It 'rejects an MSIX without a native licence text of the catalogue' {
            New-FixtureArchive -Format msix -Missing $nativeText
            Assert-True ((Invoke-PackageFixture) -ne 0)
            New-FixtureArchive -Format msix
        }
        foreach ($format in 'zip', 'msix', 'msi') {
            It "rejects a $format without the model notice" {
                New-FixtureArchive -Format $format -Missing 'share/orchestrant/models/deim_dfine_n_coco.NOTICE'
                Assert-True ((Invoke-PackageFixture) -ne 0)
                New-FixtureArchive -Format $format
            }
            It "rejects a $format without the third-party notice" {
                New-FixtureArchive -Format $format -Missing 'THIRD-PARTY-NOTICES.txt'
                Assert-True ((Invoke-PackageFixture) -ne 0)
                New-FixtureArchive -Format $format
            }
        }
        It 'rejects an MSI without a supplied licence text' {
            New-FixtureArchive -Format msi -Missing 'licenses/example-LICENSE'
            Assert-True ((Invoke-PackageFixture) -ne 0)
            New-FixtureArchive -Format msi
        }
        It 'rejects a launcher whose icon is not the logo' {
            New-FixtureArchive -Format zip -Replace @{ 'yolo-monitor.exe' = $placeholder }
            Assert-True ((Invoke-PackageFixture) -ne 0)
            New-FixtureArchive -Format zip
        }
        It 'rejects a native file the notice does not list' {
            New-FixtureArchive -Format zip -Replace @{ 'runtime/unlisted.dll' = $unlisted }
            Assert-True ((Invoke-PackageFixture) -ne 0)
            New-FixtureArchive -Format zip
        }
        It 'accepts the restored fixture again' { Assert-Equal 0 (Invoke-PackageFixture) }
        It 'rejects a lock that pins the model without its notice' {
            [IO.File]::WriteAllLines($lock, [string[]]@($rows -notmatch '\.NOTICE '), $utf8)
            Assert-True ((Invoke-PackageFixture) -ne 0)
            [IO.File]::WriteAllLines($lock, [string[]]$rows, $utf8)
        }
        It 'rejects a changed supplied text' {
            New-FixtureArchive -Format msix -Replace @{ $nativeText = $notice }
            Assert-True ((Invoke-PackageFixture) -ne 0)
            New-FixtureArchive -Format msix
        }
        It 'rejects duplicate packages' {
            $second = Join-Path $packages 'duplicate'
            $null = New-Item -ItemType Directory -Path $second
            Copy-Item -LiteralPath (Join-Path $packages 'test-windows-x64.msi') -Destination $second
            try { Assert-True ((Invoke-PackageFixture) -ne 0) }
            finally { Remove-Item -LiteralPath $second -Recurse -Force }
        }
        It 'rejects a missing package' {
            Remove-Item -LiteralPath (Join-Path $packages 'test-windows-x64.msi')
            Assert-True ((Invoke-PackageFixture) -ne 0)
        }
    }
}
