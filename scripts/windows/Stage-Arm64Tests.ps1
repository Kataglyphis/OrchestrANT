#requires -Version 7.0
# Stages the pytest suite for windows-11-arm, where the arm64 bundle's own python.exe runs it against the shipped package.

Param(
	[string]$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path,
	[string]$OutDir = "dist/windows-arm64-tests",
	# Empty: the bundle interpreter's X.Y, the image's PYTHON_VERSION pin.
	[string]$PythonVersion = ""
)

$ErrorActionPreference = "Stop"
foreach ($module in 'WindowsPythonWheel.Common', 'WindowsPythonApp.Common', 'WindowsPythonWheel.Suite') {
	Import-Module (Join-Path $RepoRoot "third_party/ANTfrastructure/windows/scripts/modules/$module.psm1") -DisableNameChecking
}
if (-not $PythonVersion) {
	$PythonVersion = (Get-PinnedPythonVersion).MajorMinor
}

$out = Join-Path $RepoRoot $OutDir
Initialize-PythonAppDirectory -Path $out -Empty

# No orchestrant sources (pyproject's pythonpath "." would shadow the installed package); bench is staged for bench-pytest.cmd, scripts, packaging and images for test_third_party_notices.py.
foreach ($item in "pyproject.toml", "tests", "benchmarks", "frontend", "bench", "scripts", "packaging", "images") {
	Copy-Item -LiteralPath (Join-Path $RepoRoot $item) -Destination $out -Recurse
}
Copy-Item -LiteralPath (Join-Path $RepoRoot "third_party/ANTfrastructure/linux/llm-stack/backends.json") -Destination $out
# The workflow tests read their YAML from the repo root; test_viewer_job.py also checks a flet pin against uv.lock.
$workflows = Join-Path $out ".github/workflows"
$null = New-Item -ItemType Directory -Force -Path $workflows
Copy-Item -Path (Join-Path $RepoRoot ".github/workflows/*.yml") -Destination $workflows
Copy-Item -LiteralPath (Join-Path $RepoRoot "uv.lock") -Destination $out
# Loaded by file path: test_benchmark_data.py's two modules and test_ort_profile.py's selector have no __init__.py beside them to shadow the installed package; the detector suites read the hub's fetcher and comparator and the model lock; test_stream_lines_contract.py reads the hub's three answer contracts, the tool-call tests its tool-call contract; test_third_party_notices.py reads .gitattributes and runs the hub's check of the native table, and tests/unit/conftest.py loads the notice script, which imports the hub's core and its licence catalogue.
& (Join-Path $PSScriptRoot "Copy-RelativeFile.ps1") -From $RepoRoot -To $out -RelativePath "orchestrant/documents/extract.py", "orchestrant/benchmark/speed_summary.py", "orchestrant/benchmark/answers.py", "orchestrant/yolo/providers.py",
	"orchestrant/pipeline/ui/kataglyphis-theme.json", "orchestrant/pipeline/ui/assets/favicon.png", ".gitmodules", "third_party/ANTfrastructure/shared/web/css/brand.css",
	"third_party/ANTfrastructure/linux/scripts/lib/fetch-data-lock.py", "third_party/ANTfrastructure/shared/python/compare_detector_parity.py", "resources/models/models.lock",
	"third_party/ANTfrastructure/shared/contracts/openai-stream-lines.json", "third_party/ANTfrastructure/shared/contracts/openai-chat-answers.json",
	"third_party/ANTfrastructure/shared/contracts/think-split.json", "third_party/ANTfrastructure/shared/contracts/openai-tool-calls.json",
	"third_party/ANTfrastructure/linux/scripts/01-core/versions.env", ".gitattributes",
	"third_party/ANTfrastructure/linux/scripts/06-packaging/third_party_notices_core.py",
	"third_party/ANTfrastructure/linux/scripts/06-packaging/third_party_notices_catalogue.py",
	"third_party/ANTfrastructure/linux/scripts/verify_native_licenses.py",
	"third_party/ANTfrastructure/shared/licenses/native-components.json"

# x64's pytest set as arm64 wheels (the tree stays arch-clean at the floor-0 gate); +gil because a bare X.Y can pick a free-threaded build, whose cpXYt .pyd wheels the plain bundle runtime cannot load.
if ($PythonVersion -match '^[0-9.]+$') { $pyRequest = "$PythonVersion+gil" } else { $pyRequest = $PythonVersion }
$site = Join-Path $out "site"
# The image's wheel store carries this set SHA-pinned (hub CON67, :winarm64 since 2026-10-10); PyPI is never asked.
if (-not $env:PYTHON_WHEELS -or @(Get-ChildItem -LiteralPath $env:PYTHON_WHEELS -Filter 'pytest-*-py3-none-any.whl' -File -ErrorAction SilentlyContinue).Count -eq 0) {
	throw "no pytest stack in the image's wheel store '$env:PYTHON_WHEELS': pull a :winarm64 published on or after 2026-10-10 (hub CON67)"
}
Write-Host "Test dependencies: offline from the image's wheel store $env:PYTHON_WHEELS"
& uv pip install --target $site --python "$pyRequest" --python-platform aarch64-pc-windows-msvc --python-version $PythonVersion --only-binary ":all:" --no-index --find-links $env:PYTHON_WHEELS pytest requests flet flet-desktop pytest-cov pytest-md pytest-md-report pytest-html pytest-timeout
if ($LASTEXITCODE -ne 0) {
	throw "uv pip install of the test dependencies failed (exit $LASTEXITCODE)"
}
# uv's script trampolines are host-arch executables, which the lane's arch gate refuses.
$scripts = Join-Path $site "bin"
if (Test-Path -LiteralPath $scripts) {
	Remove-Item -LiteralPath $scripts -Recurse -Force
}
# The free-threaded leg: the cross lane's cp3XYt wheel and the lock's core and test set, as x64's free-threaded leg syncs them.
$ftWheel = @(Get-ChildItem -LiteralPath (Join-Path $RepoRoot "dist/windows-arm64/free-threaded") -Filter "*-cp*t-win_arm64.whl" -File)
if ($ftWheel.Count -ne 1) {
	throw "expected one cp3XYt win_arm64 orchestrant wheel in dist/windows-arm64/free-threaded, found $($ftWheel.Count)"
}
$ftSite = Join-Path $out "site-ft"
$ftWork = [IO.Directory]::CreateTempSubdirectory('orchestrant-ft-').FullName
Install-PythonCrossSite -HostPython (Find-UvPython -Request "${PythonVersion}t") -SitePackages (Join-Path $ftWork "site") -RepoRoot $RepoRoot -Wheel $ftWheel[0].FullName `
	-Extras test -WorkDir $ftWork -Platform aarch64-pc-windows-msvc -PythonVersion $PythonVersion `
	-Store (Join-Path $env:PYTHON_WHEELS_FREE_THREADED "deps") -StoreTag "cp$($PythonVersion -replace '\.', '')t-win_arm64"
# The wheel ships no .py, but tool_fingerprint and the source-text tests read each module's source; the .pyd still outranks it on import.
function Copy-CompiledModuleSource {
	param([Parameter(Mandatory)][string]$Package)
	$compiled = @(Get-ChildItem -LiteralPath $Package -Filter "*.pyd" -Recurse -File)
	foreach ($pyd in $compiled) {
		$source = [IO.Path]::Combine($RepoRoot, "orchestrant", [IO.Path]::GetRelativePath($Package, $pyd.DirectoryName), $pyd.Name.Split('.')[0] + ".py")
		if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
			throw "the compiled $($pyd.FullName) has no source at $source"
		}
		Copy-Item -LiteralPath $source -Destination $pyd.DirectoryName
	}
	Write-Host "site-ft: $($compiled.Count) compiled orchestrant module(s), each with its source beside it"
}
Copy-CompiledModuleSource -Package (Join-Path $ftWork "site/orchestrant")
# Installed container-local, then copied: on the workspace's bind mount uv cannot rename its temporary files into place.
& robocopy.exe (Join-Path $ftWork "site") $ftSite /E /R:1 /W:1 /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) {
	throw "copying the free-threaded site to $ftSite failed (robocopy exit $LASTEXITCODE)"
}
Remove-Item -LiteralPath $ftWork -Recurse -Force -ErrorAction SilentlyContinue

# setuptools's wheel ships I386/AMD64 launcher stubs (cli*.exe, gui*.exe) as package data; nothing in a test run invokes them, and the floor-0 gate refuses any non-arm64 PE.
function Remove-SetuptoolsLauncherStub {
	param([Parameter(Mandatory)][string[]]$Site)
	foreach ($setuptools in @($Site | ForEach-Object { Join-Path $_ "setuptools" })) {
		if (Test-Path -LiteralPath $setuptools) {
			Get-ChildItem -LiteralPath $setuptools -Filter '*.exe' -Recurse -File | Remove-Item -Force
		}
	}
}
Remove-SetuptoolsLauncherStub -Site $site, $ftSite

Copy-Item -LiteralPath (Join-Path $RepoRoot "third_party/ANTfrastructure/windows/scripts/build/Invoke-StagedTests.ps1") -Destination $out
$null = New-Item -ItemType Directory -Force -Path (Join-Path $out "results")
# x64's reports, into results/ for the hub's test-results-path upload (the -tests artifact predates the device run); --cov-report=html dropped, its file is 4 MB self-contained.
@"
@echo off
cd /d "%~dp0"
set "PYTHONPATH=%~dp0site"
set "LLM_BACKENDS=%~dp0backends.json"
"%~dp0..\product\bundle\runtime\python.exe" -m pytest -p no:cacheprovider -o "addopts=-ra" ^
  --cov=orchestrant --cov-report=term-missing ^
  --cov-report=xml:%~dp0results\coverage-arm64.xml ^
  --junitxml=%~dp0results\report-arm64.xml ^
  --html=%~dp0results\pytest-report-arm64.html --self-contained-html ^
  --md-report --md-report-output=%~dp0results\pytest-report-arm64.md
"@ | Set-Content -LiteralPath (Join-Path $out "run-pytest.cmd") -Encoding ascii
# The same suite on the kit's free-threaded interpreter and site; ORCHESTRANT_REQUIRE_COMPILED fails a module imported from its .py, not its .pyd.
@"
@echo off
cd /d "%~dp0"
set "PYTHONPATH=%~dp0site-ft"
set "LLM_BACKENDS=%~dp0backends.json"
set "ORCHESTRANT_REQUIRE_COMPILED=1"
"%~dp0..\product\free-threaded\python\python${PythonVersion}t.exe" -m pytest -p no:cacheprovider -o "addopts=-ra" ^
  --junitxml=%~dp0results\report-arm64-ft.xml ^
  --md-report --md-report-output=%~dp0results\pytest-report-arm64-ft.md
"@ | Set-Content -LiteralPath (Join-Path $out "run-pytest-ft.cmd") -Encoding ascii
# addopts' -q would drop the "=====" summary frame Invoke-StagedTests reads the counts from.
@"
@echo off
cd /d "%~dp0"
set "PYTHONPATH=%~dp0site"
set "LLM_BACKENDS=%~dp0backends.json"
"%~dp0..\product\bundle\runtime\python.exe" -m pytest bench/demo_pytest_benchmark.py -p no:cacheprovider -o "addopts=-ra"
"@ | Set-Content -LiteralPath (Join-Path $out "bench-pytest.cmd") -Encoding ascii
# The subset every lane runs on the installed cp3XYt wheel, through the hub's runner, which also fails a GIL left on.
$suite = Get-FreeThreadedWheelSuite -Python (Find-UvPython -Request "${PythonVersion}t") -PyprojectPath (Join-Path $RepoRoot "pyproject.toml")
if (-not $suite) {
	throw "pyproject.toml has no [tool.antfrastructure.free-threaded-wheel-tests] to run on the device's cp3XYt wheel"
}
$wheelTests = New-FreeThreadedWheelTestStage -Suite $suite -RepoRoot $RepoRoot -StageDir $out -Name "wheel-tests-ft" `
	-Python "..\product\free-threaded\python\python${PythonVersion}t.exe" -Site "site-ft" -Wheel $ftWheel[0].Name
# Same bench file the hub's x64 driver runs after the suite; counted from its own pytest summary.
ConvertTo-Json -InputObject @(
	@{ exe = "run-pytest.cmd"; args = @(); kind = "pytest" },
	@{ exe = "run-pytest-ft.cmd"; args = @(); kind = "pytest" },
	$wheelTests,
	@{ exe = "bench-pytest.cmd"; args = @(); kind = "pytest" }
) |	Set-Content -LiteralPath (Join-Path $out "tests.json") -Encoding utf8
Write-Host "Staged the pytest suite for windows-11-arm in $out"
