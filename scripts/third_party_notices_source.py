"""Where a package's GNU, Mozilla and similar code has its source: the addresses of the notice, and the check for them."""

from __future__ import annotations

import fnmatch
import re
import tarfile
import tomllib
import zipfile
from dataclasses import replace
from typing import TYPE_CHECKING, Any

from third_party_notices_binary import NoticeError
from third_party_notices_catalogue import names_version
from third_party_notices_core import SOURCE_LICENSE, canonical


if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from third_party_notices import Component
    from third_party_notices_catalogue import Catalogue


# What a wheel's build copied in or linked in; the wheel's RECORD claims these files, but its license does not cover them.
GRAFTED = re.compile(
    r"/site-packages/([^/]+\.libs/|onnxruntime_genai/|onnxruntime/capi/DirectML\.dll$)"
)
# Distributions name their license in free words, such as "GNU LGPL" or "Mozilla Public License 2.0 (MPL 2.0)".
FREE_WORDS = re.compile(
    r"GPL|\bGNU\b|\bMPL|\bCPL\b|Mozilla|General Public|Sleepycat", re.IGNORECASE
)
ENTRY = re.compile(r"^- (?P<name>.+?) \| (?P<license>.+?) \| ")


def shared_source(catalogue: Catalogue, ident: str, platforms: Iterable[str]) -> str:
    """The catalogue's address of the shipped version; one per platform where they differ."""
    found: dict[str, list[str]] = {}
    for platform in platforms:
        address = catalogue.source(ident, platform)
        found.setdefault(address or catalogue.component(ident)["url"], []).append(
            platform
        )
    if len(found) == 1:
        return next(iter(found))
    return "; ".join(f"{', '.join(names)}: {url}" for url, names in found.items())


def check_own_source(row: dict[str, Any]) -> None:
    """A full row under such a license names its version, and its source is that version's."""
    if not SOURCE_LICENSE.search(row["license"]):
        return
    version, source = row.get("version", ""), row["source"]
    if not version or not names_version(source, [{"version": version}]):
        msg = f"{row['name']} ({row['license']}): the source is not that of version {version or '(none given)'}: {source}"
        raise NoticeError(msg)


def as_shipped(
    components: list[Component], rows: list[dict[str, Any]]
) -> list[Component]:
    """The components, with the source of the version that today's images hold where a ``shipped`` row names one."""
    own = {row["name"]: row for row in rows}
    unknown = own.keys() - {component.name for component in components}
    if unknown:
        msg = f"shipped rows without a component: {', '.join(sorted(unknown))}"
        raise NoticeError(msg)
    for component in components:
        if component.name in own:
            check_own_source({**own[component.name], "license": component.license})
    return [
        replace(
            c,
            source=own[c.name]["source"],
            notice=_older(c.notice, own[c.name].get("words", {}), c.name),
        )
        if c.name in own
        else c
        for c in components
    ]


def _older(notice: str, words: dict[str, str], name: str) -> str:
    """The catalogue's notice with the shipped version's words in place of the recipe's."""
    for recipe, shipped in words.items():
        if recipe not in notice:
            msg = f"{name}: the notice no longer says {recipe}: correct or remove its shipped row"
            raise NoticeError(msg)
        notice = notice.replace(recipe, shipped)
    return notice


def _stating(package: Path, pattern: str) -> dict[str, bytes]:
    """The package's files that match, with their bytes; a tar is read only as far as the first."""
    if package.suffix == ".zip":
        with zipfile.ZipFile(package) as archive:
            names = [n for n in archive.namelist() if fnmatch.fnmatch(n, pattern)]
            return {name: archive.read(name) for name in names}
    with tarfile.open(package, "r|*") as archive:
        for member in archive:
            stream = archive.extractfile(member) if member.isfile() else None
            if stream and fnmatch.fnmatch(member.name, pattern):
                return {member.name: stream.read()}
    return {}


def outdated(package: Path, table: Path) -> list[str]:
    """Each ``shipped`` row whose version the package's file does not state, because the image has moved on."""
    with table.open("rb") as handle:
        rows = tomllib.load(handle).get("shipped", [])
    found = []
    for row in rows:
        root = row["file"].split("/", 1)[0]
        if not fnmatch.fnmatch(package.name, f"{root}.*"):
            continue
        files = _stating(package, row["file"]) or {f"no file {row['file']}": b""}
        found += [
            f"{package.name}: {name} does not state {row['states']}: correct or remove {row['name']}'s shipped row"
            for name, data in files.items()
            if row["states"].encode() not in data
        ]
    return found


def with_sources(notice: str, table: Path) -> str:
    """The notice with the source of each distribution under such a license, from the table's python_source rows."""
    with table.open("rb") as handle:
        rows = tomllib.load(handle).get("python_source", [])
    known = {canonical(row["name"]): row["source"] for row in rows}
    out: list[str] = []
    python = True
    for line in notice.splitlines():
        python = python and not line.startswith("Native components")
        if python and line.startswith("    source: "):
            continue
        out.append(line)
        entry = ENTRY.match(line) if python else None
        if entry and FREE_WORDS.search(entry["license"]):
            name, _, version = entry["name"].partition("==")
            if canonical(name) not in known:
                msg = f"{name} {version} ({entry['license']}) needs a python_source row"
                raise NoticeError(msg)
            source = known[canonical(name)].replace("{version}", version)
            if not names_version(source, [{"version": version}]):
                msg = f"{name}: the source is not that of version {version}: {source}"
                raise NoticeError(msg)
            out.append(f"    source: {source}")
    return "\n".join(out) + "\n"


def silent(notice: str) -> list[str]:
    """Each entry of a shipped notice under such a license that names no address of its source."""
    found = []
    lines = notice.splitlines()
    for number, line in enumerate(lines):
        entry = ENTRY.match(line)
        if not entry or not FREE_WORDS.search(entry["license"]):
            continue
        details = []
        for detail in lines[number + 1 :]:
            if not detail.startswith("    "):
                break
            details.append(detail)
        if not any(re.match(r"    source: .*https://", detail) for detail in details):
            found.append(f"{entry['name']} ({entry['license']}) names no source")
    return found
