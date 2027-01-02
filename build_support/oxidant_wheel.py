"""Which compiled files a wheel may hold, and the notices of the Rust crates its module links."""

import hashlib
import json
import logging
import re
import shutil
import subprocess
import sys
import sysconfig
import tempfile
from pathlib import Path
from typing import Any


NATIVE_SUFFIXES = (".so", ".pyd")
# The directory beside the module; orchestrant.engines and scripts/third_party_notices.py look for its manifest.json.
NOTICES_DIR = "_oxidant_licenses"
OXIDANT = "third_party/OxidANT"
STAGER = (
    "third_party/ANTfrastructure/linux/scripts/06-packaging/stage-cargo-licenses.py"
)
# The systems the hub's stager runs on, and the only ones a lane publishes a wheel for.
PUBLISHED_SYSTEMS = ("linux", "win32")
# What the module is made from: its crate, the crates of OxidANT it links, and the code that builds it.
MODULE_INPUTS = (
    Path("native"),
    Path(OXIDANT),
    Path("setup.py"),
    Path("build_support"),
)
MODULE_TOOLS = (("rustc", "-vV"), ("cargo", "-V"), ("clang", "--version"))
# The CPython tag of an extension: .cpython-315t-x86_64-linux-gnu.so or .cp315t-win_amd64.pyd.
ABI_TAG = re.compile(r"\.(?:cpython-|cp)(\d+t?)-[^.]+\.(?:so|pyd)$")


def loads_here(name: str, ext_suffix: str) -> bool:
    """Whether the interpreter with this EXT_SUFFIX loads the file; one without a CPython tag passes."""
    named, wanted = ABI_TAG.search(name), ABI_TAG.search(ext_suffix)
    return named is None or wanted is None or named.group(1) == wanted.group(1)


def prune_native(
    package: Path, *, keep_module: bool, ext_suffix: str | None = None
) -> None:
    """Drop the libraries an earlier build left in the tree, all but a module of this ABI that the wheel is to keep.

    The crate notices go with the last module they belong to.
    """
    suffix = ext_suffix or str(sysconfig.get_config_var("EXT_SUFFIX"))
    for path in sorted(package.rglob("*")):
        kept = keep_module and path.name.startswith("_oxidant.")
        if path.suffix in NATIVE_SUFFIXES and not (
            kept and loads_here(path.name, suffix)
        ):
            path.unlink()
    for notices in sorted(package.rglob(NOTICES_DIR)):
        if not any(notices.parent.glob("_oxidant.*")):
            shutil.rmtree(notices)


def crate_policy(root: Path) -> dict[str, Any]:
    """OxidANT's licence policy as seen from this repository's root, plus the text of this repository's own crate."""
    policy = json.loads(
        (root / OXIDANT / "packaging/cargo-license-policy.json").read_text(
            encoding="utf-8"
        )
    )
    for entry in policy["packages"].values():
        for item in entry.get("files", []):
            if item["root"] == "workspace":
                item["path"] = f"{OXIDANT}/{item['path']}"
    text = (root / "LICENSE").read_bytes()
    policy["packages"]["orchestrant_oxidant@0.0.0"] = {
        "files": [
            {
                "root": "workspace",
                "path": "LICENSE",
                "sha256": hashlib.sha256(text).hexdigest(),
                "provenance": "https://github.com/Kataglyphis/OrchestrANT/blob/main/LICENSE",
            }
        ]
    }
    return policy


def crate_metadata(root: Path, target: str) -> dict[str, Any]:
    """The locked graph of native/ for one target; its workspace is the root, where the policy's paths start."""
    command = ["cargo", "metadata", "--locked", "--format-version", "1"]
    result = subprocess.run(  # noqa: S603
        [*command, "--filter-platform", target],
        cwd=root / "native",
        check=True,
        stdout=subprocess.PIPE,
    )
    return {**json.loads(result.stdout), "workspace_root": str(root)}


def host_target() -> str:
    """The target cargo builds for when none is named."""
    version = subprocess.run(
        ["rustc", "-vV"],  # noqa: S607
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    ).stdout
    return version.split("host: ", 1)[1].split("\n", 1)[0].strip()


def stage_notices(package: Path, target: str | None, root: Path | None = None) -> None:
    """Put the notices of the module's crates beside it, with the hub's stager; a crate without a text fails the build."""
    root = (root or Path()).resolve()
    target = target or host_target()
    output = package.resolve() / NOTICES_DIR
    if output.exists():
        shutil.rmtree(output)
    if sys.platform not in PUBLISHED_SYSTEMS:
        logging.getLogger(__name__).warning(
            "This wheel has no notices of its Rust crates: do not publish it."
        )
        return
    with tempfile.TemporaryDirectory() as work:
        inputs = {
            "metadata": crate_metadata(root, target),
            "policy": crate_policy(root),
        }
        command = [sys.executable, str(root / STAGER), "--workspace", str(root)]
        for name, value in inputs.items():
            path = Path(work) / f"{name}.json"
            path.write_text(json.dumps(value), encoding="utf-8")
            command += [f"--{name}", str(path)]
        command += ["--root-package", "orchestrant_oxidant", "--target", target]
        subprocess.run([*command, "--output-dir", str(output)], check=True)  # noqa: S603
