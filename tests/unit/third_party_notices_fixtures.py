"""Fixture packages and loaders shared by the third-party notice tests."""

from __future__ import annotations

import importlib.util
import io
import sys
import tarfile
from pathlib import Path
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from types import ModuleType


ROOT = Path(__file__).resolve().parents[2]
ELF = bytes((0x7F,)) + b"ELF fixture"


def _load(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    # dataclasses resolves annotations through sys.modules, so the module is registered before it runs.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


notices = _load(ROOT / "scripts" / "third_party_notices.py")
# The companion the tool imported, so its NoticeError is the one the tool raises.
binary = sys.modules["third_party_notices_binary"]

SITE = "runtime/lib/python3.15/site-packages"

NATIVE_TOML = """
[[component]]
name = "Fixture runtime"
license = "MIT"
source = "https://example.invalid/runtime"
files = ["runtime/lib/libfixture.so*"]
text = ["runtime/RUNTIME-LICENSE"]

[[component]]
name = "Unused"
license = "MIT"
source = "https://example.invalid/unused"
files = ["runtime/lib/libunused*"]
text_url = "https://example.invalid/unused/LICENSE"

[[component]]
name = "Fixture DirectML"
license = "MIT"
source = "https://example.invalid/directml"
files = ["runtime/DirectML.dll"]
text_url = "https://example.invalid/directml/LICENSE"

[[component]]
name = "Fixture MIGraphX plugin"
license = "MIT"
source = "https://example.invalid/plugin"
files = ["runtime/lib/python3.*/site-packages/onnxruntime/capi/libmigraphx-ep.so"]
text_url = "https://example.invalid/plugin/LICENSE"

[[python_text]]
name = "bare"
files = ["licenses/bare-LICENSE"]
"""


def _dist(name: str, version: str, *, text: bool = True) -> dict[str, bytes]:
    info = f"{SITE}/{name}-{version}.dist-info"
    record = [f"{name}/__init__.py,,", f"{name}/_native.so,,"]
    files = {
        f"{info}/METADATA": f"Metadata-Version: 2.4\nName: {name}\nVersion: {version}\nLicense-Expression: MIT\n".encode(),
        f"{SITE}/{name}/__init__.py": b"",
        f"{SITE}/{name}/_native.so": ELF,
    }
    if text:
        record.append(f"{name}-{version}.dist-info/licenses/LICENSE,,")
        files[f"{info}/licenses/LICENSE"] = b"MIT text\n"
    files[f"{info}/RECORD"] = "\n".join(record).encode()
    return files


def _members(
    *, extra: dict[str, bytes] | None = None, drop: tuple[str, ...] = ()
) -> dict[str, bytes]:
    members = {
        **_dist("alpha", "1.0"),
        **_dist("bare", "2.0", text=False),
        **_dist("orchestrant", "0.0.1"),
        "runtime/lib/libfixture.so.1": ELF,
        "runtime/RUNTIME-LICENSE": b"runtime text\n",
        "licenses/bare-LICENSE": b"bare text\n",
        "bin/yolo-monitor": b"#!/bin/sh\n",
    }
    members.update(extra or {})
    for name in drop:
        members.pop(name)
    return members


def _tar(path: Path, members: dict[str, bytes]) -> Path:
    with tarfile.open(path, "w:gz") as archive:
        for name, data in members.items():
            info = tarfile.TarInfo(f"orchestrant-0.0.1-linux-x86_64/{name}")
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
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
