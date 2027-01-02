"""A store of compiled modules: a pull request takes the one that exactly its inputs gave, every other run builds and keeps it."""

import hashlib
import logging
import os
import shutil
import subprocess
from collections.abc import Callable, Iterable, Mapping
from pathlib import Path


LOGGER = logging.getLogger(__name__)
# The hub's lane mounts the store and names what this run may do with it: `take` in a pull request, `keep` in the others.
STORE_VARIABLE = "KATAGLYPHIS_BUILT_MODULES"
MODE_VARIABLE = "KATAGLYPHIS_BUILT_MODULES_MODE"
# What a build writes or git keeps for itself; every other file counts.
UNREAD = frozenset({".git", "target", "__pycache__"})
# What a compile reads from the environment.
ENVIRONMENT = ("CARGO_", "RUST", "CC", "CXX", "CFLAGS", "CXXFLAGS", "LDFLAGS", "AR")
# The GIL's and the free-threaded module of two states of develop.
KEPT = 4


def input_files(paths: Iterable[Path]) -> list[Path]:
    """Every file a build may read below the paths, in one order on every machine."""
    found: set[Path] = set()
    for path in paths:
        if path.is_file():
            found.add(path)
            continue
        for directory, names, files in os.walk(path):
            names[:] = [name for name in names if name not in UNREAD]
            found.update(Path(directory, name) for name in files)
    return sorted(found, key=lambda path: path.as_posix())


def module_key(
    paths: Iterable[Path],
    tools: Iterable[tuple[str, ...]],
    name: str,
    environment: Mapping[str, str],
) -> str:
    """One hash over the sources, the tools' versions, the module's name and what the environment tells a compiler."""
    digest = hashlib.sha256()

    def add(label: str, value: bytes) -> None:
        digest.update(f"{label}\0{len(value)}\0".encode())
        digest.update(value)

    add("name", name.encode())
    for path in input_files(paths):
        add(path.as_posix(), path.read_bytes())
    for tool in tools:
        result = subprocess.run(tool, check=True, stdout=subprocess.PIPE)  # noqa: S603
        add(" ".join(tool), result.stdout)
    for variable in sorted(environment):
        if variable.startswith(ENVIRONMENT):
            add(variable, environment[variable].encode())
    return digest.hexdigest()


def drop_old(store: Path, kept: int = KEPT) -> None:
    """Keep the newest entries, so the lane's cache does not grow."""
    entries = sorted(store.iterdir(), key=lambda entry: entry.stat().st_mtime)
    for entry in entries[:-kept]:
        shutil.rmtree(entry)


def built_once(module: Path, key: Callable[[], str], build: Callable[[], None]) -> bool:
    """Leave the module at its place, from the store or from `build`; True when the store had it."""
    mode = os.environ.get(MODE_VARIABLE, "")
    store = Path(os.environ.get(STORE_VARIABLE, ""))
    if mode not in ("take", "keep") or not store.is_absolute() or not store.is_dir():
        build()
        return False
    entry = store / key()
    stored = entry / module.name
    if mode == "take" and stored.is_file():
        module.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(stored, module)
        LOGGER.warning("%s comes from the store, entry %s", module.name, entry.name)
        return True
    build()
    if mode == "keep":
        entry.mkdir(exist_ok=True)
        shutil.copy(module, stored)
        os.utime(entry)
        drop_old(store)
    return False
