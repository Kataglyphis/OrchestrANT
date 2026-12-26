#requires -Version 7.0
# Checks Windows packages for the model texts, the third-party notice and its supplied texts, and the launchers' logo.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$PackageDirectory,
    [Parameter(Mandatory)][ValidateSet('x64', 'arm64')][string]$Arch,
    [string]$RepoRoot = (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent),
    [string]$HubRoot = (Join-Path $RepoRoot 'third_party/ANTfrastructure')
)

$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Initialize-HubScript.ps1') -HubRoot $HubRoot -HubModule 'WindowsScripts.Shared', 'WindowsDataLock.Common', 'WindowsSourceBuild.Common', 'WindowsMsiLicense.Common'
$fetcher = Join-Path $HubRoot 'linux/scripts/lib/fetch-data-lock.py'
function Get-PackageArtifacts([string]$Directory, [string]$TargetArch) {
    $root = [Management.Automation.WildcardPattern]::Escape((Resolve-Path -LiteralPath $Directory).ProviderPath)
    $artifacts = @{}
    foreach ($format in 'zip', 'msi', 'msix') {
        $file = Get-UniqueBuildArtifact -Root $root -Filter "*-windows-$TargetArch.$format" -Description "$TargetArch $format package"
        $artifacts[$format] = $file.FullName
    }
    return $artifacts
}
function Invoke-RepoPython([string]$Script, [string[]]$Arguments) {
    & python -I (Join-Path $RepoRoot $Script) @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Script failed (exit $LASTEXITCODE)" }
}
$work = New-TemporaryDirectory -Prefix 'orchestrant-package-license-'
try {
    $lock = Join-Path $RepoRoot 'resources/models/models.lock'
    $modelTexts = @(Get-DataLockFile -Lock $lock -Suffix '.onnx' -Companion '.LICENSE', '.NOTICE' | Select-Object -Skip 1)
    & python -I $fetcher --lock $lock --dest $work @($modelTexts | ForEach-Object { '--only'; $_ })
    if ($LASTEXITCODE -ne 0) { throw "Fetching locked model texts failed (exit $LASTEXITCODE)" }
    $artifacts = Get-PackageArtifacts -Directory $PackageDirectory -TargetArch $Arch
    # Bundle-relative path -> source of every text the packages must carry byte for byte.
    $texts = [ordered]@{}
    foreach ($name in $modelTexts) {
        $texts["share/orchestrant/models/$name"] = Join-Path $work $name
    }
    $texts['THIRD-PARTY-NOTICES.txt'] = Join-Path $RepoRoot 'packaging/THIRD-PARTY-NOTICES.txt'
    # The native libraries' texts come from the hub's catalogue, as the bundle builder takes them.
    $native = Join-Path $work 'native-licenses'
    & python -I (Join-Path $HubRoot 'linux/scripts/06-packaging/third_party_notices_catalogue.py') (Join-Path $RepoRoot 'packaging/third-party-native.toml') $native --platform windows --platform windows-python | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Copying the native licence texts failed (exit $LASTEXITCODE)" }
    foreach ($directory in (Join-Path $RepoRoot 'packaging/licenses'), $native) {
        foreach ($supplied in @(Get-ChildItem -LiteralPath $directory -File -Recurse)) {
            $texts["licenses/$([IO.Path]::GetRelativePath($directory, $supplied.FullName).Replace('\', '/'))"] = $supplied.FullName
        }
    }
    Assert-PackageLicenses -Path $artifacts.zip -Text $texts -Prefix '*/'
    Assert-PackageLicenses -Path $artifacts.msix -Text $texts
    Assert-PackageLicenses -Path $artifacts.msi -Text $texts -MsiRoot 'INSTALLFOLDER'
    Invoke-RepoPython -Script 'scripts/third_party_notices.py' -Arguments @('check', $artifacts.zip)
    Invoke-RepoPython -Script 'scripts/check_launcher_icon.py' -Arguments @($artifacts.zip, (Join-Path $RepoRoot 'images/logo.png'))
} finally {
    Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction Stop
}
