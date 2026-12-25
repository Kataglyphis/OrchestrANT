"""Archive-backed notice rows: Debian packages read in memory, and bundled libraries checked against them."""

from __future__ import annotations

import hashlib
import io
import struct
import tarfile
from typing import TYPE_CHECKING

import pytest

from .third_party_notices_fixtures import (
    _dist,
    _members,
    _tar,
    binary,
    notices,
)


if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path


def _sha256(path: Path) -> str:
    """A file's SHA-256 as lowercase hex, as a row pins it."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _ar(members: list[tuple[str, bytes]]) -> bytes:
    """A Debian package's ar envelope: the magic, then a 60-byte header and the body for each member."""
    out = bytearray(b"!<arch>\n")
    for name, body in members:
        header = f"{name:<16}{0:<12}{0:<6}{0:<6}{100644:<8}{len(body):<10}`\n"
        out += header.encode("ascii") + body
        if len(body) % 2:
            out += b"\n"
    return bytes(out)


def _zst_tar(members: dict[str, bytes]) -> bytes:
    """A zstd-compressed tar of regular files, the form a Debian data member takes."""
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w:zst") as archive:
        for name, body in members.items():
            info = tarfile.TarInfo(name)
            info.size = len(body)
            archive.addfile(info, io.BytesIO(body))
    return raw.getvalue()


def _elf64(sections: list[tuple[str, int, bytes]]) -> bytes:
    """A little-endian ELF64 file with the given sections (name, type, bytes) and a section-name table."""
    names = [name for name, _, _ in sections] + [".shstrtab"]
    table = bytearray(b"\0")
    offsets: dict[str, int] = {}
    for name in names:
        offsets[name] = len(table)
        table += name.encode() + b"\0"
    body = bytearray()
    layout = []
    at = 64  # the ELF header
    for name, sh_type, data in sections:
        layout.append((name, sh_type, at, len(data)))
        body += data
        at += len(data)
    table_at = at
    body += table
    at += len(table)
    shoff = at + (-at) % 8
    body += b"\0" * (shoff - at)
    headers = struct.pack("<IIQQQQIIQQ", 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
    for name, sh_type, offset, size in layout:
        headers += struct.pack(
            "<IIQQQQIIQQ", offsets[name], sh_type, 0, 0, offset, size, 0, 0, 1, 0
        )
    headers += struct.pack(
        "<IIQQQQIIQQ", offsets[".shstrtab"], 3, 0, 0, table_at, len(table), 0, 0, 1, 0
    )
    ident = b"\x7fELF\x02\x01\x01" + b"\0" * 9
    ehdr = ident + struct.pack(
        "<HHIQQQIHHHHHH",
        3,
        62,
        1,
        0,
        0,
        shoff,
        0,
        64,
        0,
        0,
        64,
        len(sections) + 2,
        len(sections) + 1,
    )
    return ehdr + bytes(body) + headers


FAKE_BUILD_ID = bytes(range(20))


def _fake_elf(
    text: bytes = b"\x90" * 16,
    build_id: bytes = FAKE_BUILD_ID,
    *,
    runpath: bool = False,
    soname: str = "libfake.so.1",
) -> bytes:
    """A small ELF64 shared object with a build-id, a NEEDED libc and the given SONAME; RUNPATH only if asked, as a bundle adds it."""
    strings = bytearray(b"\0libc.so.6\0")
    soname_at = len(strings)
    strings += soname.encode() + b"\0"
    entries = [(1, 1), (14, soname_at)]
    if runpath:
        entries.append((29, len(strings)))
        strings += b"$ORIGIN\0"
    dynamic = b"".join(struct.pack("<qQ", tag, value) for tag, value in entries)
    dynamic += struct.pack("<qQ", 0, 0)
    note = struct.pack("<III", 4, len(build_id), 3) + b"GNU\0" + build_id
    return _elf64(
        [
            (".note.gnu.build-id", 7, note),
            (".dynstr", 3, bytes(strings)),
            (".dynamic", 6, dynamic),
            (".text", 1, text),
        ]
    )


FAKE_LIB = _fake_elf()
FAKE_TEXT = b"fake copyright\n"
FAKE_NAME = "Fake library (Ubuntu fake 1.0)"


FAKE_ARM64_LIB = _fake_elf(text=b"\x1f\x20\x03\xd5" * 4, build_id=bytes(range(20, 40)))
MEMBER = {"amd64": "usr/lib/libfake.so.1.0", "arm64": "usr/lib/aarch64/libfake.so.1.0"}


def _fake_deb(tmp_path: Path, arch: str = "amd64", library: bytes = FAKE_LIB) -> Path:
    """A Debian package of one architecture carrying one library and its copyright file."""
    path = tmp_path / f"fake_1.0_{arch}.deb"
    path.write_bytes(
        _ar(
            [
                ("debian-binary", b"2.0\n"),
                ("control.tar.zst", _zst_tar({"./control": b"Package: fake\n"})),
                (
                    "data.tar.zst",
                    _zst_tar(
                        {
                            f"./{MEMBER[arch]}": library,
                            "./usr/share/doc/fake/copyright": FAKE_TEXT,
                        }
                    ),
                ),
            ]
        )
    )
    return path


def _archive_table(arch: str, sha: str, url_arch: str = "") -> str:
    return f"""
[component.archive.{arch}]
url = "https://example.invalid/fake_1.0_{url_arch or arch}.deb"
sha256 = "{sha}"
member = "{MEMBER[arch]}"
"""


def _archived_toml(tmp_path: Path, sha: str, *tables: str) -> Path:
    """The fake row with an amd64 archive of this SHA-256, plus any further architecture tables."""
    path = tmp_path / "archived.toml"
    path.write_text(
        f"""
[[component]]
name = "{FAKE_NAME}"
license = "Owner zu prüfen: Copyright-Datei nennt keine Kennung"
source = "https://example.invalid/fake"
files = ["runtime/lib/libfake.so.1"]
text = ["licenses/fake-COPYRIGHT.txt"]
archive_texts = {{ "licenses/fake-COPYRIGHT.txt" = "usr/share/doc/fake/copyright" }}
"""
        + _archive_table("amd64", sha)
        + "".join(tables),
        encoding="utf-8",
    )
    return path


def _texts_dir(tmp_path: Path, text: bytes = FAKE_TEXT) -> Path:
    texts = tmp_path / "texts"
    texts.mkdir(exist_ok=True)
    (texts / "fake-COPYRIGHT.txt").write_bytes(text)
    return texts


def test_deb_members_reads_zstd_data_without_extracting(tmp_path: Path) -> None:
    """A Debian data tar is read in memory: the wanted regular files come back, and a missing one is named."""
    deb = _fake_deb(tmp_path).read_bytes()
    got = binary.deb_members(
        deb, {"usr/lib/libfake.so.1.0", "usr/share/doc/fake/copyright"}
    )
    assert got == {
        "usr/lib/libfake.so.1.0": FAKE_LIB,
        "usr/share/doc/fake/copyright": FAKE_TEXT,
    }
    with pytest.raises(notices.NoticeError, match="no regular file usr/lib/missing"):
        binary.deb_members(deb, {"usr/lib/missing"})
    with pytest.raises(notices.NoticeError, match="not a Debian package"):
        binary.deb_members(b"plain bytes", {"usr/lib/libfake.so.1.0"})


def test_archive_row_takes_its_library_from_the_archive_it_names(
    tmp_path: Path,
) -> None:
    """An archive-backed row finds its archive by SHA-256 and refuses an archive no row names."""
    deb = _fake_deb(tmp_path)
    components, _ = notices.load_components(_archived_toml(tmp_path, _sha256(deb)))
    archived = notices.load_archives([deb], components, _texts_dir(tmp_path))
    assert archived[(FAKE_NAME, "amd64")].member == FAKE_LIB
    with pytest.raises(notices.NoticeError, match="no amd64 archive with SHA-256"):
        notices.load_archives([], components, _texts_dir(tmp_path))
    with pytest.raises(notices.NoticeError, match="no component names this archive"):
        notices.load_archives([deb], [], _texts_dir(tmp_path))


def test_shipped_text_must_be_the_archive_text(tmp_path: Path) -> None:
    """A shipped text that differs from the archive's copyright file is refused."""
    deb = _fake_deb(tmp_path)
    components, _ = notices.load_components(_archived_toml(tmp_path, _sha256(deb)))
    with pytest.raises(
        notices.NoticeError, match="is not usr/share/doc/fake/copyright"
    ):
        notices.load_archives([deb], components, _texts_dir(tmp_path, b"edited\n"))


def test_archive_row_must_name_one_literal_library_and_its_texts(
    tmp_path: Path,
) -> None:
    """An archive-backed row names exactly one literal library file."""
    deb = _fake_deb(tmp_path)
    toml = _archived_toml(tmp_path, _sha256(deb))
    toml.write_text(
        toml.read_text(encoding="utf-8").replace(
            'files = ["runtime/lib/libfake.so.1"]', 'files = ["runtime/lib/libfake*"]'
        ),
        encoding="utf-8",
    )
    with pytest.raises(notices.NoticeError, match="exactly one literal path in files"):
        notices.load_components(toml)


def test_bundled_library_must_be_the_archive_build(tmp_path: Path) -> None:
    """A bundled library is the archive's build: same sections except the dynamic-linking tables."""
    deb = _fake_deb(tmp_path)
    components, supplied = notices.load_components(
        _archived_toml(tmp_path, _sha256(deb))
    )
    archived = notices.load_archives([deb], components, _texts_dir(tmp_path))
    keep = notices.archived_paths(components)

    def package(library: bytes) -> notices.Package:
        members = {
            "runtime/lib/libfake.so.1": library,
            "licenses/fake-COPYRIGHT.txt": FAKE_TEXT,
        }
        return notices.read_package(
            _tar(tmp_path / "orchestrant-0.0.1-linux-x86_64.tar.gz", members), keep
        )

    with pytest.raises(notices.NoticeError, match=r"differs in section \.text"):
        notices.generate(
            [package(_fake_elf(text=b"\xcc" * 16))], components, supplied, archived
        )
    with pytest.raises(notices.NoticeError, match="has a different build-id"):
        notices.generate(
            [package(_fake_elf(build_id=bytes(20)))], components, supplied, archived
        )
    with pytest.raises(notices.NoticeError, match="has another SONAME or NEEDED list"):
        notices.generate(
            [package(_fake_elf(soname="libother.so.1"))], components, supplied, archived
        )
    notice = notices.generate(
        [package(_fake_elf(runpath=True))], components, supplied, archived
    )
    assert (
        f"- {FAKE_NAME} | Owner zu prüfen: Copyright-Datei nennt keine Kennung | linux-x86_64\n"
        in notice
    )
    assert "    linux-x86_64: licenses/fake-COPYRIGHT.txt\n" in notice


def test_cli_refuses_an_archive_backed_row_without_its_archive(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The command line refuses to generate an archive-backed row it was given no archive for."""
    deb = _fake_deb(tmp_path)
    toml = _archived_toml(tmp_path, _sha256(deb))
    package = _tar(tmp_path / "orchestrant-0.0.1-linux-x86_64.tar.gz", _members())
    code = notices.main(
        [
            "generate",
            str(package),
            "--native",
            str(toml),
            "--texts",
            str(_texts_dir(tmp_path)),
            "--output",
            str(tmp_path / "notice.txt"),
        ]
    )
    assert code == 1
    assert "no amd64 archive with SHA-256" in capsys.readouterr().err
    assert not (tmp_path / "notice.txt").exists()


def test_update_replaces_only_the_given_platform(
    tmp_path: Path, native_toml: Path
) -> None:
    """--update rewrites the given platform's rows and keeps every other platform's rows."""
    components, supplied = notices.load_components(native_toml)
    x86 = notices.read_package(
        _tar(tmp_path / "orchestrant-0.0.1-linux-x86_64.tar.gz", _members())
    )
    arm = notices.read_package(
        _tar(tmp_path / "orchestrant-0.0.1-linux-aarch64.tar.gz", _members())
    )
    both = notices.generate([x86, arm], components, supplied)
    x86_only = notices.generate([x86], components, supplied)
    assert notices.merge(x86_only, [arm], components, supplied) == both
    alpha = list(_dist("alpha", "1.0"))
    x86_less = notices.read_package(
        _tar(
            tmp_path / "orchestrant-0.0.1-linux-x86_64.tar.gz",
            _members(drop=tuple(alpha)),
        )
    )
    merged = notices.merge(both, [x86_less], components, supplied)
    assert merged == notices.generate([x86_less, arm], components, supplied)
    assert "- alpha==1.0 | MIT | linux-aarch64\n" in merged
    assert "alpha==1.0 | MIT | linux-aarch64, linux-x86_64" not in merged
    components[0].name = "Renamed runtime"
    renamed = notices.merge(x86_only, [arm], components, supplied)
    assert "- Renamed runtime | MIT | linux-aarch64, linux-x86_64\n" in renamed


def _arm64_setup(tmp_path: Path, *, with_arm64: bool) -> tuple:
    """The fake row's components, supplied texts, archives and kept paths; with or without its arm64 archive."""
    amd = _fake_deb(tmp_path)
    debs = [amd]
    tables = []
    if with_arm64:
        arm = _fake_deb(tmp_path, "arm64", FAKE_ARM64_LIB)
        debs.append(arm)
        tables.append(_archive_table("arm64", _sha256(arm)))
    components, supplied = notices.load_components(
        _archived_toml(tmp_path, _sha256(amd), *tables)
    )
    archived = notices.load_archives(debs, components, _texts_dir(tmp_path))
    return components, supplied, archived, notices.archived_paths(components)


def _arm64_package(
    tmp_path: Path, library: bytes, keep: Callable[[str], bool]
) -> object:
    members = {
        "runtime/lib/libfake.so.1": library,
        "licenses/fake-COPYRIGHT.txt": FAKE_TEXT,
    }
    return notices.read_package(
        _tar(tmp_path / "orchestrant-0.0.1-linux-aarch64.tar.gz", members), keep
    )


def test_arm64_library_is_never_satisfied_by_the_amd64_archive(tmp_path: Path) -> None:
    """An arm64 package's library needs the row's arm64 archive, even when its bytes equal the amd64 archive's."""
    components, supplied, archived, keep = _arm64_setup(tmp_path, with_arm64=False)
    package = _arm64_package(tmp_path, FAKE_LIB, keep)
    with pytest.raises(
        notices.NoticeError, match="'s arm64 archive, which the row does not name"
    ):
        notices.generate([package], components, supplied, archived)


def test_arm64_library_must_match_the_arm64_archive(tmp_path: Path) -> None:
    """With an arm64 archive, the arm64 build passes and the amd64 build is refused as another build."""
    components, supplied, archived, keep = _arm64_setup(tmp_path, with_arm64=True)
    assert archived[(FAKE_NAME, "arm64")].member == FAKE_ARM64_LIB
    notice = notices.generate(
        [_arm64_package(tmp_path, FAKE_ARM64_LIB, keep)], components, supplied, archived
    )
    assert (
        f"- {FAKE_NAME} | Owner zu prüfen: Copyright-Datei nennt keine Kennung | linux-aarch64\n"
        in notice
    )
    with pytest.raises(notices.NoticeError, match="has a different build-id"):
        notices.generate(
            [_arm64_package(tmp_path, FAKE_LIB, keep)], components, supplied, archived
        )


def test_archive_table_must_name_its_own_architecture(tmp_path: Path) -> None:
    """An arch table whose URL is another architecture's .deb, or the flat single-archive keys, are refused."""
    deb = _fake_deb(tmp_path)
    sha = _sha256(deb)
    wrong = _archived_toml(
        tmp_path, sha, _archive_table("arm64", sha, url_arch="amd64")
    )
    with pytest.raises(
        notices.NoticeError, match=r"the arm64 url ending in _arm64\.deb"
    ):
        notices.load_components(wrong)
    flat = tmp_path / "flat.toml"
    flat.write_text(
        f"""
[[component]]
name = "{FAKE_NAME}"
license = "MIT"
source = "https://example.invalid/fake"
files = ["runtime/lib/libfake.so.1"]
text = ["licenses/fake-COPYRIGHT.txt"]
archive = "https://example.invalid/fake_1.0_amd64.deb"
archive_sha256 = "{sha}"
archive_member = "usr/lib/libfake.so.1.0"
archive_texts = {{ "licenses/fake-COPYRIGHT.txt" = "usr/share/doc/fake/copyright" }}
""",
        encoding="utf-8",
    )
    with pytest.raises(
        notices.NoticeError, match=r"name each archive as \[component.archive.<arch>\]"
    ):
        notices.load_components(flat)
