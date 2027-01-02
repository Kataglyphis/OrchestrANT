#!/usr/bin/env python3
"""Put the emoji and symbol fonts a browser view asks for where Flet serves them; the hub's lock names them by SHA-256."""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType


ROOT = Path(__file__).resolve().parents[1]
HUB_FETCHER = (
    ROOT
    / "third_party/ANTfrastructure/linux/scripts/05-frameworks/flutter/fetch-fallback-fonts.py"
)
# Flet's engine asks for assets/fonts/<family>/<version>/<file>, and Flet looks in the viewers' assets folder first.
FONTS = ROOT / "orchestrant/pipeline/ui/assets/assets/fonts"


def hub_fetcher() -> ModuleType:
    """The hub's font fetcher, whose file name is no module name."""
    spec = importlib.util.spec_from_file_location("fetch_fallback_fonts", HUB_FETCHER)
    if spec is None or spec.loader is None:
        raise ImportError(HUB_FETCHER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def locked_fonts(hub: ModuleType) -> dict[str, str]:
    """The SHA-256 of each font the hub locks, by the path the engine asks for."""
    rows = hub._fetcher().read_lock(hub.HERE / "fallback-fonts.lock")  # noqa: SLF001
    return {url.removeprefix(hub.GSTATIC): sha for sha, _name, url in rows}


def place_fonts(dest: Path) -> int:
    """Fetch what is missing in dest, from the CI image's store where it has one; the number of fonts."""
    hub = hub_fetcher()
    lock = hub._fetcher()  # noqa: SLF001
    rows = lock.read_lock(hub.HERE / "fallback-fonts.lock")
    hub.place(lock, rows, dest, hub.default_cache(), hub.default_store(None))
    return len(rows)


if __name__ == "__main__":
    sys.stdout.write(f"{place_fonts(FONTS)} fonts in {FONTS}\n")
