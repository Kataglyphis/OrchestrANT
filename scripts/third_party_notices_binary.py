"""Byte-level readers for third_party_notices.py: Debian archives and ELF builds."""

from __future__ import annotations

import io
import struct
import tarfile
from pathlib import PurePosixPath
from typing import IO, TYPE_CHECKING


if TYPE_CHECKING:
    from collections.abc import Iterator


LIMIT = 16 * 1024 * 1024
ELF_MAGIC = bytes((0x7F,)) + b"ELF"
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


class NoticeError(RuntimeError):
    """A package or notice is unreadable, or they disagree."""


def read_limited(archive: str, relative: str, stream: IO[bytes]) -> bytes:
    """One member's bytes, refused past LIMIT."""
    data = stream.read(LIMIT + 1)
    if len(data) > LIMIT:
        msg = f"{archive}: {relative} exceeds {LIMIT} bytes"
        raise NoticeError(msg)
    return data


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
