# Copyright (c) 2026 Kataglyphis
# SPDX-License-Identifier: MIT
"""The family's Cython wheel build: compiler setup, setuptools commands and an atomic wheel rewrite."""

import base64
import copy
import csv
import hashlib
import importlib
import io
import os
import sys
import tempfile
import zipfile
from collections.abc import Mapping, MutableMapping
from pathlib import Path
from typing import Any


SOURCE_SUFFIXES = (".py", ".pyc", ".pyo", ".c", ".h", ".pxd", ".pyi")
COMPILER_DIRECTIVES: dict[str, str | bool] = {
    "language_level": "3",
    "emit_code_comments": False,
    "linetrace": False,
    "embedsignature": False,
    "binding": False,
    "profile": False,
    "annotation_typing": False,
    "initializedcheck": False,
    "warn.undeclared": False,
    "infer_types": False,
    # Else each module re-enables the GIL on 3.14t.
    "freethreading_compatible": True,
}


def cythonize_requested(environ: Mapping[str, str] = os.environ) -> bool:
    """CYTHONIZE is on; "1", "true", "yes" and "on" count in any case."""
    return environ.get("CYTHONIZE", "0").strip().lower() in ("1", "true", "yes", "on")


def use_clang(environ: MutableMapping[str, str] = os.environ) -> None:
    """Point setuptools at clang-cl on Windows and at clang elsewhere, where a set CC or CXX wins."""
    if sys.platform == "win32":
        environ.update({"CC": "clang-cl", "CXX": "clang-cl", "DISTUTILS_USE_SDK": "1"})
    else:
        environ.pop("DISTUTILS_USE_SDK", None)
        environ.setdefault("CC", "clang")
        environ.setdefault("CXX", "clang")


def optimisation_args(
    environ: Mapping[str, str] = os.environ,
) -> tuple[list[str], list[str]]:
    """The extra compile and link arguments of a release extension; on Linux hardened as by cmake/Hardening.cmake."""
    if sys.platform != "win32":
        compile_args, link_args = ["-O3", "-flto", "-fvisibility=hidden"], ["-flto"]
        if sys.platform == "linux":
            compile_args += ["-U_FORTIFY_SOURCE", "-D_FORTIFY_SOURCE=3"]
            compile_args += ["-fstack-protector-strong", "-fstack-clash-protection"]
            link_args += ["-Wl,-z,relro", "-Wl,-z,now"]
        return compile_args, link_args
    compile_args = ["/O2", "/MD"]
    # In VS's x64_arm64 environment (an arm64 cross lane), clang-cl compiles for the host unless told the target.
    if environ.get("VSCMD_ARG_TGT_ARCH", "").lower() == "arm64":
        compile_args.append("--target=aarch64-pc-windows-msvc")
    return compile_args, ["/OPT:REF", "/OPT:ICF", "/LTCG:OFF"]


def build_jobs() -> int:
    """The extensions to build at once: one per CPU this process may use."""
    # Python 3.12 has no process_cpu_count.
    return getattr(os, "process_cpu_count", os.cpu_count)() or 1


def build_commands(linker: str) -> dict[str, type[Any]]:
    """The build_ext and bdist_wheel commands of a Cython wheel; `linker` is what Windows links with."""
    # Imported by name: rewriting a wheel needs neither package, and a type checker has no stubs to resolve here.
    build_ext: Any = importlib.import_module("setuptools.command.build_ext").build_ext

    class ClangBuildExt(build_ext):
        """Build the extensions side by side, on Windows with clang-cl in place of MSVC's cl."""

        def finalize_options(self) -> None:
            super().finalize_options()
            # setuptools builds one extension at a time unless asked; --parallel still wins.
            if self.parallel is None:
                self.parallel = build_jobs()

        def build_extensions(self) -> None:
            # Here, before the threads start: in each extension, one thread's initialize() would undo another's tools.
            compiler: Any = self.compiler
            if compiler.compiler_type == "msvc":
                # The first compile() would initialize() and reset cc to cl.exe, so the first extension built with cl.
                if not getattr(compiler, "initialized", True):
                    compiler.initialize(self.plat_name)
                for tool, program in (
                    ("cc", "clang-cl"),
                    ("linker_so", linker),
                    ("linker", linker),
                ):
                    if hasattr(compiler, tool):
                        setattr(compiler, tool, program)
            super().build_extensions()

    commands: dict[str, type[Any]] = {"build_ext": ClangBuildExt}
    try:
        bdist_wheel: Any = importlib.import_module("wheel.bdist_wheel").bdist_wheel
    except ImportError:
        return commands

    class StripWheel(bdist_wheel):
        """Build the wheel, then drop its source files and rewrite a valid RECORD."""

        def run(self) -> None:
            super().run()
            for wheel in Path(getattr(self, "dist_dir", "dist")).iterdir():
                if wheel.suffix == ".whl":
                    rewrite_wheel(wheel, SOURCE_SUFFIXES)

    commands["bdist_wheel"] = StripWheel
    return commands


def rewrite_wheel(
    wheel_path: str | os.PathLike[str], exclude_suffixes: tuple[str, ...]
) -> None:
    """Remove excluded sources and signatures, then compress and hash every retained file."""
    wheel_path = Path(wheel_path)
    descriptor, temporary = tempfile.mkstemp(suffix=".whl", dir=wheel_path.parent)
    os.close(descriptor)
    try:
        with zipfile.ZipFile(wheel_path) as source:
            records = [
                info.filename
                for info in source.infolist()
                if info.filename.endswith(".dist-info/RECORD")
            ]
            if len(records) != 1:
                message = "a wheel must contain exactly one .dist-info/RECORD"
                raise ValueError(message)
            record_name = records[0]
            info_prefix = record_name.removesuffix("RECORD")
            record = io.StringIO(newline="")
            writer = csv.writer(record, lineterminator="\n")
            with zipfile.ZipFile(
                temporary, "w", compression=zipfile.ZIP_DEFLATED
            ) as target:
                for info in source.infolist():
                    name = info.filename
                    if (
                        name.endswith("/")
                        or name == record_name
                        or name.endswith(exclude_suffixes)
                    ):
                        continue
                    if name.startswith(info_prefix) and name.lower().endswith(
                        (".jws", ".asc", ".sig")
                    ):
                        continue
                    data = source.read(info)
                    output_info = copy.copy(info)
                    output_info.compress_type = zipfile.ZIP_DEFLATED
                    target.writestr(output_info, data)
                    digest = (
                        base64.urlsafe_b64encode(hashlib.sha256(data).digest())
                        .rstrip(b"=")
                        .decode()
                    )
                    writer.writerow([name, "sha256=" + digest, len(data)])
                writer.writerow([record_name, "", ""])
                info = zipfile.ZipInfo(record_name, date_time=(1980, 1, 1, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o644 << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                target.writestr(info, record.getvalue().encode("utf-8"))
        Path(temporary).replace(wheel_path)
    finally:
        Path(temporary).unlink(missing_ok=True)
