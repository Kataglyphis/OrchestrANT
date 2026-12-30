"""The notices of the Rust crates, which a package with orchestrant._oxidant must carry."""

from __future__ import annotations

import json
import re
import sys
from typing import TYPE_CHECKING

import pytest

from .third_party_notices_fixtures import ELF, SITE, _members, _shipped, notices


if TYPE_CHECKING:
    from pathlib import Path


crates = sys.modules["third_party_notices_crates"]
RUST_FILES = {
    f"{SITE}/orchestrant/_oxidant.cpython-315-x86_64-linux-gnu.so": ELF,
    f"{SITE}/{crates.MANIFEST}": json.dumps(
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
    package = _shipped(tmp_path, native_toml, members)
    code = notices.main(["check", str(package), "--native", str(native_toml)])
    errors = capsys.readouterr().err
    assert (code, errors) == (0, "") if expected is None else expected in errors
