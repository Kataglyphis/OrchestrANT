"""Which compiled files a wheel may hold."""

import re
import sysconfig
from pathlib import Path


NATIVE_SUFFIXES = (".so", ".pyd")
# The CPython tag of an extension: .cpython-315t-x86_64-linux-gnu.so or .cp315t-win_amd64.pyd.
ABI_TAG = re.compile(r"\.(?:cpython-|cp)(\d+t?)-[^.]+\.(?:so|pyd)$")


def loads_here(name: str, ext_suffix: str) -> bool:
    """Whether the interpreter with this EXT_SUFFIX loads the file; one without a CPython tag passes."""
    named, wanted = ABI_TAG.search(name), ABI_TAG.search(ext_suffix)
    return named is None or wanted is None or named.group(1) == wanted.group(1)


def prune_native(package: Path, *, pure: bool, ext_suffix: str | None = None) -> None:
    """Drop the libraries a test sync left in the tree: each from a pure wheel, those of another ABI from a binary one."""
    suffix = ext_suffix or str(sysconfig.get_config_var("EXT_SUFFIX"))
    for path in sorted(package.rglob("*")):
        if path.suffix in NATIVE_SUFFIXES and (
            pure or not loads_here(path.name, suffix)
        ):
            path.unlink()
