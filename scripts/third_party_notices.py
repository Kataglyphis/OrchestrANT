#!/usr/bin/env python3
"""Write or check THIRD-PARTY-NOTICES.txt, the open-source inventory every package ships.

``generate`` reads built packages (the Linux ``.tar.gz`` and Windows ``.zip`` of each
platform) and writes ``packaging/THIRD-PARTY-NOTICES.txt``: every Python distribution
with its license and the in-package paths of its own license texts, then every native
component outside ``site-packages`` from ``packaging/third-party-native.toml``.
``check`` proves one built package against the notice it ships: no distribution,
license text or native binary may be missing from it, and nothing listed may be absent.
CPU and GPU package variants have separate inventory labels. Packages with the same
label must be checked independently against the generated notice.

A component row may name an Ubuntu .deb by its SHA-256: ``generate`` then takes that row's library
and shipped texts from the archive, and fails unless each bundled library is the archive's file byte
for byte. ``generate --update`` rewrites only the rows of the platforms it is given.
"""

from __future__ import annotations

import argparse
import email.message
import email.parser
import fnmatch
import hashlib
import io
import posixpath
import re
import struct
import sys
import tarfile
import tomllib
import zipfile
from dataclasses import dataclass, field, replace
from pathlib import Path, PurePosixPath
from typing import IO, TYPE_CHECKING


if TYPE_CHECKING:
    from collections.abc import Callable, Iterator


REPO = Path(__file__).resolve().parents[1]
NOTICE = REPO / "packaging" / "THIRD-PARTY-NOTICES.txt"
NATIVE = REPO / "packaging" / "third-party-native.toml"
NOTICE_NAME = "THIRD-PARTY-NOTICES.txt"
PROJECT = "orchestrant"
PLATFORM_RE = re.compile(
    r"-(linux-x86_64|linux-aarch64|windows-x64|windows-arm64)\.(tar\.gz|zip)$"
)
# A binary is native by its ELF or PE header, not its name: Linux executables have no suffix.
ELF_MAGIC = bytes((0x7F,)) + b"ELF"
PE_MAGIC = b"MZ"
TEXT_STEMS = ("LICEN", "COPYING", "NOTICE", "COPYRIGHT", "AUTHORS", "THIRDPARTYNOTICES")
TEXT_SUFFIXES = ("", ".txt", ".md", ".rst")
PYTHON_HEADER = "Python distributions"
NATIVE_HEADER = "Native components outside site-packages"
LIMIT = 16 * 1024 * 1024
# A Debian data member's compression, by file suffix; zstd needs Python 3.14's tarfile.
DEB_TAR_MODES = {
    "": "r:",
    ".gz": "r:gz",
    ".xz": "r:xz",
    ".bz2": "r:bz2",
    ".zst": "r:zst",
}
HEX_SHA256 = re.compile(r"[0-9a-f]{64}")
# The sections a bundle may rewrite: its RUNPATH edit changes these three and no other section.
ELF_LINKING_SECTIONS = frozenset({".dynamic", ".dynsym", ".dynstr"})
ELF_DYNAMIC_TAGS = {1: "NEEDED", 14: "SONAME", 15: "RPATH", 29: "RUNPATH"}
NATIVE_TEXTS = REPO / "packaging" / "native-licenses"


class NoticeError(RuntimeError):
    """A package or notice is unreadable, or they disagree."""


@dataclass
class Package:
    """The paths of one built package, relative to its bundle root, and the files the notice needs."""

    platform: str
    files: set[str] = field(default_factory=set)
    contents: dict[str, bytes] = field(default_factory=dict)
    native: set[str] = field(default_factory=set)


@dataclass
class Dist:
    """One Python distribution and its license texts per platform."""

    name: str
    version: str
    license: str
    texts: dict[str, list[str]] = field(default_factory=dict)


@dataclass
class Component:
    """One native component: its license, source and the package paths it covers."""

    name: str
    license: str
    source: str
    files: list[str]
    text: list[str]
    text_url: str = ""
    platforms: dict[str, list[str]] = field(default_factory=dict)
    require_all_texts: bool = False
    # An Ubuntu .deb the row takes its bytes from: its URL, its SHA-256, the archive path of the
    # library the bundle carries, and the archive path of each shipped text (keyed by shipped path).
    archive: str = ""
    archive_sha256: str = ""
    archive_member: str = ""
    archive_texts: dict[str, str] = field(default_factory=dict)


def platform_of(path: Path) -> str:
    """The archive's CPU platform or explicit GPU variant inventory label."""
    match = PLATFORM_RE.search(path.name)
    if not match:
        msg = f"{path.name}: not a <id>-<version>-<linux-x86_64|linux-aarch64|windows-x64|windows-arm64>.<tar.gz|zip> package"
        raise NoticeError(msg)
    platform = match.group(1)
    if path.name.startswith("orchestrant-gpu-"):
        variants = {
            "orchestrant-gpu-amd-": ("amd", {"linux-x86_64"}),
            "orchestrant-gpu-nvidia-": ("nvidia", {"linux-x86_64", "linux-aarch64"}),
        }
        for prefix, (variant, supported) in variants.items():
            if (
                path.name.startswith(prefix)
                and platform in supported
                and match.group(2) == "tar.gz"
            ):
                return f"{platform}-{variant}"
        msg = f"{path.name}: unsupported GPU package variant or platform"
        raise NoticeError(msg)
    if path.name.startswith("orchestrant-directml-"):
        if platform != "windows-x64" or match.group(2) != "zip":
            msg = f"{path.name}: DirectML packages require Windows x64"
            raise NoticeError(msg)
        for vendor in ("amd", "nvidia"):
            if re.match(rf"orchestrant-directml-{vendor}-\d", path.name):
                return f"{platform}-directml-{vendor}"
        if re.match(r"orchestrant-directml-\d", path.name):
            return f"{platform}-directml"
        msg = f"{path.name}: unsupported DirectML package variant"
        raise NoticeError(msg)
    return platform


def needed(name: str) -> bool:
    """Only the dist-info metadata and the shipped notice are read, never the payload."""
    return name == NOTICE_NAME or (
        ".dist-info/" in name and name.rsplit("/", 1)[-1] in {"METADATA", "RECORD"}
    )


def strip_root(name: str) -> str | None:
    """Drop the archive's single top directory; the bundle root is what packages share."""
    parts = PurePosixPath(name.replace("\\", "/")).parts
    if len(parts) < 2 or ".." in parts:
        return None
    return "/".join(parts[1:])


def _read_limited(archive: str, relative: str, stream: IO[bytes]) -> bytes:
    """One member's bytes, refused past LIMIT."""
    data = stream.read(LIMIT + 1)
    if len(data) > LIMIT:
        msg = f"{archive}: {relative} exceeds {LIMIT} bytes"
        raise NoticeError(msg)
    return data


def _add_member(
    package: Package,
    archive: str,
    name: str,
    stream: IO[bytes] | None,
    keep: Callable[[str], bool] | None = None,
) -> None:
    """Record one member, keeping its bytes when the notice needs them and its header otherwise."""
    relative = strip_root(name)
    if relative is None:
        return
    package.files.add(relative)
    if stream is None:
        return
    if needed(relative):
        package.contents[relative] = _read_limited(archive, relative, stream)
        return
    if keep is not None and keep(relative):
        data = _read_limited(archive, relative, stream)
        package.contents[relative] = data
        header = data[:4]
    else:
        header = stream.read(4)
    if header == ELF_MAGIC or header.startswith(PE_MAGIC):
        package.native.add(relative)


def read_package(path: Path, keep: Callable[[str], bool] | None = None) -> Package:
    """Stream a tar.gz or zip package once, reading only magic bytes, the notice's inputs and the files ``keep`` names."""
    package = Package(platform_of(path))
    if path.name.endswith(".zip"):
        with zipfile.ZipFile(path) as archive:
            for info in (i for i in archive.infolist() if not i.is_dir()):
                with archive.open(info) as stream:
                    _add_member(package, path.name, info.filename, stream, keep)
        return package
    with tarfile.open(path, "r|*") as archive:
        for member in archive:
            if member.isfile():
                _add_member(
                    package, path.name, member.name, archive.extractfile(member), keep
                )
            elif member.issym():
                _add_member(package, path.name, member.name, None, keep)
    return package


def license_of(metadata: email.message.Message) -> str:
    """SPDX expression first, then a short License field, then trove classifiers."""
    expression = (metadata.get("License-Expression") or "").strip()
    if expression:
        return expression
    declared = (metadata.get("License") or "").strip()
    if (
        declared
        and "\n" not in declared
        and len(declared) <= 80
        and declared.upper() != "UNKNOWN"
    ):
        return declared
    classifiers = [
        c.split("::")[-1].strip()
        for c in metadata.get_all("Classifier") or []
        if c.startswith("License ::")
    ]
    return ", ".join(classifiers) or "see its license text"


def is_text(entry: str) -> bool:
    """A RECORD entry that is a license or notice text rather than code."""
    name = PurePosixPath(entry).name
    stem, dot, suffix = name.partition(".")
    plain = stem.upper().replace("-", "").replace("_", "")
    return plain.startswith(TEXT_STEMS) and (
        f"{dot}{suffix}".lower() in TEXT_SUFFIXES or "." not in name
    )


def canonical(name: str) -> str:
    """PEP 503 normalization, so dist-info spellings compare equal."""
    return re.sub(r"[-_.]+", "-", name).lower()


def package_dists(
    package: Package,
) -> dict[tuple[str, str], tuple[str, str, list[str]]]:
    """Each bundled distribution but the project: (display name, license, text paths)."""
    found: dict[tuple[str, str], tuple[str, str, list[str]]] = {}
    parser = email.parser.Parser()
    for path in sorted(
        p for p in package.contents if p.endswith(".dist-info/METADATA")
    ):
        dist_info = path.rsplit("/", 1)[0]
        site = dist_info.rsplit("/", 1)[0]
        metadata = parser.parsestr(package.contents[path].decode("utf-8", "replace"))
        name, version = metadata["Name"], metadata["Version"]
        if canonical(name) == PROJECT:
            continue
        record = package.contents.get(f"{dist_info}/RECORD", b"").decode(
            "utf-8", "replace"
        )
        entries = (line.split(",", 1)[0] for line in record.splitlines())
        texts = sorted(
            {f"{site}/{e}" for e in entries if e and ".." not in e and is_text(e)}
            & package.files
        )
        found[(canonical(name), version)] = (name, license_of(metadata), texts)
    return found


def owned_files(package: Package) -> set[str]:
    """Every path a bundled distribution's RECORD claims."""
    owned: set[str] = set()
    for path, data in package.contents.items():
        if path.endswith(".dist-info/RECORD"):
            site = path.rsplit("/", 2)[0]
            for line in data.decode("utf-8", "replace").splitlines():
                entry = line.split(",", 1)[0]
                if entry:
                    owned.add(posixpath.normpath(f"{site}/{entry}"))
    return owned


def native_files(package: Package) -> list[str]:
    """ELF and PE files outside site-packages, or inside it but claimed by no distribution."""
    owned = owned_files(package)
    return sorted(
        p for p in package.native if "site-packages/" not in p or p not in owned
    )


def load_components(
    path: Path = NATIVE,
) -> tuple[list[Component], dict[str, list[str]]]:
    """The curated native components, and the texts this repo ships for wheels that carry none."""
    with path.open("rb") as handle:
        config = tomllib.load(handle)
    components = [
        Component(
            r["name"],
            r["license"],
            r["source"],
            r["files"],
            r.get("text", []),
            r.get("text_url", ""),
            require_all_texts=r.get("require_all_texts", False),
            archive=r.get("archive", ""),
            archive_sha256=r.get("archive_sha256", ""),
            archive_member=r.get("archive_member", ""),
            archive_texts=dict(r.get("archive_texts", {})),
        )
        for r in config["component"]
    ]
    for component in components:
        _check_archive_row(component)
    supplied = {canonical(r["name"]): r["files"] for r in config.get("python_text", [])}
    return components, supplied


def _check_archive_row(component: Component) -> None:
    """A row that names an archive gives its URL, its SHA-256, one literal library file and each text it supplies."""
    declared = (
        component.archive,
        component.archive_sha256,
        component.archive_member,
        component.archive_texts,
    )
    if not any(declared):
        return
    missing = []
    if not component.archive:
        missing.append("archive")
    if not HEX_SHA256.fullmatch(component.archive_sha256):
        missing.append("archive_sha256 (64 lowercase hex digits)")
    if not component.archive_member:
        missing.append("archive_member")
    if not component.archive_texts:
        missing.append("archive_texts")
    if len(component.files) != 1 or set("*?[") & set(component.files[0]):
        missing.append("exactly one literal path in files")
    if not set(component.archive_texts) <= set(component.text):
        missing.append("archive_texts keys listed in text")
    if missing:
        msg = f"{component.name}: an archive-backed row needs {', '.join(missing)}"
        raise NoticeError(msg)


@dataclass
class Archived:
    """The bytes one archive-backed row takes from its Debian package."""

    path: Path
    member: bytes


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
                found[path] = _read_limited(name, path, stream)
    return found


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


def _archive_member(component: Component, path: Path, texts: Path) -> bytes:
    """The component's library bytes from its archive, once each shipped text is checked to be the archive's."""
    wanted = {component.archive_member, *component.archive_texts.values()}
    members = deb_members(path.read_bytes(), wanted)
    for shipped, member in component.archive_texts.items():
        copy = texts / Path(shipped).name
        if not copy.is_file():
            msg = f"{component.name}: {copy} is missing"
            raise NoticeError(msg)
        if copy.read_bytes() != members[member]:
            msg = f"{component.name}: {shipped} is not {member} of {path.name}"
            raise NoticeError(msg)
    return members[component.archive_member]


def load_archives(
    paths: list[Path], components: list[Component], texts: Path = NATIVE_TEXTS
) -> dict[str, Archived]:
    """Each archive-backed component's Debian package, matched by SHA-256, with the bytes it takes from it.

    A shipped text must equal the archive's text byte for byte. A missing archive, or one no row names, fails.
    """
    by_digest = _match_archives(paths)
    archived: dict[str, Archived] = {}
    for component in components:
        if not component.archive_sha256:
            continue
        path = by_digest.get(component.archive_sha256)
        if path is None:
            msg = f"{component.name}: no archive with SHA-256 {component.archive_sha256} was given"
            raise NoticeError(msg)
        archived[component.name] = Archived(
            path, _archive_member(component, path, texts)
        )
    used = {entry.path for entry in archived.values()}
    for path in paths:
        if path not in used:
            msg = f"{path.name}: no component names this archive"
            raise NoticeError(msg)
    return archived


def archived_paths(components: list[Component]) -> Callable[[str], bool]:
    """The bundle paths an archive-backed row compares byte for byte; ``read_package`` keeps exactly these."""
    globs = [g for c in components if c.archive_sha256 for g in c.files]
    return lambda relative: any(glob_match(relative, g) for g in globs)


def glob_match(path: str, pattern: str) -> bool:
    """Shell-style match whose ``*`` stays inside one directory, so ``*.exe`` is the root only."""
    return path.count("/") == pattern.count("/") and fnmatch.fnmatchcase(path, pattern)


def covering(path: str, components: list[Component]) -> list[Component]:
    """The components whose file globs name ``path``."""
    return [c for c in components if any(glob_match(path, g) for g in c.files)]


def _add_dists(
    package: Package,
    dists: dict[tuple[str, str], Dist],
    supplied: dict[str, list[str]],
    problems: list[str],
) -> None:
    """Merge one package's distributions; supplied texts stand in where a wheel ships none."""
    for key, (name, license_id, texts) in package_dists(package).items():
        dist = dists.setdefault(key, Dist(name, key[1], license_id))
        # packaging/app.json ships the supplied texts, so packages built before them lack the paths.
        dist.texts[package.platform] = texts or supplied.get(key[0], [])
        if not dist.texts[package.platform]:
            problems.append(
                f"{package.platform}: {name} {key[1]} ships no license text; add a python_text row"
            )


def _add_components(
    package: Package,
    components: list[Component],
    problems: list[str],
    archived: dict[str, Archived] | None = None,
) -> None:
    """Mark the components whose binaries one package carries, with their shipped texts."""
    for path in native_files(package):
        owners = covering(path, components)
        if not owners:
            problems.append(f"{package.platform}: no native component covers {path}")
        for owner in owners:
            owner.platforms.setdefault(package.platform, [])
            if archived and owner.name in archived:
                _check_archived_bytes(
                    package, path, owner, archived[owner.name], problems
                )
    for component in (c for c in components if package.platform in c.platforms):
        texts = sorted(
            p for p in package.files if any(glob_match(p, g) for g in component.text)
        )
        component.platforms[package.platform] = texts
        if component.require_all_texts:
            problems.extend(
                f"{package.platform}: {component.name} is missing required text {pattern}"
                for pattern in component.text
                if not any(glob_match(path, pattern) for path in package.files)
            )
        if not texts and not component.text_url:
            problems.append(
                f"{package.platform}: {component.name} has neither a shipped text nor a text_url"
            )


def _check_archived_bytes(
    package: Package,
    path: str,
    component: Component,
    archive: Archived,
    problems: list[str],
) -> None:
    """A bundled library must be the archive's build; see ``elf_same_build``."""
    data = package.contents.get(path)
    if data is None:
        problems.append(
            f"{package.platform}: {path} was not read, so it cannot be compared with {archive.path.name}"
        )
        return
    reason = elf_same_build(data, archive.member)
    if reason:
        problems.append(
            f"{package.platform}: {path} {reason}; the archive's file is {component.archive_member} of {archive.path.name}"
        )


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


def collect(
    packages: list[Package],
    components: list[Component],
    supplied: dict[str, list[str]],
    archived: dict[str, Archived] | None = None,
) -> tuple[dict[tuple[str, str], Dist], list[Component], list[str]]:
    """The distributions and components of these packages, with the platforms they cover, and every problem found."""
    platforms = [package.platform for package in packages]
    if len(platforms) != len(set(platforms)):
        msg = "duplicate package inventory label; check each same-label package separately"
        raise NoticeError(msg)
    dists: dict[tuple[str, str], Dist] = {}
    problems: list[str] = []
    rows = [replace(component, platforms={}) for component in components]
    for package in packages:
        _add_dists(package, dists, supplied, problems)
        _add_components(package, rows, problems, archived)
    return dists, rows, problems


def generate(
    packages: list[Package],
    components: list[Component],
    supplied: dict[str, list[str]],
    archived: dict[str, Archived] | None = None,
) -> str:
    """The notice for these packages; fails on a binary or distribution it cannot account for."""
    dists, rows, problems = collect(packages, components, supplied, archived)
    if problems:
        raise NoticeError("; ".join(problems))
    return render(
        sorted(dists.values(), key=lambda d: (canonical(d.name), d.version)),
        [c for c in rows if c.platforms],
    )


def merge(
    existing: str,
    packages: list[Package],
    components: list[Component],
    supplied: dict[str, list[str]],
    archived: dict[str, Archived] | None = None,
) -> str:
    """The notice with the rows of these packages' platforms replaced; every other platform's rows stay as they are."""
    dists, rows, problems = collect(packages, components, supplied, archived)
    if problems:
        raise NoticeError("; ".join(problems))
    given = {package.platform for package in packages}
    old_dists, old_components = parse(existing)
    merged: dict[tuple[str, str], Dist] = {}
    for dist in old_dists:
        texts = {p: t for p, t in dist.texts.items() if p not in given}
        merged[(canonical(dist.name), dist.version)] = Dist(
            dist.name, dist.version, dist.license, texts
        )
    for key, fresh in dists.items():
        if key not in merged:
            merged[key] = Dist(fresh.name, fresh.version, fresh.license)
        merged[key].license = fresh.license
        merged[key].texts.update(fresh.texts)
    old_by_name = {c.name: c for c in old_components}
    fresh_by_name = {c.name: c for c in rows}
    out: list[Component] = []
    for component in components:
        platforms: dict[str, list[str]] = {}
        if component.name in old_by_name:
            platforms = {
                p: t
                for p, t in old_by_name[component.name].platforms.items()
                if p not in given
            }
        if component.name in fresh_by_name:
            platforms.update(fresh_by_name[component.name].platforms)
        if platforms:
            out.append(replace(component, platforms=platforms))
    live = [dist for dist in merged.values() if dist.texts]
    return render(sorted(live, key=lambda d: (canonical(d.name), d.version)), out)


def render(dists: list[Dist], components: list[Component]) -> str:
    """The notice text; ``parse`` reads back exactly what this writes."""
    out = [
        "OrchestrANT third-party notices",
        "",
        "OrchestrANT is MIT-licensed; its text is LICENSE beside this file.",
        "Each component below names its license and where its original texts are inside this package.",
        "Generated by scripts/third_party_notices.py from built packages; do not edit.",
        "",
        PYTHON_HEADER,
        "=" * len(PYTHON_HEADER),
    ]
    for dist in dists:
        out.append(
            f"- {dist.name}=={dist.version} | {dist.license} | {', '.join(sorted(dist.texts))}"
        )
        out += [
            f"    {platform}: {'; '.join(texts)}"
            for platform, texts in sorted(dist.texts.items())
        ]
    out += ["", NATIVE_HEADER, "=" * len(NATIVE_HEADER)]
    for component in components:
        out.append(
            f"- {component.name} | {component.license} | {', '.join(sorted(component.platforms))}"
        )
        out.append(f"    source: {component.source}")
        out.append(f"    files: {'; '.join(component.files)}")
        if component.text_url:
            out.append(f"    license text: {component.text_url}")
        out += [
            f"    {platform}: {'; '.join(texts)}"
            for platform, texts in sorted(component.platforms.items())
            if texts
        ]
    return "\n".join(out) + "\n"


def parse(text: str) -> tuple[list[Dist], list[Component]]:
    """The distributions and components a rendered notice records."""
    if PYTHON_HEADER not in text or NATIVE_HEADER not in text:
        msg = "the notice has no distribution or native-component section"
        raise NoticeError(msg)
    python_part, native_part = text.split(PYTHON_HEADER, 1)[1].split(NATIVE_HEADER, 1)
    dists: list[Dist] = []
    for line in python_part.splitlines():
        if line.startswith("- "):
            spec, license_id, _ = line[2:].split(" | ", 2)
            name, version = spec.split("==", 1)
            dists.append(Dist(name, version, license_id))
        elif line.startswith("    ") and dists:
            platform, _, paths = line.strip().partition(": ")
            dists[-1].texts[platform] = [p for p in paths.split("; ") if p]
    components: list[Component] = []
    for line in native_part.splitlines():
        if line.startswith("- "):
            name, license_id, platforms = line[2:].split(" | ", 2)
            components.append(
                Component(
                    name,
                    license_id,
                    "",
                    [],
                    [],
                    "",
                    {p: [] for p in platforms.split(", ")},
                )
            )
        elif line.startswith("    ") and components:
            key, _, value = line.strip().partition(": ")
            if key == "files":
                components[-1].files = value.split("; ")
            elif key in components[-1].platforms:
                components[-1].platforms[key] = value.split("; ")
    return dists, components


def _check_dists(package: Package, dists: list[Dist]) -> list[str]:
    """Distributions and their texts the package and its notice disagree on."""
    platform = package.platform
    listed = {(canonical(d.name), d.version): d for d in dists if platform in d.texts}
    actual = package_dists(package)
    problems = [
        f"{platform}: {name} {key[1]} is not in the notice"
        for key, (name, _, _) in sorted(actual.items())
        if key not in listed
    ]
    problems += [
        f"{platform}: the notice lists {d.name} {d.version}, which the package lacks"
        for key, d in sorted(listed.items())
        if key not in actual
    ]
    for key, dist in sorted(listed.items()):
        own = actual[key][2] if key in actual else []
        if own and dist.texts[platform] != own:
            problems.append(
                f"{platform}: license texts of {dist.name} {dist.version} differ: notice {dist.texts[platform]}, package {own}"
            )
        problems += [
            f"{platform}: {dist.name}'s text {p} is missing"
            for p in dist.texts[platform]
            if p not in package.files
        ]
    return problems


def _check_components(package: Package, components: list[Component]) -> list[str]:
    """Native binaries and component texts the package and its notice disagree on."""
    platform = package.platform
    here = [c for c in components if platform in c.platforms]
    natives = native_files(package)
    problems = [
        f"{platform}: no listed native component covers {path}"
        for path in natives
        if not covering(path, here)
    ]
    for component in here:
        if not any(covering(p, [component]) for p in natives):
            problems.append(
                f"{platform}: the notice lists {component.name}, which the package lacks"
            )
        problems += [
            f"{platform}: {component.name}'s text {p} is missing"
            for p in component.platforms[platform]
            if p not in package.files
        ]
    return problems


def check(package: Package) -> list[str]:
    """Differences between a built package and the notice it ships; empty when they agree."""
    if NOTICE_NAME not in package.contents:
        return [f"{package.platform}: the package ships no {NOTICE_NAME} at its root"]
    try:
        dists, components = parse(package.contents[NOTICE_NAME].decode("utf-8"))
    except (NoticeError, ValueError, UnicodeDecodeError) as error:
        return [f"{package.platform}: the shipped {NOTICE_NAME} is malformed: {error}"]
    return _check_dists(package, dists) + _check_components(package, components)


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("mode", choices=("generate", "check"))
    parser.add_argument(
        "packages", nargs="+", type=Path, help="built .tar.gz/.zip packages"
    )
    parser.add_argument("--output", type=Path, default=NOTICE)
    parser.add_argument("--native", type=Path, default=NATIVE)
    parser.add_argument(
        "--archive",
        type=Path,
        action="append",
        default=[],
        help="an Ubuntu .deb that an archive-backed row names by its SHA-256",
    )
    parser.add_argument(
        "--texts",
        type=Path,
        default=NATIVE_TEXTS,
        help="the directory of the shipped native texts",
    )
    parser.add_argument(
        "--update",
        action="store_true",
        help="replace only the rows of the given packages' platforms in the notice at --output",
    )
    args = parser.parse_args(argv)
    try:
        if args.mode == "generate":
            components, supplied = load_components(args.native)
            archived = load_archives(args.archive, components, args.texts)
            packages = [
                read_package(p, archived_paths(components)) for p in args.packages
            ]
            if args.update:
                existing = args.output.read_text(encoding="utf-8")
                notice = merge(existing, packages, components, supplied, archived)
            else:
                notice = generate(packages, components, supplied, archived)
            args.output.write_text(notice, encoding="utf-8", newline="\n")
            return 0
        packages = [read_package(p) for p in args.packages]
        problems = [problem for package in packages for problem in check(package)]
    except (NoticeError, OSError, tarfile.TarError, zipfile.BadZipFile) as error:
        print(f"third-party notices: {error}", file=sys.stderr)  # noqa: T201
        return 1
    for problem in problems:
        print(f"third-party notices: {problem}", file=sys.stderr)  # noqa: T201
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
