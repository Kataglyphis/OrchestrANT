#!/usr/bin/env python3
"""Write or check THIRD-PARTY-NOTICES.txt, the open-source inventory every package ships.

``generate`` reads built packages (the Linux ``.tar.gz`` and Windows ``.zip`` of each
platform) and writes ``packaging/THIRD-PARTY-NOTICES.txt``: every Python distribution
with its license and the in-package paths of its own license texts, then every native
component outside ``site-packages`` from ``packaging/third-party-native.toml``. A row there
that names only an ``id`` takes its name, license, source and texts from the hub's catalogue.
``check`` proves one built package against the notice it ships: no distribution,
license text or native binary may be missing from it, and nothing listed may be absent.
CPU and GPU package variants have separate inventory labels. Packages with the same
label must be checked independently against the generated notice.

A component row may name one Ubuntu .deb per Debian architecture by its SHA-256: ``generate`` then
takes that row's library and shipped texts from the archive of the package's own architecture, and
fails unless each bundled library is that archive's build; another architecture's archive never
stands in. ``generate --update`` rewrites only the rows of the platforms it is given.
``refresh`` reads no package: it gives the tracked notice today's answers of the table and the
catalogue, and keeps which package carries what.
"""

from __future__ import annotations

import argparse
import email.message
import email.parser
import json
import posixpath
import re
import sys
import tarfile
import tomllib
import zipfile
from dataclasses import dataclass, field, replace
from pathlib import Path, PurePosixPath
from typing import IO, TYPE_CHECKING, Any


if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

    from third_party_notices_binary import Archived, ArchiveSpec


# check-package-licenses.sh runs this file with python3 -I, which keeps its directory off sys.path.
sys.path.append(str(Path(__file__).resolve().parent))
import third_party_notices_source as sources
from third_party_notices_binary import (
    ELF_MAGIC,
    NoticeError,
    archive_spec_problems,
    archive_specs,
    deb_arch,
    elf_same_build,
    load_archives,
    read_limited,
)
from third_party_notices_catalogue import (
    CATALOGUE,
    Catalogue,
    is_catalogue_row,
    packaged_name,
)
from third_party_notices_core import (
    PE_MAGIC,
    canonical,
    is_license_text as is_text,
    license_of,
    path_matches as glob_match,
)


REPO = Path(__file__).resolve().parents[1]
NOTICE = REPO / "packaging" / "THIRD-PARTY-NOTICES.txt"
NATIVE = REPO / "packaging" / "third-party-native.toml"
NOTICE_NAME = "THIRD-PARTY-NOTICES.txt"
PROJECT = "orchestrant"
PLATFORM_RE = re.compile(
    r"-(linux-x86_64|linux-aarch64|windows-x64|windows-arm64)\.(tar\.gz|zip)$"
)
PYTHON_HEADER = "Python distributions"
# orchestrant._oxidant and the crate notices build_support/oxidant_wheel.py puts beside it.
RUST_MODULE = re.compile(r"(?P<site>.*/)?orchestrant/_oxidant\.[^/]+\.(so|pyd)")
CRATE_MANIFEST = "orchestrant/_oxidant_licenses/manifest.json"
NATIVE_HEADER = "Native components outside site-packages"
# The catalogue's platforms by the system that a package label starts with.
SYSTEMS = {"linux": ("linux",), "windows": ("windows", "windows-python")}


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
    notice: str = ""
    # The catalogue's texts by system, for the systems the row names; a package must carry every one.
    shared: dict[str, list[str]] = field(default_factory=dict)
    # The Ubuntu .deb per Debian architecture whose build the bundled library must match (see _check_archived_bytes).
    archives: dict[str, ArchiveSpec] = field(default_factory=dict)
    archive_texts: dict[str, str] = field(default_factory=dict)
    # Only linked into the files, which another row covers.
    linked: bool = False

    def own_texts(self, paths: Iterable[str]) -> set[str]:
        """The paths that the row's own ``text`` patterns name."""
        return {p for p in paths if any(glob_match(p, g) for g in self.text)}

    def shared_texts(self, platform: str) -> list[str]:
        """The catalogue's texts that a package with this label must carry."""
        return self.shared.get(system_of(platform), [])


def system_of(platform: str) -> str:
    """The operating system a platform label starts with."""
    return platform.split("-", 1)[0]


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
        package.contents[relative] = read_limited(archive, relative, stream)
        return
    if keep is not None and keep(relative):
        data = read_limited(archive, relative, stream)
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


def is_crate_manifest(path: str) -> bool:
    """Whether the check reads this file for the Rust crates' notices."""
    return path.endswith(CRATE_MANIFEST)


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
    """ELF and PE files outside site-packages, or inside it but claimed by no distribution or copied into its wheel."""
    owned = owned_files(package)
    return sorted(
        p
        for p in package.native
        if "site-packages/" not in p or p not in owned or sources.GRAFTED.search(p)
    )


def load_components(
    path: Path = NATIVE,
) -> tuple[list[Component], dict[str, list[str]]]:
    """The curated native components, and the texts this repo ships for wheels that carry none."""
    with path.open("rb") as handle:
        config = tomllib.load(handle)
    catalogue = Catalogue()
    rows = [r for row in config["component"] for r in (row, *_held(row, catalogue))]
    components = [_component(row, catalogue) for row in rows]
    for component in components:
        _check_archive_row(component)
    supplied = {canonical(r["name"]): r["files"] for r in config.get("python_text", [])}
    return components, supplied


def _held(row: dict[str, Any], catalogue: Catalogue) -> list[dict[str, Any]]:
    """One row per library that the catalogue knows to be linked into this row's files."""
    if not is_catalogue_row(row):
        return []
    found: dict[str, dict[str, Any]] = {}
    for held in catalogue.held(row["id"], row["platforms"]):
        entry = found.setdefault(
            held["id"],
            {"id": held["id"], "platforms": [], "files": [], "linked": True},
        )
        for key, values in (
            ("platforms", held["platforms"]),
            ("files", [p for b in held["binaries"] for p in _narrowed(row, b)]),
        ):
            entry[key] += [value for value in values if value not in entry[key]]
    return list(found.values())


def _narrowed(row: dict[str, Any], binary: str) -> list[str]:
    """The row's paths cut down to one file pattern; a path that ends in ``*`` alone counts only if no other fits."""
    named, loose = [], []
    for glob in row["files"]:
        folder, _, name = glob.rpartition("/")
        if glob_match(name, binary):
            named.append(glob)
        elif glob_match(binary, name):
            (loose if name == "*" else named).append(f"{folder}/{binary}")
    return named or loose


def _component(row: dict[str, Any], catalogue: Catalogue) -> Component:
    """One table row; a row that names only an id gets its answers and texts from the catalogue."""
    notices = []
    shared: dict[str, list[str]] = {}
    if is_catalogue_row(row):
        catalogue.check_row(row)
        ident = row["id"]
        known = catalogue.component(ident)
        notices.append(catalogue.notice(ident))
        for system, names in SYSTEMS.items():
            ships = set(names) & set(row["platforms"])
            if ships:
                texts = catalogue.texts(ident, ships)
                shared[system] = [f"licenses/{ident}/{packaged_name(t)}" for t in texts]
        row = {
            **row,
            "name": known["name"],
            "license": known["spdx"],
            "source": sources.shared_source(catalogue, ident, row["platforms"]),
        }
    else:
        sources.check_own_source(row)
    archives = archive_specs(row)
    builds = {s.url.rsplit("/", 1)[-1].rpartition("_")[0] for s in archives.values()}
    notices += [row.get("notice", ""), *(f"Ubuntu's {b}." for b in sorted(builds))]
    return Component(
        row["name"],
        row["license"],
        row["source"],
        row["files"],
        row.get("text", []),
        row.get("text_url", ""),
        notice=" ".join(" ".join(notices).split()),
        shared=shared,
        archives=archives,
        archive_texts=dict(row.get("archive_texts", {})),
        linked=row.get("linked", False),
    )


def _check_archive_row(component: Component) -> None:
    """A row that names archives gives valid per-architecture tables, one literal library file and each text it supplies."""
    if not component.archives and not component.archive_texts:
        return
    missing = []
    if not component.archives:
        missing.append("an [component.archive.<arch>] table")
    for arch, spec in sorted(component.archives.items()):
        missing.extend(archive_spec_problems(arch, spec))
    if not component.archive_texts:
        missing.append("archive_texts")
    if len(component.files) != 1 or set("*?[") & set(component.files[0]):
        missing.append("exactly one literal path in files")
    texts = {*component.text, *component.shared.get("linux", [])}
    if not set(component.archive_texts) <= texts:
        missing.append("archive_texts keys that are texts of the row")
    if missing:
        msg = f"{component.name}: an archive-backed row needs {', '.join(missing)}"
        raise NoticeError(msg)


def archived_paths(components: list[Component]) -> Callable[[str], bool]:
    """The bundle paths an archive-backed row compares byte for byte; ``read_package`` keeps exactly these."""
    globs = [g for c in components if c.archives for g in c.files]
    return lambda relative: any(glob_match(relative, g) for g in globs)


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
    archived: dict[tuple[str, str], Archived] | None = None,
) -> None:
    """Mark the components whose binaries one package carries, with their shipped texts."""
    for path in native_files(package):
        owners = covering(path, components)
        if not owners:
            problems.append(f"{package.platform}: no native component covers {path}")
        for owner in owners:
            owner.platforms.setdefault(package.platform, [])
            if archived is not None and owner.archives:
                _check_archived_bytes(package, path, owner, archived, problems)
    system = system_of(package.platform)
    for component in (c for c in components if package.platform in c.platforms):
        required = component.shared_texts(package.platform)
        texts = component.own_texts(package.files) | (set(required) & package.files)
        component.platforms[package.platform] = sorted(texts)
        problems.extend(
            f"{package.platform}: {component.name} is missing required text {path}"
            for path in required
            if path not in package.files
        )
        if component.shared and system not in component.shared:
            problems.append(
                f"{package.platform}: {component.name}'s row names no {system} platform"
            )
        elif not (texts or component.text_url or component.notice):
            problems.append(
                f"{package.platform}: {component.name} has no shipped text, text_url or notice"
            )


def _check_archived_bytes(
    package: Package,
    path: str,
    component: Component,
    archived: dict[tuple[str, str], Archived],
    problems: list[str],
) -> None:
    """A bundled library must be the build of its own architecture's archive; see ``elf_same_build``."""
    arch = deb_arch(package.platform)
    archive = archived.get((component.name, arch or ""))
    if archive is None:
        problems.append(
            f"{package.platform}: {path} needs {component.name}'s {arch or 'Debian'} archive, which the row does not name"
        )
        return
    data = package.contents.get(path)
    if data is None:
        problems.append(
            f"{package.platform}: {path} was not read, so it cannot be compared with {archive.path.name}"
        )
        return
    reason = elf_same_build(data, archive.member)
    if reason:
        problems.append(
            f"{package.platform}: {path} {reason}; the archive's file is {archive.member_path} of {archive.path.name}"
        )


def collect(
    packages: list[Package],
    components: list[Component],
    supplied: dict[str, list[str]],
    archived: dict[tuple[str, str], Archived] | None = None,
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
    archived: dict[tuple[str, str], Archived] | None = None,
) -> str:
    """The notice for these packages; fails on a binary or distribution it cannot account for."""
    dists, rows, problems = collect(packages, components, supplied, archived)
    if problems:
        raise NoticeError("; ".join(problems))
    return render(
        sorted(dists.values(), key=lambda d: (canonical(d.name), d.version)),
        [c for c in rows if c.platforms],
    )


def _carried(component: Component, listed: list[Component]) -> dict[str, list[str]]:
    """The platforms whose packages carry this component by a rendered notice, with the texts it has today."""
    same = [
        old
        for old in listed
        if any(glob_match(new, was) for new in component.files for was in old.files)
    ]
    if not same and not component.linked:
        same = [old for old in listed if old.name == component.name]
    found: dict[str, set[str]] = {}
    for old in same:
        for platform, texts in old.platforms.items():
            if component.shared and system_of(platform) not in component.shared:
                continue
            known = found.setdefault(platform, set(component.shared_texts(platform)))
            known |= component.own_texts(texts)
    return {platform: sorted(texts) for platform, texts in found.items()}


def refresh(existing: str, components: list[Component]) -> str:
    """The notice with today's answers of the table and the catalogue; which package carries what stays."""
    dists, listed = parse(existing)
    rows = [replace(c, platforms=_carried(c, listed)) for c in components]
    tabled = {path for component in components for path in component.files}
    lost = [old.name for old in listed if not set(old.files) <= tabled]
    if lost:
        msg = f"the table no longer covers all files of {', '.join(lost)}; generate the notice from packages"
        raise NoticeError(msg)
    return render(dists, [c for c in rows if c.platforms])


def merge(
    existing: str,
    packages: list[Package],
    components: list[Component],
    supplied: dict[str, list[str]],
    archived: dict[tuple[str, str], Archived] | None = None,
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
    out: list[Component] = []
    for fresh in rows:
        kept = _carried(fresh, old_components)
        platforms = {p: t for p, t in kept.items() if p not in given} | fresh.platforms
        if platforms:
            out.append(replace(fresh, platforms=platforms))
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
        if component.notice:
            out.append(f"    notice: {component.notice}")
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
        elif line.startswith("    ") and dists and "    source: " not in line:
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


def _check_crates(package: Package) -> list[str]:
    """A Rust module whose crate notices the package lacks, whole or in part."""
    problems = []
    for site in sorted(
        {m["site"] or "" for m in map(RUST_MODULE.fullmatch, package.files) if m}
    ):
        manifest = f"{site}{CRATE_MANIFEST}"
        if manifest not in package.contents:
            problems.append(
                f"{package.platform}: orchestrant._oxidant has no crate notices: {manifest} is missing"
            )
            continue
        crates = json.loads(package.contents[manifest])["packages"]
        paths = [
            f"{posixpath.dirname(manifest)}/{file['path']}"
            for crate in crates
            for file in crate["files"]
        ]
        if not paths:
            problems.append(f"{package.platform}: {manifest} names no crate text")
        problems += [
            f"{package.platform}: the crate text {path} is missing"
            for path in paths
            if path not in package.files
        ]
    return problems


def check(package: Package) -> list[str]:
    """Differences between a built package and the notice it ships; empty when they agree."""
    if NOTICE_NAME not in package.contents:
        return [f"{package.platform}: the package ships no {NOTICE_NAME} at its root"]
    try:
        notice = package.contents[NOTICE_NAME].decode("utf-8")
        dists, components = parse(notice)
    except (NoticeError, ValueError, UnicodeDecodeError) as error:
        return [f"{package.platform}: the shipped {NOTICE_NAME} is malformed: {error}"]
    return [
        *_check_dists(package, dists),
        *_check_components(package, components),
        *_check_crates(package),
        *(f"{package.platform}: {entry}" for entry in sources.silent(notice)),
    ]


def _written(args: argparse.Namespace) -> str:
    """The notice that ``generate`` or ``refresh`` writes."""
    components, supplied = load_components(args.native)
    if args.mode == "refresh":
        notice = refresh(args.output.read_text(encoding="utf-8"), components)
        return sources.with_sources(notice, args.native)
    archived = load_archives(args.archive, components, args.texts)
    packages = [read_package(p, archived_paths(components)) for p in args.packages]
    if args.update:
        existing = args.output.read_text(encoding="utf-8")
        notice = merge(existing, packages, components, supplied, archived)
    else:
        notice = generate(packages, components, supplied, archived)
    return sources.with_sources(notice, args.native)


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("mode", choices=("generate", "check", "refresh"))
    parser.add_argument(
        "packages",
        nargs="*",
        type=Path,
        help="built .tar.gz/.zip packages; refresh takes none",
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
        default=CATALOGUE.with_name("texts"),
        help="the directory of the shipped native texts",
    )
    parser.add_argument(
        "--update",
        action="store_true",
        help="replace only the rows of the given packages' platforms in the notice at --output",
    )
    args = parser.parse_args(argv)
    if bool(args.packages) == (args.mode == "refresh"):
        parser.error("generate and check need packages, and refresh takes none")
    try:
        if args.mode != "check":
            args.output.write_text(_written(args), encoding="utf-8", newline="\n")
            return 0
        packages = [read_package(p, is_crate_manifest) for p in args.packages]
        problems = [problem for package in packages for problem in check(package)]
    except (NoticeError, OSError, tarfile.TarError, zipfile.BadZipFile) as error:
        print(f"third-party notices: {error}", file=sys.stderr)  # noqa: T201
        return 1
    for problem in problems:
        print(f"third-party notices: {problem}", file=sys.stderr)  # noqa: T201
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
