"""Lay out OrchestrANT's Android app for `flet build apk`: the entry, its data, and the packages it is made of."""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import shutil
import sys
import tomllib
import zipfile
from pathlib import Path


REPO = Path(__file__).resolve().parents[2]
# Android's name for a processor, and how Python names it in a module's file.
ABIS = {"arm64-v8a": "aarch64", "x86_64": "x86_64"}
CODE = {".py", ".json", ".txt", ".jpg", ".png"}


def wheel(
    folder: Path,
    name: str,
    version: str,
    tag: str,
    needs: list[str],
    files: dict[str, bytes],
) -> Path:
    """Write a wheel of `files`, whose keys are its paths."""
    info = f"{name}-{version}.dist-info"
    files = dict(files)
    requires = "".join(f"Requires-Dist: {need}\n" for need in needs)
    files[f"{info}/METADATA"] = (
        f"Metadata-Version: 2.4\nName: {name}\nVersion: {version}\n{requires}".encode()
    )
    pure = str(tag.endswith("-any")).lower()
    files[f"{info}/WHEEL"] = (
        f"Wheel-Version: 1.0\nGenerator: stage_app\nRoot-Is-Purelib: {pure}\nTag: {tag}\n".encode()
    )
    rows = [
        f"{path},sha256={base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b'=').decode()},{len(data)}"
        for path, data in files.items()
    ]
    files[f"{info}/RECORD"] = "\n".join([*rows, f"{info}/RECORD,,", ""]).encode()
    target = folder / f"{name}-{version}-{tag}.whl"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as packed:
        for path, data in files.items():
            packed.writestr(path, data)
    return target


def tree(root: Path, prefix: str, kinds: set[str] | None = None) -> dict[str, bytes]:
    """Every file below `root` under `prefix`; with `kinds` only those endings."""
    return {
        f"{prefix}/{path.relative_to(root).as_posix()}": path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file()
        and "__pycache__" not in path.parts
        and (kinds is None or path.suffix in kinds)
    }


def anthology() -> dict[str, bytes]:
    """ANThology's Flet controls, with ANThology inside them: Flet registers each folder of `flutter` as one."""
    source = REPO / "third_party" / "ANThology"
    controls = source / "packages" / "anthology_flet"
    pubspec = (controls / "pubspec.yaml").read_text(encoding="utf-8")
    beside = "path: ../..\n"
    if beside not in pubspec:
        sys.exit("anthology_flet's pubspec no longer names ANThology by path: ../..")
    at = "flutter/anthology_flet"
    return {
        f"{at}/pubspec.yaml": pubspec.replace(beside, "path: anthology\n").encode(),
        **tree(controls / "lib", f"{at}/lib"),
        f"{at}/anthology/pubspec.yaml": (source / "pubspec.yaml").read_bytes(),
        **tree(source / "lib", f"{at}/anthology/lib"),
        **tree(source / "assets", f"{at}/anthology/assets"),
    }


def android_level(library: bytes) -> int:
    """The Android API level a library was built for, from the note the NDK leaves in it; 0 without one."""
    note = b"\x01\x00\x00\x00Android\x00"
    at = library.find(note)
    start = at + len(note)
    return int.from_bytes(library[start : start + 4], "little") if at >= 0 else 0


def check_levels(files: list[Path], lowest: int) -> None:
    """End here if a library may not load on the oldest Android the app installs on."""
    for file in files:
        level = android_level(file.read_bytes())
        if level > lowest:
            sys.exit(
                f"{file} is built for Android API {level}, but the app installs from API {lowest} on"
            )


def data(target: Path) -> None:
    """What the packages keep in share/orchestrant: the model, the texts and the owner's profile."""
    rows = json.loads((REPO / "packaging" / "app.json").read_text(encoding="utf-8"))[
        "data"
    ]
    for row in rows:
        inside = row["to"].removeprefix("share/orchestrant/")
        if inside == row["to"]:
            continue
        if "lock" in row:
            lock = REPO / row["lock"]
            names = [
                line.split()[1]
                for line in lock.read_text(encoding="utf-8").splitlines()
                if len(line.split()) >= 3 and not line.startswith("#")
            ]
            sources = [lock, *(lock.with_name(name) for name in names)]
        else:
            sources = [REPO / row["from"]]
        for source in sources:
            place = target / (f"{inside}/{source.name}" if "lock" in row else inside)
            place.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, place)


def main() -> None:
    """Stage the app in `--out`."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="a new folder")
    parser.add_argument(
        "--module",
        action="append",
        required=True,
        metavar="ABI=FILE",
        help="lib_oxidant.so for one ABI",
    )
    parser.add_argument(
        "--library",
        action="append",
        default=[],
        metavar="ABI=FILE",
        help="a library beside it, such as the chain's ONNX Runtime",
    )
    args = parser.parse_args()
    version = (REPO / "VERSION.txt").read_text(encoding="utf-8").strip()
    project = tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))
    wanted = [
        need
        for need in project["project"]["optional-dependencies"]["frontend"]
        if need.startswith("flet[desktop]==")
    ]
    flet = "flet==" + wanted[0].split("==")[1].split(";")[0].strip()
    here = REPO / "packaging" / "android"
    pyproject = (here / "pyproject.toml").read_text(encoding="utf-8")
    libraries = [pair.split("=", 1) for pair in args.library]
    modules = [pair.split("=", 1) for pair in args.module]
    check_levels(
        [Path(file) for _, file in [*modules, *libraries]],
        tomllib.loads(pyproject)["tool"]["flet"]["android"]["min_sdk_version"],
    )
    wheels = args.out / "wheels"
    wheels.mkdir(parents=True)
    code = tree(REPO / "orchestrant", "orchestrant", CODE)
    # The hub's rule for the thread count, where orchestrant.hub looks for it in a wheel.
    code["orchestrant/_hub/__init__.py"] = b""
    code["orchestrant/_hub/usable_cpus.py"] = (
        REPO / "third_party/ANTfrastructure/shared/python/usable_cpus.py"
    ).read_bytes()
    for abi, module in modules:
        native = {
            f"orchestrant/_oxidant.cpython-315-{ABIS[abi]}-linux-android.so": Path(
                module
            ).read_bytes()
        }
        native |= {
            f"orchestrant/{Path(file).name}": Path(file).read_bytes()
            for name, file in libraries
            if name == abi
        }
        tag = f"cp315-cp315-android_24_{abi.replace('-', '_')}"
        wheel(
            wheels,
            "orchestrant",
            version,
            tag,
            [flet, "loguru", f"anthology_flet=={version}"],
            code | native,
        )
    wheel(wheels, "anthology_flet", version, "py3-none-any", [], anthology())
    source = args.out / "src"
    (source / "assets").mkdir(parents=True)
    shutil.copyfile(here / "main.py", source / "main.py")
    shutil.copyfile(REPO / "images" / "logo.png", source / "assets" / "icon.png")
    data(source / "data")
    (args.out / "pyproject.toml").write_text(
        pyproject.replace("0.0.0", version), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
