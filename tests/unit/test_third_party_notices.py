"""The packages' third-party inventory and launcher-icon checks, on fixture archives."""

from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path

import pytest

from .third_party_notices_fixtures import (
    ELF,
    NATIVE_TOML,
    ROOT,
    SITE,
    _dist,
    _load,
    _members,
    _tar,
    notices,
)


icon = _load(ROOT / "scripts" / "check_launcher_icon.py")
pe_fixture = _load(ROOT / "scripts" / "windows" / "tests" / "new_icon_pe.py")


native_check = _load(
    ROOT / "third_party/ANTfrastructure/linux/scripts/verify_native_licenses.py"
)

NATIVE = ROOT / "packaging" / "third-party-native.toml"
PLUGIN = f"{SITE}/onnxruntime/capi/libmigraphx-ep.so"
# A row that takes everything but its file from the hub's catalogue.
ZLIB_TOML = """
[[component]]
id = "zlib"
platforms = ["linux"]
files = ["runtime/lib/libz.so*"]
notice = "Fixture words."
"""


def _zip(path: Path, members: dict[str, bytes]) -> Path:
    with zipfile.ZipFile(path, "w") as archive:
        for name, data in members.items():
            archive.writestr(f"orchestrant-0.0.1-windows-x64/{name}", data)
    return path


def _notice(tmp_path: Path, native_toml: Path, members: dict[str, bytes]) -> bytes:
    built = _tar(tmp_path / "pre-linux-x86_64.tar.gz", members)
    components, supplied = notices.load_components(native_toml)
    return notices.generate(
        [notices.read_package(built)], components, supplied
    ).encode()


def _shipped(
    tmp_path: Path, native_toml: Path, members: dict[str, bytes] | None = None
) -> Path:
    """A tar.gz package whose root carries the notice generated from its own contents."""
    members = members if members is not None else _members()
    notice = _notice(tmp_path, native_toml, members)
    return _tar(
        tmp_path / "orchestrant-0.0.1-linux-x86_64.tar.gz",
        {**members, notices.NOTICE_NAME: notice},
    )


def _problems(path: Path) -> list[str]:
    return notices.check(notices.read_package(path))


def test_generated_notice_lists_every_component_and_text(
    tmp_path: Path, native_toml: Path
) -> None:
    """Distributions, supplied texts and covered binaries appear; the project and unused rows do not."""
    text = _notice(tmp_path, native_toml, _members()).decode()
    assert (
        f"- alpha==1.0 | MIT | linux-x86_64\n    linux-x86_64: {SITE}/alpha-1.0.dist-info/licenses/LICENSE"
        in text
    )
    assert "    linux-x86_64: licenses/bare-LICENSE" in text
    assert "- Fixture runtime | MIT | linux-x86_64" in text
    assert "    linux-x86_64: runtime/RUNTIME-LICENSE" in text
    assert "orchestrant==" not in text
    assert "Unused" not in text


def _required(path: str, components: list) -> dict[str, bytes]:
    """The catalogue texts that a Linux package must carry for this file and the libraries linked into it."""
    owners = notices.covering(path, components)
    assert all(owner.shared_texts("linux-x86_64") for owner in owners)
    texts = (t for owner in owners for t in owner.shared_texts("linux-x86_64"))
    return dict.fromkeys(texts, b"text\n")


def test_the_nvidia_check_gets_the_hubs_versions() -> None:
    """Build-DirectML.ps1 compares NVIDIA's texts at the hub's pins, never at a literal version."""
    build = (ROOT / "scripts/windows/Build-DirectML.ps1").read_text(encoding="utf-8")
    assert "$pins['CUDA_VERSION']" in build
    assert not re.search(r"-Cud(a|nn)Version\s+['\"]?\d", build)


def test_windows_nvidia_native_inventory_requires_the_original_sdk_texts() -> None:
    """The observed CUDA/cuDNN closure is covered without accepting a new major DLL."""
    components, supplied = notices.load_components(
        ROOT / "packaging/third-party-native.toml"
    )
    directory = "runtime/Lib/site-packages/cv2/bin"
    cuda = [
        "cublas64_13.dll",
        "cublasLt64_13.dll",
        "cufft64_12.dll",
        "nppc64_13.dll",
        "nppial64_13.dll",
    ]
    cudnn = ["cudnn64_9.dll"]
    native = {f"{directory}/{name}" for name in cuda + cudnn}
    licenses = {"licenses/cuda/LICENSE", "licenses/cudnn/LICENSE"}
    package = notices.Package(
        platform="windows-x64-directml", files=native | licenses, native=native
    )
    text = notices.generate([package], components, supplied)
    assert "- NVIDIA CUDA runtime libraries | LicenseRef-NVIDIA-CUDA-" in text
    assert "- NVIDIA cuDNN runtime | LicenseRef-NVIDIA-cuDNN-" in text
    assert all(len(notices.covering(path, components)) == 1 for path in native)
    assert not notices.covering(f"{directory}/cublas64_14.dll", components)
    components, supplied = notices.load_components(
        ROOT / "packaging/third-party-native.toml"
    )
    package.files.remove("licenses/cudnn/LICENSE")
    with pytest.raises(notices.NoticeError, match="missing required text"):
        notices.generate([package], components, supplied)


def test_the_codecs_inside_ffmpeg_are_listed_with_their_texts() -> None:
    """The catalogue names what is linked into FFmpeg's DLLs, so no row of the table has to."""
    components, supplied = notices.load_components(NATIVE)
    folder = "runtime/Lib/site-packages/cv2/bin"
    codecs = {
        "dav1d": "dav1d",
        "libvpl": "Intel Video Processing Library (libvpl)",
        "x264": "x264",
        "x265": "x265",
    }

    def listed(name: str, *, without: str = "") -> str:
        native = {f"{folder}/{name}"}
        texts = {
            text
            for component in notices.covering(f"{folder}/{name}", components)
            for text in component.shared_texts("windows-x64")
        }
        package = notices.Package(
            platform="windows-x64", files=native | texts - {without}, native=native
        )
        return notices.generate([package], components, supplied)

    text = listed("avcodec-63.dll")
    for ident, name in codecs.items():
        assert f"- {name} | " in text
        assert f"windows-x64: licenses/{ident}/" in text
    assert "- FFmpeg | " in listed("avformat-63.dll")
    assert "- x264 | " not in listed("avformat-63.dll")
    with pytest.raises(notices.NoticeError, match="missing required text"):
        listed("avcodec-63.dll", without="licenses/x264/x86inc.asm.txt")


def test_check_accepts_a_package_matching_its_notice(
    tmp_path: Path, native_toml: Path
) -> None:
    """A package and the notice generated from it agree."""
    assert _problems(_shipped(tmp_path, native_toml)) == []


def test_check_accepts_a_windows_zip(tmp_path: Path, native_toml: Path) -> None:
    """The zip reader and platform label work like the tar ones."""
    members = {
        k.replace("runtime/lib/python3.15/", "runtime/Lib/"): v
        for k, v in _members().items()
    }
    members.pop("runtime/lib/libfixture.so.1")
    members.pop("runtime/RUNTIME-LICENSE")
    built = _zip(tmp_path / "pre-windows-x64.zip", members)
    components, supplied = notices.load_components(native_toml)
    notice = notices.generate([notices.read_package(built)], components, supplied)
    package = _zip(
        tmp_path / "orchestrant-0.0.1-windows-x64.zip",
        {**members, notices.NOTICE_NAME: notice.encode()},
    )
    assert "| windows-x64" in notice
    assert _problems(package) == []


@pytest.mark.parametrize(
    ("filename", "label"),
    [
        ("orchestrant-0.0.1-linux-x86_64.tar.gz", "linux-x86_64"),
        ("orchestrant-gpu-amd-0.0.1-linux-x86_64.tar.gz", "linux-x86_64-amd"),
        ("orchestrant-gpu-nvidia-0.0.1-linux-x86_64.tar.gz", "linux-x86_64-nvidia"),
        ("orchestrant-gpu-nvidia-0.0.1-linux-aarch64.tar.gz", "linux-aarch64-nvidia"),
        ("orchestrant-directml-0.0.1-windows-x64.zip", "windows-x64-directml"),
        ("orchestrant-directml-amd-0.0.1-windows-x64.zip", "windows-x64-directml-amd"),
        (
            "orchestrant-directml-nvidia-0.0.1-windows-x64.zip",
            "windows-x64-directml-nvidia",
        ),
        ("orchestrant-0.0.1-windows-arm64.zip", "windows-arm64"),
    ],
)
def test_inventory_labels_distinguish_package_variants(
    filename: str, label: str
) -> None:
    """The actual GPU archive names do not collide with their CPU platform labels."""
    assert notices.platform_of(Path(filename)) == label


@pytest.mark.parametrize(
    "filename",
    [
        "orchestrant-gpu-amd-0.0.1-linux-aarch64.tar.gz",
        "orchestrant-gpu-nvidia-0.0.1-windows-arm64.zip",
        "orchestrant-directml-0.0.1-windows-arm64.zip",
        "orchestrant-directml-amd-0.0.1-windows-arm64.zip",
        "orchestrant-directml-nvidia-0.0.1-windows-arm64.zip",
        "orchestrant-directml-intel-0.0.1-windows-x64.zip",
        "orchestrant-directml-amd-nvidia-0.0.1-windows-x64.zip",
        "orchestrant-gpu-unknown-0.0.1-linux-x86_64.tar.gz",
    ],
)
def test_inventory_rejects_unsupported_gpu_names(filename: str) -> None:
    """Unsupported devices and architectures cannot be mislabeled as CPU."""
    with pytest.raises(notices.NoticeError, match=r"unsupported|require"):
        notices.platform_of(Path(filename))


def test_notice_checks_cpu_amd_and_directml_independently(
    tmp_path: Path, native_toml: Path
) -> None:
    """A common notice can describe different distributions and native components per variant."""
    cpu = _members(extra=_dist("onnxruntime-dnnl", "1.31"))
    amd = _members(
        extra={**_dist("onnxruntime", "1.31"), **_dist("pip", "26.0"), PLUGIN: ELF}
    )
    windows = {
        key.replace("runtime/lib/python3.15/", "runtime/Lib/"): value
        for key, value in _members().items()
        if key not in {"runtime/lib/libfixture.so.1", "runtime/RUNTIME-LICENSE"}
    }
    directml = {**windows, "runtime/DirectML.dll": b"MZ fixture"}
    paths = [
        _tar(tmp_path / "orchestrant-0.0.1-linux-x86_64.tar.gz", cpu),
        _tar(tmp_path / "orchestrant-gpu-amd-0.0.1-linux-x86_64.tar.gz", amd),
        _zip(tmp_path / "orchestrant-0.0.1-windows-x64.zip", windows),
        _zip(tmp_path / "orchestrant-directml-0.0.1-windows-x64.zip", directml),
    ]
    components, supplied = notices.load_components(native_toml)
    notice = notices.generate(
        [notices.read_package(path) for path in paths], components, supplied
    )
    assert "Fixture MIGraphX plugin | MIT | linux-x86_64-amd" in notice
    assert "windows-x64-directml" in notice
    assert "Fixture DirectML | MIT | windows-x64-directml" in notice
    for path, members in zip(paths, (cpu, amd, windows, directml), strict=True):
        writer = _zip if path.suffix == ".zip" else _tar
        writer(path, {**members, notices.NOTICE_NAME: notice.encode()})
        assert _problems(path) == []

    # A mislabeled package or a missing DirectML binary must not pass another variant's inventory.
    _tar(paths[1], {**cpu, notices.NOTICE_NAME: notice.encode()})
    assert any(
        "the notice lists Fixture MIGraphX plugin, which the package lacks" in problem
        for problem in _problems(paths[1])
    )
    _zip(paths[3], {**windows, notices.NOTICE_NAME: notice.encode()})
    assert any("Fixture DirectML" in problem for problem in _problems(paths[3]))


def test_duplicate_variant_label_requires_independent_vendor_checks(
    tmp_path: Path, native_toml: Path
) -> None:
    """Two vendor builds of DirectML share a label but cannot overwrite each other at generation."""
    nvidia = tmp_path / "nvidia"
    amd = tmp_path / "amd"
    nvidia.mkdir()
    amd.mkdir()
    filename = "orchestrant-directml-0.0.1-windows-x64.zip"
    first = _zip(nvidia / filename, _members())
    second = _zip(amd / filename, _members(extra=_dist("different", "1.0")))
    components, supplied = notices.load_components(native_toml)
    with pytest.raises(notices.NoticeError, match="duplicate package inventory label"):
        notices.generate(
            [notices.read_package(first), notices.read_package(second)],
            components,
            supplied,
        )
    components, supplied = notices.load_components(native_toml)
    notice = notices.generate([notices.read_package(first)], components, supplied)
    _zip(first, {**_members(), notices.NOTICE_NAME: notice.encode()})
    _zip(
        second,
        {
            **_members(extra=_dist("different", "1.0")),
            notices.NOTICE_NAME: notice.encode(),
        },
    )
    assert _problems(first) == []
    assert any(
        "different 1.0 is not in the notice" in problem for problem in _problems(second)
    )


def test_windows_gpu_vendor_inventories_are_distinct(
    tmp_path: Path, native_toml: Path
) -> None:
    """Both GPU images can contribute different runtime bytes to one exact notice."""
    common = {
        key.replace("runtime/lib/python3.15/", "runtime/Lib/"): value
        for key, value in _members().items()
        if key not in {"runtime/lib/libfixture.so.1", "runtime/RUNTIME-LICENSE"}
    }
    amd = {**common, "runtime/DirectML.dll": b"MZ fixture"}
    nvidia_dist = {
        key.replace("runtime/lib/python3.15/", "runtime/Lib/"): value
        for key, value in _dist("nvidia-extra", "1.0").items()
    }
    nvidia = {**amd, **nvidia_dist}
    paths = [
        _zip(tmp_path / "orchestrant-directml-amd-0.0.1-windows-x64.zip", amd),
        _zip(tmp_path / "orchestrant-directml-nvidia-0.0.1-windows-x64.zip", nvidia),
    ]
    components, supplied = notices.load_components(native_toml)
    notice = notices.generate(
        [notices.read_package(p) for p in paths], components, supplied
    )
    for path, members in zip(paths, (amd, nvidia), strict=True):
        _zip(path, {**members, notices.NOTICE_NAME: notice.encode()})
        assert _problems(path) == []
    _zip(paths[0], {**nvidia, notices.NOTICE_NAME: notice.encode()})
    assert any(
        "nvidia-extra 1.0 is not in the notice" in p for p in _problems(paths[0])
    )
    _zip(paths[1], {**amd, notices.NOTICE_NAME: notice.encode()})
    assert any("notice lists nvidia-extra 1.0" in p for p in _problems(paths[1]))


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        ({"extra": _dist("gamma", "3.0")}, "gamma 3.0 is not in the notice"),
        (
            {"extra": {"runtime/lib/libstray.so": ELF}},
            "no listed native component covers runtime/lib/libstray.so",
        ),
        (
            {"extra": {f"{SITE}/stray/_unowned.so": ELF}},
            f"covers {SITE}/stray/_unowned.so",
        ),
        (
            {"drop": ("licenses/bare-LICENSE",)},
            "bare's text licenses/bare-LICENSE is missing",
        ),
        (
            {"drop": ("runtime/RUNTIME-LICENSE",)},
            "Fixture runtime's text runtime/RUNTIME-LICENSE is missing",
        ),
        (
            {"drop": ("runtime/lib/libfixture.so.1",)},
            "the notice lists Fixture runtime, which the package lacks",
        ),
    ],
)
def test_check_rejects_a_package_its_notice_does_not_describe(
    tmp_path: Path, native_toml: Path, change: dict, expected: str
) -> None:
    """Every component the package gains or loses after the notice was written is a failure."""
    notice = _notice(tmp_path, native_toml, _members())
    members = {**_members(**change), notices.NOTICE_NAME: notice}
    problems = _problems(
        _tar(tmp_path / "orchestrant-0.0.1-linux-x86_64.tar.gz", members)
    )
    assert any(expected in problem for problem in problems), problems


def test_check_rejects_a_dropped_wheel_text(tmp_path: Path, native_toml: Path) -> None:
    """A distribution whose own license file disappears no longer matches the notice."""
    notice = _notice(tmp_path, native_toml, _members())
    members = _members(drop=(f"{SITE}/alpha-1.0.dist-info/licenses/LICENSE",))
    problems = _problems(
        _tar(
            tmp_path / "orchestrant-0.0.1-linux-x86_64.tar.gz",
            {**members, notices.NOTICE_NAME: notice},
        )
    )
    assert any("alpha's text" in problem for problem in problems), problems


RUST_FILES = {
    f"{SITE}/orchestrant/_oxidant.cpython-315-x86_64-linux-gnu.so": ELF,
    f"{SITE}/{notices.CRATE_MANIFEST}": json.dumps(
        {"packages": [{"files": [{"path": "tract@0.1.0/package/LICENSE"}]}]}
    ).encode(),
    f"{SITE}/orchestrant/_oxidant_licenses/tract@0.1.0/package/LICENSE": b"MIT",
}


@pytest.mark.parametrize(
    ("changed", "expected"),
    [
        ({}, None),
        ({"manifest.json": None}, "orchestrant._oxidant has no crate notices"),
        ({"manifest.json": b'{"packages": []}'}, "names no crate text"),
        ({"package/LICENSE": None}, "the crate text"),
    ],
    ids=["complete", "no_manifest", "empty_manifest", "no_text"],
)
def test_check_requires_the_notices_of_the_rust_crates(
    tmp_path: Path,
    native_toml: Path,
    capsys: pytest.CaptureFixture[str],
    changed: dict[str, bytes | None],
    expected: str | None,
) -> None:
    """A package with the Rust module carries its crates' manifest and every text that it names."""
    members = {**_members(), **RUST_FILES}
    record = next(
        name for name in members if re.search(r"/orchestrant-.*/RECORD$", name)
    )
    members[record] += (
        f"\n{next(iter(RUST_FILES)).removeprefix(SITE + '/')},,\n".encode()
    )
    for end, data in changed.items():
        path = next(name for name in RUST_FILES if name.endswith(end))
        members.pop(path)
        if data is not None:
            members[path] = data
    code = notices.main(["check", str(_shipped(tmp_path, native_toml, members))])
    errors = capsys.readouterr().err
    assert (code, errors) == (0, "") if expected is None else expected in errors


def test_check_rejects_a_package_without_a_notice(tmp_path: Path) -> None:
    """The notice must be in the package, not only in the repository."""
    problems = _problems(
        _tar(tmp_path / "orchestrant-0.0.1-linux-x86_64.tar.gz", _members())
    )
    assert problems == [
        f"linux-x86_64: the package ships no {notices.NOTICE_NAME} at its root"
    ]


def test_check_reports_a_malformed_notice(tmp_path: Path) -> None:
    """A notice without its sections is a finding, not a crash."""
    members = {**_members(), notices.NOTICE_NAME: b"not a notice\n"}
    problems = _problems(
        _tar(tmp_path / "orchestrant-0.0.1-linux-x86_64.tar.gz", members)
    )
    assert len(problems) == 1
    assert "no distribution or native-component section" in problems[0]


def test_generate_refuses_a_wheel_without_text_or_supplied_text(
    tmp_path: Path, native_toml: Path
) -> None:
    """A distribution with no license text anywhere stops generation."""
    built = _tar(
        tmp_path / "pre-linux-x86_64.tar.gz",
        _members(extra=_dist("gamma", "3.0", text=False)),
    )
    components, supplied = notices.load_components(native_toml)
    with pytest.raises(notices.NoticeError, match=r"gamma 3\.0 ships no license text"):
        notices.generate([notices.read_package(built)], components, supplied)


def test_generate_refuses_an_uncovered_binary(
    tmp_path: Path, native_toml: Path
) -> None:
    """Generation cannot leave a native binary out."""
    built = _tar(
        tmp_path / "pre-linux-x86_64.tar.gz",
        _members(extra={"runtime/bin/python3.15.bin": ELF}),
    )
    components, supplied = notices.load_components(native_toml)
    with pytest.raises(
        notices.NoticeError,
        match=r"no native component covers runtime/bin/python3\.15\.bin",
    ):
        notices.generate([notices.read_package(built)], components, supplied)


def test_glob_star_stays_inside_one_directory() -> None:
    """``*.exe`` names root launchers, not every executable below them."""
    assert notices.glob_match("yolo-monitor.exe", "*.exe")
    assert not notices.glob_match("runtime/python.exe", "*.exe")


def test_package_names_must_carry_a_platform(tmp_path: Path) -> None:
    """A package whose platform is unknown cannot be inventoried."""
    with pytest.raises(notices.NoticeError, match="not a"):
        notices.read_package(_tar(tmp_path / "orchestrant.tar.gz", _members()))


def test_tracked_notice_ships_with_every_package() -> None:
    """app.json copies the notice, each supplied text and the native table's texts into the bundle."""
    data = json.loads((ROOT / "packaging" / "app.json").read_text(encoding="utf-8"))[
        "data"
    ]
    shipped = {(item["from"], item["to"]) for item in data if "from" in item}
    assert ("packaging/THIRD-PARTY-NOTICES.txt", notices.NOTICE_NAME) in shipped
    for text in (ROOT / "packaging" / "licenses").iterdir():
        assert (f"packaging/licenses/{text.name}", f"licenses/{text.name}") in shipped
    assert {"catalogue": NATIVE.relative_to(ROOT).as_posix(), "to": "licenses"} in data


def test_the_lock_row_ships_the_model_and_both_of_its_texts() -> None:
    """The bundle builders copy what models.lock names, so the lock must name all three."""
    data = json.loads((ROOT / "packaging" / "app.json").read_text(encoding="utf-8"))[
        "data"
    ]
    assert {
        "lock": "resources/models/models.lock",
        "to": "share/orchestrant/models",
    } in data
    lock = ROOT / "resources" / "models" / "models.lock"
    rows = [
        line.split()
        for line in lock.read_text(encoding="utf-8").splitlines()
        if line and not line.startswith("#")
    ]
    suffixes = {Path(row[1]).suffix for row in rows}
    assert {".onnx", ".LICENSE", ".NOTICE"} <= suffixes
    assert len({Path(row[1]).stem for row in rows}) == 1


def test_standalone_python_native_licenses_are_inventoried(tmp_path: Path) -> None:
    """The observed fallback's native libraries each carry their original texts."""
    libraries = (
        "runtime/lib/libtcl9.0.so",
        "runtime/lib/libtcl9tk9.0.so",
        "runtime/lib/itcl4.3.5/libtcl9itcl4.3.5.so",
        "runtime/lib/thread3.0.4/libtcl9thread3.0.4.so",
        "runtime/lib/libpcre2-8.so.0",
    )
    components, supplied = notices.load_components(
        ROOT / "packaging" / "third-party-native.toml"
    )
    members = dict.fromkeys(libraries, ELF)
    for path in libraries:
        owners = notices.covering(path, components)
        assert len([owner for owner in owners if not owner.linked]) == 1
        members.update(_required(path, components))
    built = _tar(tmp_path / "pre-linux-x86_64.tar.gz", members)
    notice = notices.generate([notices.read_package(built)], components, supplied)
    for path in members:
        if path.startswith("licenses/"):
            assert path in notice
    shipped = _tar(
        tmp_path / "orchestrant-0.0.1-linux-x86_64.tar.gz",
        {**members, notices.NOTICE_NAME: notice.encode()},
    )
    assert _problems(shipped) == []
    removed = "licenses/tcl/license.terms"
    del members[removed]
    missing = _tar(
        tmp_path / "missing-linux-x86_64.tar.gz",
        {**members, notices.NOTICE_NAME: notice.encode()},
    )
    assert any(removed in problem for problem in _problems(missing))
    del members["licenses/itcl/doc/license.terms"]
    components, supplied = notices.load_components(
        ROOT / "packaging" / "third-party-native.toml"
    )
    with pytest.raises(notices.NoticeError, match=r"itcl/doc/license\.terms"):
        notices.generate(
            [
                notices.read_package(
                    _tar(tmp_path / "incomplete-linux-x86_64.tar.gz", members)
                )
            ],
            components,
            supplied,
        )


def test_the_amd_plugin_module_is_inventoried_with_every_text(tmp_path: Path) -> None:
    """The module beside the chain ORT belongs to no wheel: one component covers it and asks for all its texts."""
    components, supplied = notices.load_components(
        ROOT / "packaging" / "third-party-native.toml"
    )
    (owner,) = notices.covering(PLUGIN, components)
    texts = _required(PLUGIN, components)
    removed = "licenses/onnxruntime-ep-amdgpu/protobuf/utf8_range/LICENSE"
    assert {"licenses/onnxruntime-ep-amdgpu/LICENSE", removed} < set(texts)
    old_form = f"{SITE}/onnxruntime/capi/libonnxruntime_providers_migraphx.so"
    assert not notices.covering(old_form, components)
    members = {**_dist("onnxruntime", "1.31.1"), PLUGIN: ELF, **texts}
    name = "orchestrant-gpu-amd-0.0.1-linux-x86_64.tar.gz"
    built = notices.read_package(_tar(tmp_path / name, members))
    assert built.platform == "linux-x86_64-amd"
    assert notices.native_files(built) == [PLUGIN]
    notice = notices.generate([built], components, supplied)
    assert f"- {owner.name} | {owner.license} | linux-x86_64-amd" in notice
    assert all(path in notice for path in texts)
    shipped = _tar(tmp_path / name, {**members, notices.NOTICE_NAME: notice.encode()})
    assert _problems(shipped) == []
    del members[removed]
    lacking = _tar(tmp_path / name, {**members, notices.NOTICE_NAME: notice.encode()})
    assert any(removed in problem for problem in _problems(lacking))
    components, supplied = notices.load_components(
        ROOT / "packaging" / "third-party-native.toml"
    )
    with pytest.raises(notices.NoticeError, match="utf8_range/LICENSE"):
        notices.generate([notices.read_package(lacking)], components, supplied)


def test_a_package_with_the_plugin_module_needs_its_component_row(
    tmp_path: Path, native_toml: Path
) -> None:
    """Without a row for it the module stops generation, and a notice written before it fails the check."""
    name = "orchestrant-gpu-amd-0.0.1-linux-x86_64.tar.gz"
    native_toml.write_text(
        NATIVE_TOML.replace("libmigraphx-ep.so", "libother-ep.so"), encoding="utf-8"
    )
    components, supplied = notices.load_components(native_toml)
    with_module = _tar(tmp_path / name, _members(extra={PLUGIN: ELF}))
    with pytest.raises(
        notices.NoticeError, match=f"no native component covers {PLUGIN}"
    ):
        notices.generate([notices.read_package(with_module)], components, supplied)
    before = _tar(tmp_path / name, _members())
    notice = notices.generate([notices.read_package(before)], components, supplied)
    members = {**_members(extra={PLUGIN: ELF}), notices.NOTICE_NAME: notice.encode()}
    problems = _problems(_tar(tmp_path / name, members))
    assert problems == [f"linux-x86_64-amd: no listed native component covers {PLUGIN}"]


def test_the_table_repeats_nothing_from_the_hubs_catalogue() -> None:
    """The hub's own check: a row with an answer or a name that the license catalogue has is a copy."""
    assert native_check.main([str(NATIVE)]) == 0


def test_a_row_with_only_an_id_takes_the_catalogues_answers(tmp_path: Path) -> None:
    """Name, license, source and texts come from the hub, and every text of the system must ship."""
    table = tmp_path / "native.toml"
    table.write_text(ZLIB_TOML, encoding="utf-8")
    components, supplied = notices.load_components(table)
    (zlib,) = components
    (text,) = zlib.shared_texts("linux-x86_64-amd")
    assert text.startswith("licenses/zlib/")
    assert zlib.source.startswith("https://")
    members = {"runtime/lib/libz.so.1": ELF, text: b"text\n"}
    built = _tar(tmp_path / "pre-linux-x86_64.tar.gz", members)
    notice = notices.generate([notices.read_package(built)], components, supplied)
    assert "- zlib | Zlib | linux-x86_64\n" in notice
    assert "    notice: Fixture words.\n" in notice
    assert f"    linux-x86_64: {text}\n" in notice
    del members[text]
    built = _tar(tmp_path / "pre-linux-x86_64.tar.gz", members)
    with pytest.raises(notices.NoticeError, match=f"missing required text {text}"):
        notices.generate([notices.read_package(built)], components, supplied)


def test_a_row_must_name_the_system_of_every_package_it_covers(tmp_path: Path) -> None:
    """The bundle builder copies a row's texts only for its platforms, so another system would get none."""
    table = tmp_path / "native.toml"
    table.write_text(ZLIB_TOML.replace("lib/libz.so*", "zlib1.dll"), encoding="utf-8")
    components, supplied = notices.load_components(table)
    files = {"runtime/zlib1.dll"}
    package = notices.Package(platform="windows-x64", files=files, native=files)
    with pytest.raises(
        notices.NoticeError, match="zlib's row names no windows platform"
    ):
        notices.generate([package], components, supplied)


def test_the_tracked_notice_gives_todays_answers() -> None:
    """The table and the hub's catalogue are its sources, so a change of either writes it anew."""
    text = (ROOT / "packaging" / "THIRD-PARTY-NOTICES.txt").read_text(encoding="utf-8")
    components, _ = notices.load_components(NATIVE)
    today = notices.refresh(text, components)
    assert notices.sources.with_sources(today, NATIVE) == text, (
        "run: python scripts/third_party_notices.py refresh"
    )


def _row(name: str, files: list[str], **more: object) -> object:
    """A component row with a text of its own at runtime/OWN."""
    return notices.Component(
        name, "MIT", "https://example.invalid", files, ["runtime/OWN"], **more
    )


def test_refresh_follows_renamed_split_and_merged_rows() -> None:
    """A row keeps the packages of every old row it shares files with, and a file no row names stops it."""
    before = notices.render(
        [],
        [
            _row(
                "Pair",
                ["lib/a*", "lib/b*"],
                platforms={"linux-x86_64": ["licenses/pair", "runtime/OWN"]},
            ),
            _row("One 1.0", ["lib/c1"], platforms={"linux-aarch64": []}),
            _row("One 2.0", ["lib/c2"], platforms={"linux-x86_64": []}),
        ],
    )
    table = [
        _row("A", ["lib/a*"], shared={"linux": ["licenses/a/LICENSE"]}),
        _row("B", ["lib/b*"]),
        _row("One", ["lib/c1", "lib/c2"]),
        _row("Never packaged", ["lib/d*"]),
    ]
    _, rows = notices.parse(notices.refresh(before, table))
    assert {row.name: row.platforms for row in rows} == {
        "A": {"linux-x86_64": ["licenses/a/LICENSE", "runtime/OWN"]},
        "B": {"linux-x86_64": ["runtime/OWN"]},
        "One": {"linux-aarch64": [], "linux-x86_64": []},
    }
    with pytest.raises(notices.NoticeError, match="no longer covers all files of Pair"):
        notices.refresh(before, table[1:])


def test_refresh_gives_a_linked_library_the_packages_of_its_file() -> None:
    """A linked library follows the file that holds it, on its own systems, never another row of its name."""
    linux = {"linux": ["licenses/zlib/LICENSE"]}
    both = linux | {"windows": ["licenses/zlib/LICENSE"]}
    table = [
        _row("Tcl", ["lib/libtcl.so"], shared={"linux": []}),
        _row("zlib", ["lib/libtcl.so"], shared=linux, linked=True),
        _row("Python", ["bin/python*", "python*.dll"], shared=both),
        _row("SQLite", ["bin/python*", "python*.dll"], shared=linux, linked=True),
        _row("zlib", ["lib/libz.so*"], shared=linux),
    ]
    labels = {"linux-x86_64": [], "windows-x64": []}
    before = notices.render(
        [],
        [
            _row("Tcl", ["lib/libtcl.so"], platforms={"linux-x86_64-amd": []}),
            _row("Python", ["bin/python*", "python*.dll"], platforms=labels),
            _row("zlib", ["lib/libz.so*"], platforms={"linux-aarch64": []}),
        ],
    )
    text = notices.refresh(before, table)
    _, rows = notices.parse(text)
    assert [(row.name, sorted(row.platforms)) for row in rows] == [
        ("Tcl", ["linux-x86_64-amd"]),
        ("zlib", ["linux-x86_64-amd"]),
        ("Python", ["linux-x86_64", "windows-x64"]),
        ("SQLite", ["linux-x86_64"]),
        ("zlib", ["linux-aarch64"]),
    ]
    assert notices.refresh(text, table) == text


def test_refresh_reads_no_package(tmp_path: Path, native_toml: Path) -> None:
    """The command writes the notice in place; it takes no package, and the other two modes need one."""
    notice = tmp_path / "notice.txt"
    before = _notice(tmp_path, native_toml, _members())
    notice.write_bytes(before.replace(b"Fixture runtime | MIT", b"Fixture runtime | X"))
    options = ["--native", str(native_toml), "--output", str(notice)]
    assert notices.main(["refresh", *options]) == 0
    assert notice.read_bytes() == before
    for wrong in (["refresh", "package.zip"], ["generate"], ["check"]):
        with pytest.raises(SystemExit):
            notices.main([*wrong, *options])


def test_tracked_notice_parses_and_names_supplied_texts() -> None:
    """The tracked notice is well formed and points at every text this repo supplies."""
    text = (ROOT / "packaging" / "THIRD-PARTY-NOTICES.txt").read_text(encoding="utf-8")
    dists, components = notices.parse(text)
    assert dists
    assert components
    referenced = {
        path for dist in dists for paths in dist.texts.values() for path in paths
    }
    for supplied in (ROOT / "packaging" / "licenses").iterdir():
        assert f"licenses/{supplied.name}" in referenced


def _icon_zip(tmp_path: Path, launchers: dict[str, bytes]) -> Path:
    path = tmp_path / "orchestrant-0.0.1-windows-x64.zip"
    with zipfile.ZipFile(path, "w") as archive:
        for name, data in launchers.items():
            archive.writestr(f"orchestrant-0.0.1-windows-x64/{name}", data)
        archive.writestr(
            "orchestrant-0.0.1-windows-x64/runtime/python.exe",
            pe_fixture.icon_pe(b"other"),
        )
    return path


def test_launcher_icon_accepts_the_logo() -> None:
    """The PE reader finds the logo the hub embeds verbatim."""
    logo = (ROOT / "images" / "logo.png").read_bytes()
    assert icon.icon_images(pe_fixture.icon_pe(logo)) == [logo]


def test_launcher_icon_check_passes_and_fails(tmp_path: Path) -> None:
    """Every root launcher must embed the logo; deeper executables are not launchers."""
    logo = (ROOT / "images" / "logo.png").read_bytes()
    good = _icon_zip(tmp_path, {"yolo-monitor.exe": pe_fixture.icon_pe(logo)})
    assert icon.check(good, logo) == []
    bad = _icon_zip(
        tmp_path,
        {
            "yolo-monitor.exe": pe_fixture.icon_pe(logo),
            "orchestrant-bench.exe": pe_fixture.icon_pe(b"x"),
        },
    )
    assert [p.split(":")[0] for p in icon.check(bad, logo)] == [
        "orchestrant-0.0.1-windows-x64/orchestrant-bench.exe"
    ]
    assert icon.check(_icon_zip(tmp_path, {}), logo) == [
        f"{good.name}: no launcher EXE at the bundle root"
    ]
    broken = _icon_zip(tmp_path, {"yolo-monitor.exe": b"MZ not a PE"})
    assert "unreadable PE" in icon.check(broken, logo)[0]
