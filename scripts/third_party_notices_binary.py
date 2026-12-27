"""Readers for third_party_notices.py: Debian archives, ELF builds and the files that hold a linked library."""

from __future__ import annotations

import hashlib
import io
import re
import struct
import sys
import tarfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING, Any


if TYPE_CHECKING:
    from collections.abc import Iterator

    from third_party_notices import Component


# The family's shared notice core; python3 -I keeps this checkout's hub off sys.path, so it is named.
sys.path.append(
    str(
        Path(__file__).resolve().parents[1]
        / "third_party/ANTfrastructure/linux/scripts/06-packaging"
    )
)
from third_party_notices_core import (
    ELF_MAGIC,
    NoticeError,
    path_matches,
    read_limited,
)


# A Debian data member's compression, by file suffix; zstd needs Python 3.14's tarfile.
DEB_TAR_MODES = {
    "": "r:",
    ".gz": "r:gz",
    ".xz": "r:xz",
    ".bz2": "r:bz2",
    ".zst": "r:zst",
}
# The sections a bundle may rewrite: its RUNPATH edit changes these three and no other section.
ELF_LINKING_SECTIONS = frozenset({".dynamic", ".dynsym", ".dynstr"})
ELF_DYNAMIC_TAGS = {1: "NEEDED", 14: "SONAME", 15: "RPATH", 29: "RUNPATH"}
HEX_SHA256 = re.compile(r"[0-9a-f]{64}")
# The Debian architecture of each Linux platform label; a GPU variant label extends its CPU one.
DEB_ARCH = {"linux-x86_64": "amd64", "linux-aarch64": "arm64"}


def _ar_members(data: bytes) -> Iterator[tuple[str, bytes]]:
    """The members of an ar archive, the envelope of a Debian package."""
    if not data.startswith(b"!<arch>\n"):
        msg = "the archive is not a Debian package (no ar header)"
        raise NoticeError(msg)
    offset = 8
    while offset + 60 <= len(data):
        name = data[offset : offset + 16].decode("ascii", "replace").strip()
        size_field = data[offset + 48 : offset + 58].decode("ascii", "replace").strip()
        if not size_field.isdigit():
            msg = "the Debian package has a damaged ar member header"
            raise NoticeError(msg)
        start, size = offset + 60, int(size_field)
        body = data[start : start + size]
        if len(body) != size:
            msg = "the Debian package is truncated"
            raise NoticeError(msg)
        yield name.rstrip("/"), body
        offset = start + size + (size % 2)


def deb_members(deb: bytes, wanted: set[str]) -> dict[str, bytes]:
    """The bytes of the wanted regular files in a Debian package's data tar, read in memory and never extracted."""
    for name, body in _ar_members(deb):
        if not name.startswith("data.tar"):
            continue
        suffix = PurePosixPath(name).suffix
        if suffix not in DEB_TAR_MODES:
            msg = f"the data member {name} has an unsupported compression"
            raise NoticeError(msg)
        try:
            with tarfile.open(
                fileobj=io.BytesIO(body), mode=DEB_TAR_MODES[suffix]
            ) as tar:
                found = _read_members(tar, name, wanted)
        except (tarfile.TarError, ValueError) as error:
            msg = f"the data member {name} cannot be read: {error}"
            raise NoticeError(msg) from error
        missing = sorted(wanted - set(found))
        if missing:
            msg = f"the Debian package has no regular file {missing[0]}"
            raise NoticeError(msg)
        return found
    msg = "the Debian package has no data member"
    raise NoticeError(msg)


def _read_members(
    tar: tarfile.TarFile, name: str, wanted: set[str]
) -> dict[str, bytes]:
    """The wanted regular files of an open data tar."""
    found: dict[str, bytes] = {}
    for member in tar:
        path = member.name.removeprefix("./")
        if path in wanted and member.isfile():
            stream = tar.extractfile(member)
            if stream is not None:
                found[path] = read_limited(name, path, stream)
    return found


def _elf_sections(data: bytes) -> dict[str, tuple[int, bytes]]:
    """Section name -> (type, bytes) of a little-endian ELF64 file."""
    shoff = struct.unpack_from("<Q", data, 0x28)[0]
    shentsize, shnum, shstrndx = struct.unpack_from("<HHH", data, 0x3A)
    headers = [
        struct.unpack_from("<IIQQQQIIQQ", data, shoff + i * shentsize)
        for i in range(shnum)
    ]
    names_at, names_size = headers[shstrndx][4], headers[shstrndx][5]
    names = data[names_at : names_at + names_size]
    sections: dict[str, tuple[int, bytes]] = {}
    for name_at, sh_type, _, _, offset, size, *_ in headers:
        name = names[name_at : names.index(b"\0", name_at)].decode("ascii")
        sh_body = (
            b"" if sh_type == 8 else data[offset : offset + size]
        )  # NOBITS holds no file bytes
        sections[name] = (sh_type, sh_body)
    return sections


def _elf_build_id(sections: dict[str, tuple[int, bytes]]) -> bytes:
    note = sections.get(".note.gnu.build-id", (0, b""))[1]
    if len(note) < 12:
        return b""
    namesz, descsz, _ = struct.unpack_from("<III", note, 0)
    start = 12 + (namesz + 3) // 4 * 4
    return note[start : start + descsz]


def _elf_dynamic(sections: dict[str, tuple[int, bytes]]) -> dict[str, list[str]]:
    """The NEEDED, SONAME, RPATH and RUNPATH strings of a file's dynamic table."""
    table = sections[".dynamic"][1]
    strings = sections[".dynstr"][1]
    found: dict[str, list[str]] = {label: [] for label in ELF_DYNAMIC_TAGS.values()}
    for at in range(0, len(table) - 15, 16):
        tag, value = struct.unpack_from("<qQ", table, at)
        if tag == 0:
            break
        label = ELF_DYNAMIC_TAGS.get(tag)
        if label:
            found[label].append(
                strings[value : strings.index(b"\0", value)].decode("ascii")
            )
    return found


def elf_same_build(bundled: bytes, archived: bytes) -> str:
    """Why a bundled library is not the archive's build, or "" when it is.

    Same GNU build-id, same sections except the dynamic-linking tables, and the same SONAME and NEEDED
    list: a bundle may add RUNPATH to a library, and nothing else about its code or data may change.
    """
    if bundled == archived:
        return ""
    if not (bundled.startswith(ELF_MAGIC) and archived.startswith(ELF_MAGIC)):
        return "is not an ELF file"
    try:
        return _elf_difference(bundled, archived)
    except (struct.error, ValueError, IndexError, KeyError) as error:
        return f"is not an ELF64 file this check can read ({error})"


def _elf_difference(bundled: bytes, archived: bytes) -> str:
    """The first way a bundled ELF file departs from its archive's build beyond a RUNPATH edit; "" if none."""
    ours, theirs = _elf_sections(bundled), _elf_sections(archived)
    build_id = _elf_build_id(theirs)
    if not build_id:
        return "is not byte-identical (the archive file has no build-id)"
    if _elf_build_id(ours) != build_id:
        return "has a different build-id"
    if set(ours) != set(theirs):
        return "has other sections"
    for name in sorted(theirs):
        if name not in ELF_LINKING_SECTIONS and ours[name][1] != theirs[name][1]:
            return f"differs in section {name}"
    ours_dynamic, theirs_dynamic = _elf_dynamic(ours), _elf_dynamic(theirs)
    if (ours_dynamic["SONAME"], ours_dynamic["NEEDED"]) != (
        theirs_dynamic["SONAME"],
        theirs_dynamic["NEEDED"],
    ):
        return "has another SONAME or NEEDED list"
    return ""


@dataclass(frozen=True)
class ArchiveSpec:
    """One architecture's Debian package of an archive-backed row: where it is, its SHA-256 and the library in it."""

    url: str
    sha256: str
    member: str


def deb_arch(platform: str) -> str | None:
    """The Debian architecture of a Linux platform label, or None for a platform no .deb serves."""
    for prefix, arch in DEB_ARCH.items():
        if platform == prefix or platform.startswith(f"{prefix}-"):
            return arch
    return None


def archive_specs(row: dict[str, Any]) -> dict[str, ArchiveSpec]:
    """A row's ``[component.archive.<arch>]`` tables; the flat single-archive keys are refused."""
    flat = sorted({"archive_sha256", "archive_member"} & set(row))
    table = row.get("archive", {})
    if flat or not isinstance(table, dict):
        msg = f"{row['name']}: name each archive as [component.archive.<arch>] with url, sha256 and member"
        raise NoticeError(msg)
    return {
        arch: ArchiveSpec(
            str(spec.get("url", "")),
            str(spec.get("sha256", "")),
            str(spec.get("member", "")),
        )
        for arch, spec in table.items()
    }


def archive_spec_problems(arch: str, spec: ArchiveSpec) -> list[str]:
    """What one architecture's archive table lacks: a known architecture, its own .deb, a SHA-256 and a member."""
    missing = []
    if arch not in DEB_ARCH.values():
        missing.append(f"a known architecture, not {arch}")
    if not spec.url.endswith(f"_{arch}.deb"):
        missing.append(f"the {arch} url ending in _{arch}.deb")
    if not HEX_SHA256.fullmatch(spec.sha256):
        missing.append(f"the {arch} sha256 (64 lowercase hex digits)")
    if not spec.member:
        missing.append(f"the {arch} member")
    return missing


@dataclass
class Archived:
    """The bytes one archive-backed row takes from one architecture's Debian package."""

    path: Path
    member: bytes
    member_path: str


def sha256_of(path: Path) -> str:
    """The SHA-256 of a file, as lowercase hex."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _match_archives(paths: list[Path]) -> dict[str, Path]:
    """The given archives keyed by SHA-256; the same archive given twice is refused."""
    by_digest: dict[str, Path] = {}
    for path in paths:
        digest = sha256_of(path)
        if digest in by_digest:
            msg = f"{path.name}: the same archive was given twice"
            raise NoticeError(msg)
        by_digest[digest] = path
    return by_digest


def _archive_member(
    component: Component, spec: ArchiveSpec, path: Path, texts: Path
) -> bytes:
    """The component's library bytes from one archive, once each shipped text is checked to be that archive's."""
    wanted = {spec.member, *component.archive_texts.values()}
    members = deb_members(path.read_bytes(), wanted)
    for shipped, member in component.archive_texts.items():
        copy = texts / shipped.removeprefix("licenses/")
        if not copy.is_file():
            msg = f"{component.name}: {copy} is missing"
            raise NoticeError(msg)
        if copy.read_bytes() != members[member]:
            msg = f"{component.name}: {shipped} is not {member} of {path.name}"
            raise NoticeError(msg)
    return members[spec.member]


def load_archives(
    paths: list[Path], components: list[Component], texts: Path
) -> dict[tuple[str, str], Archived]:
    """Each archive-backed component's Debian package per architecture, matched by SHA-256, with the bytes it takes.

    A shipped text must equal each archive's text byte for byte. A missing archive, or one no row names, fails.
    """
    by_digest = _match_archives(paths)
    archived: dict[tuple[str, str], Archived] = {}
    for component in components:
        for arch, spec in sorted(component.archives.items()):
            path = by_digest.get(spec.sha256)
            if path is None:
                msg = f"{component.name}: no {arch} archive with SHA-256 {spec.sha256} was given"
                raise NoticeError(msg)
            archived[(component.name, arch)] = Archived(
                path, _archive_member(component, spec, path, texts), spec.member
            )
    used = {entry.path for entry in archived.values()}
    for path in paths:
        if path not in used:
            msg = f"{path.name}: no component names this archive"
            raise NoticeError(msg)
    return archived


def narrowed(row: dict[str, Any], binary: str) -> list[str]:
    """The row's paths cut down to one file pattern; a path that ends in ``*`` alone counts only if no other fits."""
    named, loose = [], []
    for glob in row["files"]:
        folder, _, name = glob.rpartition("/")
        if path_matches(name, binary):
            named.append(glob)
        elif path_matches(binary, name):
            (loose if name == "*" else named).append(f"{folder}/{binary}")
    return named or loose
