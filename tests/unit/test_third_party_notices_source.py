"""Where the packages' GNU, Mozilla and similar code has its source, and the libraries inside the wheels."""

from __future__ import annotations

import io
import re
import sys
import tarfile
import zipfile
from typing import TYPE_CHECKING

import pytest

from .third_party_notices_fixtures import (
    ELF,
    NATIVE_TOML,
    ROOT,
    SITE,
    _members,
    _tar,
    notices,
)


if TYPE_CHECKING:
    from pathlib import Path


sources = sys.modules["third_party_notices_source"]
core = sys.modules["third_party_notices_core"]
WINDOWS = "runtime/Lib/site-packages"
CODEC = f"{SITE}/alpha.libs/libcodec-0a1b2c3d.so.62"
CODEC_ROW = """
[[component]]
name = "Codec, in alpha's wheel"
version = "8.1.1"
license = "LGPL-2.1-or-later"
source = "https://example.invalid/codec-8.1.1.tar.gz"
files = ["runtime/lib/python3.*/site-packages/alpha.libs/libcodec-0a1b2c3d.so.62"]
text = ["runtime/lib/python3.*/site-packages/alpha-*.dist-info/licenses/LICENSE"]
"""


def _table(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "native.toml"
    path.write_text(NATIVE_TOML + text, encoding="utf-8")
    return path


def _with_codec() -> dict[str, bytes]:
    """The fixture package with a library that alpha's build tool copied into the wheel, named in its RECORD."""
    members = _members(extra={CODEC: ELF})
    record = f"{SITE}/alpha-1.0.dist-info/RECORD"
    members[record] += b"\nalpha.libs/libcodec-0a1b2c3d.so.62,,"
    return members


def _built(tmp_path: Path, members: dict[str, bytes]) -> Path:
    return _tar(tmp_path / "app-1-linux-x86_64.tar.gz", members)


def test_a_library_inside_a_wheel_needs_a_row_and_is_listed_with_its_source(
    tmp_path: Path,
) -> None:
    """The wheel's RECORD claims the library, yet no license of the wheel covers it."""
    built = _built(tmp_path, _with_codec())
    output = tmp_path / "NOTICES.txt"
    options = [str(built), "--output", str(output), "--native"]
    assert notices.main(["generate", *options, str(_table(tmp_path, ""))]) == 1
    assert notices.main(["generate", *options, str(_table(tmp_path, CODEC_ROW))]) == 0
    text = output.read_text(encoding="utf-8")
    assert "- Codec, in alpha's wheel | LGPL-2.1-or-later | linux-x86_64\n" in text
    assert "    source: https://example.invalid/codec-8.1.1.tar.gz\n" in text


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("codec-8.1.1.tar.gz", "codec.git"),
        ("codec-8.1.1.tar.gz", "codec-8.1.tar.gz"),
        ('version = "8.1.1"\n', ""),
    ],
)
def test_a_gnu_row_needs_the_source_of_its_version(
    tmp_path: Path, old: str, new: str
) -> None:
    """A project's page, another version or a row without a version is refused."""
    assert old in CODEC_ROW
    with pytest.raises(notices.NoticeError, match="the source is not that of version"):
        notices.load_components(_table(tmp_path, CODEC_ROW.replace(old, new)))


def test_a_distribution_under_a_gnu_or_mozilla_license_names_its_source(
    tmp_path: Path,
) -> None:
    """A python_source row gives the address, and a shipped notice without it fails the check."""
    members = _with_codec()
    del members[CODEC]
    metadata = f"{SITE}/alpha-1.0.dist-info/METADATA"
    members[metadata] = members[metadata].replace(b": MIT", b": MPL-2.0 AND MIT")
    built = _built(tmp_path, members)
    output = tmp_path / "NOTICES.txt"
    options = [str(built), "--output", str(output), "--native"]
    assert notices.main(["generate", *options, str(_table(tmp_path, ""))]) == 1
    fixed = '[[python_source]]\nname = "Alpha"\nsource = "https://example.invalid/alpha-{version}.tar.gz"\n'
    stale = fixed.replace("{version}", "0.9")
    assert notices.main(["generate", *options, str(_table(tmp_path, stale))]) == 1
    table = str(_table(tmp_path, fixed))
    assert notices.main(["generate", *options, table]) == 0
    text = output.read_text(encoding="utf-8")
    assert "    source: https://example.invalid/alpha-1.0.tar.gz\n" in text
    dists, _ = notices.parse(text)
    assert all("source" not in dist.texts for dist in dists)
    refresh = ["refresh", "--output", str(output), "--native", table]
    assert notices.main(refresh) == 0
    assert output.read_text(encoding="utf-8") == text

    package = notices.read_package(built)
    package.contents[notices.NOTICE_NAME] = text.encode()
    assert notices.check(package) == []
    mute = text.replace("    source: https://example.invalid/alpha-1.0.tar.gz\n", "")
    package.contents[notices.NOTICE_NAME] = mute.encode()
    assert notices.check(package) == [
        "linux-x86_64: alpha==1.0 (MPL-2.0 AND MIT) names no source"
    ]


@pytest.mark.parametrize(
    ("words", "asks"),
    [
        ("GNU Lesser General Public License v3 (LGPLv3)", True),
        ("Mozilla Public License 2.0 (MPL 2.0)", True),
        ("Eclipse Public License 1.0 or CPL", True),
        ("BSD License", False),
        ("MIT-CMU", False),
        ("Python Software Foundation License", False),
    ],
)
def test_a_license_in_free_words_asks_for_the_source(words: str, *, asks: bool) -> None:
    """Python packages name their license in words, not by its SPDX id."""
    text = f"- demo==1 | {words} | linux-x86_64\n    linux-x86_64: LICENSE\n"
    assert bool(sources.silent(text)) is asks


def test_the_catalogue_s_addresses_are_joined_where_the_platforms_differ() -> None:
    """Linux and CPython's Windows build may ship two versions."""
    catalogue = notices.Catalogue()
    both = sources.shared_source(catalogue, "tcl", ["linux", "windows-python"])
    assert re.fullmatch(r"linux: https://\S+; windows-python: https://\S+", both)
    assert "gcc-" in sources.shared_source(catalogue, "gcc-runtime", ["linux"])


def test_the_tracked_notice_names_the_source_of_every_gnu_and_mozilla_entry() -> None:
    """It covers the codecs and Qt in opencv-python's wheel."""
    text = notices.NOTICE.read_text(encoding="utf-8")
    assert sources.silent(text) == []
    for part in ("ffmpeg-8.1.1", "opensource-src-5.15.19", "gcc-8.5.0-28", "tqdm-"):
        assert re.search(rf"    source: https://\S*{re.escape(part)}", text), part


def test_a_gnu_library_inside_a_wheel_is_named_with_the_hash_of_its_build() -> None:
    """Another build of the wheel then has no row until its source was looked up."""
    components, _ = notices.load_components(ROOT / "packaging/third-party-native.toml")
    grafted = [
        path
        for component in components
        if core.SOURCE_LICENSE.search(component.license)
        for path in component.files
        if ".libs/" in path
    ]
    assert grafted
    loose = [p for p in grafted if not re.search(r"-[0-9a-f]{8,32}[^/*]*$", p)]
    assert loose == []


@pytest.mark.parametrize(
    ("path", "name"),
    [
        (f"{SITE}/onnxruntime_genai/libonnxruntime-genai.so", "ONNX Runtime GenAI"),
        (f"{WINDOWS}/onnxruntime_genai/onnxruntime-genai.dll", "ONNX Runtime GenAI"),
        (f"{WINDOWS}/onnxruntime_genai/D3D12Core.dll", "Microsoft DirectX 12"),
        (f"{WINDOWS}/onnxruntime/capi/DirectML.dll", "Microsoft DirectML"),
    ],
)
def test_what_the_onnx_wheels_bring_along_has_a_row(path: str, name: str) -> None:
    """Their own texts name neither llguidance nor Microsoft's runtimes."""
    components, _ = notices.load_components(ROOT / "packaging/third-party-native.toml")
    assert sources.GRAFTED.search(path)
    (owner,) = notices.covering(path, components)
    assert owner.name.startswith(name)
    assert any(owner.shared.values())


def test_the_notice_names_directml_for_every_windows_cpu_package() -> None:
    """Both architectures ship ONNX Runtime's DirectML.dll; a notice made without the arm64 package missed it."""
    text = (ROOT / "packaging/THIRD-PARTY-NOTICES.txt").read_text(encoding="utf-8")
    _, components = notices.parse(text)
    (directml,) = [c for c in components if c.name == "Microsoft DirectML"]
    assert {"windows-arm64", "windows-x64"} <= set(directml.platforms)


SHIPPED = """
[[shipped]]
name = "Codec, in alpha's wheel"
version = "8.0.2"
source = "https://example.invalid/codec-8.0.2.tar.gz"
file = "*-windows-x64/*/codec-*.dll"
states = "8.0.2+1-0a1b2c3"
"""


def test_a_shipped_row_names_the_source_of_what_the_image_holds(tmp_path: Path) -> None:
    """The recipe may already be ahead of the image that the packages come from."""
    components, _ = notices.load_components(_table(tmp_path, CODEC_ROW + SHIPPED))
    (codec,) = [c for c in components if c.name.startswith("Codec")]
    assert codec.source == "https://example.invalid/codec-8.0.2.tar.gz"
    assert codec.license == "LGPL-2.1-or-later"


@pytest.mark.parametrize(
    ("old", "new", "words"),
    [
        ("codec-8.0.2.tar.gz", "codec-8.1.1.tar.gz", "the source is not that of"),
        ("Codec, in alpha's wheel", "Codek", "without a component: Codek"),
    ],
)
def test_a_wrong_shipped_row_is_refused(
    tmp_path: Path, old: str, new: str, words: str
) -> None:
    """Another version's source and a name that no component has."""
    table = _table(tmp_path, CODEC_ROW + SHIPPED.replace(old, new))
    with pytest.raises(notices.NoticeError, match=words):
        notices.load_components(table)


@pytest.mark.parametrize("stated", ["8.0.2+1-0a1b2c3", "8.1.1"])
def test_the_package_check_says_when_a_shipped_row_has_to_go(
    tmp_path: Path, stated: str, capsys: pytest.CaptureFixture[str]
) -> None:
    """A new image brings the recipe's version, and the library writes its version into the file."""
    package = tmp_path / "orchestrant-0.0.1-windows-x64.zip"
    with zipfile.ZipFile(package, "w") as archive:
        archive.writestr("app-1-windows-x64/bin/codec-63.dll", f"MZ\0{stated}\0")
        archive.writestr("app-1-windows-arm64/bin/codec-63.dll", "MZ")
    table = _table(tmp_path, CODEC_ROW + SHIPPED)
    old = stated == "8.1.1"
    assert len(sources.outdated(package, table)) == old
    assert notices.main(["check", str(package), "--native", str(table)]) == 1
    words = "codec-63.dll does not state 8.0.2+1-0a1b2c3"
    assert (words in capsys.readouterr().err) is old


NOTED = CODEC_ROW + 'notice = "Built with tool 3.1."\n'
WORDS = 'words = { "tool 3.1" = "tool 3.0" }\n'


def test_a_shipped_row_corrects_the_notice_s_words(tmp_path: Path) -> None:
    """Words that the notice no longer says stop it, because the catalogue has moved on."""
    components, _ = notices.load_components(_table(tmp_path, NOTED + SHIPPED + WORDS))
    (codec,) = [c for c in components if c.name.startswith("Codec")]
    assert codec.notice == "Built with tool 3.0."
    stale = _table(tmp_path, NOTED.replace("3.1", "3.2") + SHIPPED + WORDS)
    with pytest.raises(notices.NoticeError, match=r"no longer says tool 3\.1"):
        notices.load_components(stale)


@pytest.mark.parametrize(
    ("name", "stated", "old"),
    [
        ("app-1-linux-x86_64", b"8.0.2+1-0a1b2c3", False),
        ("app-1-linux-x86_64", b"8.1.1", True),
        ("app-1-linux-aarch64", b"8.1.1", False),
    ],
)
def test_a_shipped_row_is_checked_in_the_tar_that_it_names(
    tmp_path: Path, name: str, stated: bytes, *, old: bool
) -> None:
    """Another package is not opened for it."""
    package = tmp_path / f"{name}.tar.gz"
    with tarfile.open(package, "w:gz") as archive:
        for path, data in (("bin/app", b"none"), ("lib/codec.h", stated)):
            member = tarfile.TarInfo(f"{name}/{path}")
            member.size = len(data)
            archive.addfile(member, io.BytesIO(data))
    row = SHIPPED.replace(
        "*-windows-x64/*/codec-*.dll", "app-*-linux-x86_64/lib/codec.h"
    )
    assert bool(sources.outdated(package, _table(tmp_path, CODEC_ROW + row))) is old


def test_a_package_without_the_stating_file_is_reported(tmp_path: Path) -> None:
    """A renamed file would otherwise end the check without a word."""
    package = tmp_path / "app-1-windows-x64.zip"
    with zipfile.ZipFile(package, "w") as archive:
        archive.writestr("app-1-windows-x64/bin/other.dll", "MZ")
    (problem,) = sources.outdated(package, _table(tmp_path, CODEC_ROW + SHIPPED))
    assert "no file *-windows-x64/*/codec-*.dll" in problem


def test_the_tracked_notice_names_what_todays_images_hold() -> None:
    """Their FFmpeg states x265 4.2, their Python 3.15.2 and their GenAI 0.19.0; the recipe is ahead in all."""
    text = notices.NOTICE.read_text(encoding="utf-8")
    assert (
        "    source: https://github.com/Multicorewareinc/x265/releases/download/4.2/"
        in text
    )
    assert "CPython 3.15.2, whose module _dbm uses it" in text
    assert "3.15.3" not in text
    genai = "    source: https://github.com/microsoft/onnxruntime-genai/tree/v0.19.0, with UniLib from "
    assert genai in text
