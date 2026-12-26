"""Whether a package carries the notices of the Rust crates in orchestrant._oxidant."""

from __future__ import annotations

import json
import posixpath
import re
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from third_party_notices import Package


# The module, and the crate notices that build_support/oxidant_wheel.py puts beside it.
MODULE = re.compile(r"(?P<site>.*/)?orchestrant/_oxidant\.[^/]+\.(so|pyd)")
MANIFEST = "orchestrant/_oxidant_licenses/manifest.json"


def is_manifest(path: str) -> bool:
    """Whether ``missing`` reads this file of the package."""
    return path.endswith(MANIFEST)


def missing(package: Package) -> list[str]:
    """The crate notices that a package with the module lacks, whole or in part."""
    problems = []
    for site in sorted(
        {m["site"] or "" for m in map(MODULE.fullmatch, package.files) if m}
    ):
        manifest = f"{site}{MANIFEST}"
        if manifest not in package.contents:
            problems.append(
                f"orchestrant._oxidant has no crate notices: {manifest} is missing"
            )
            continue
        crates = json.loads(package.contents[manifest])["packages"]
        paths = [
            f"{posixpath.dirname(manifest)}/{file['path']}"
            for crate in crates
            for file in crate["files"]
        ]
        if not paths:
            problems.append(f"{manifest} names no crate text")
        problems += [
            f"the crate text {path} is missing"
            for path in paths
            if path not in package.files
        ]
    return problems
