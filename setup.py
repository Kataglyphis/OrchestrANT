"""Packaging setup helpers for optional Cython builds."""

import logging
import os
import runpy
import shutil
import sys
from pathlib import Path

from setuptools import Extension, setup
from setuptools.command.build_py import build_py


# The hub's Cython wheel build, a checked copy.
wheel_build = runpy.run_path(
    str(Path(__file__).parent / "build_support/kataglyphis_wheel.py")
)

oxidant_wheel = runpy.run_path(
    str(Path(__file__).parent / "build_support/oxidant_wheel.py")
)

built_modules = runpy.run_path(
    str(Path(__file__).parent / "build_support/built_modules.py")
)

LOGGER = logging.getLogger(__name__)

CYTHONIZE = wheel_build["cythonize_requested"]()

if CYTHONIZE:
    from Cython.Build import cythonize

# The default engine (owner 2026-11-30): every wheel carries it; an editable sync, which tests the source, only on 1.
OXIDANT_MANIFEST = Path("native/Cargo.toml")
OXIDANT_BRIDGE = Path("third_party/OxidANT/crates/py_bridge/Cargo.toml")
OXIDANT_RAW = os.getenv("ORCHESTRANT_OXIDANT", "auto").strip().lower()
OXIDANT_REQUIRED = OXIDANT_RAW in ("1", "true", "yes", "on")
EDITABLE = any(arg in ("editable_wheel", "develop") for arg in sys.argv[1:])
# The arm64 cross lane's cargo would build for the x64 host; that wheel takes the pure engine choice (--engine auto).
CROSS = (
    sys.platform == "win32"
    and os.environ.get("VSCMD_ARG_TGT_ARCH", "").lower() == "arm64"
)
OXIDANT = OXIDANT_REQUIRED or (
    OXIDANT_RAW == "auto"
    and not EDITABLE
    and not CROSS
    and OXIDANT_BRIDGE.is_file()
    and shutil.which("cargo") is not None
)

wheel_build["use_clang"]()


class CleanBuildPy(build_py):
    """Remove stale build outputs before copying package files, and libraries the wheel may not hold after it."""

    def run(self) -> None:
        """Ensure build/lib does not leak files from earlier builds."""
        build_lib = Path(self.build_lib)
        if build_lib.exists():
            shutil.rmtree(build_lib)
        super().run()
        # Only a binary wheel from the sdist takes the module a test sync left; a checkout builds its own.
        oxidant_wheel["prune_native"](build_lib, keep_module=CYTHONIZE and not OXIDANT)


dist_name = "OrchestrANT"
package_dir = "orchestrant"
version = Path("VERSION.txt").read_text().strip()


# Hub modules the bundle runs, copied in so Cython compiles them too: the wheel keeps no .py (CON289).
HUB_MODULES = ("dxgi_adapters", "ort_plugin_eps", "usable_cpus", "verify_ort_profile")


def copy_hub_modules(package_dir: str | Path) -> None:
    """Copy each hub module into package_dir/_hub, which orchestrant.hub imports in a wheel."""
    target = Path(package_dir) / "_hub"
    target.mkdir(exist_ok=True)
    (target / "__init__.py").write_text(
        '"""Hub modules setup.py copied in from third_party/ANTfrastructure (CON289)."""\n',
        encoding="utf-8",
    )
    for name in HUB_MODULES:
        source = Path("third_party/ANTfrastructure/shared/python") / f"{name}.py"
        copy = target / f"{name}.py"
        if source.is_file():
            shutil.copyfile(source, copy)
        # An sdist carries the copy and no third_party (MANIFEST.in), so the wheel built from it keeps that copy.
        elif not copy.is_file():
            msg = f"{source} is missing and {copy} too: check out the hub submodule before building"
            raise SystemExit(msg)


def list_py_files(package_dir: str | Path) -> list[str]:
    """Return Python source files under the package directory."""
    root = Path(package_dir)
    return [str(path) for path in root.rglob("*.py")]


copy_hub_modules(package_dir)
py_files = list_py_files(package_dir)

extensions = []
if CYTHONIZE:
    extra_compile_args, extra_link_args = wheel_build["optimisation_args"]()

    extensions = [
        Extension(
            py_file.replace(os.path.sep, ".")[:-3],  # + "_compiled",
            [py_file],
            extra_compile_args=extra_compile_args,
            extra_link_args=extra_link_args,
        )
        for py_file in py_files
    ]

setup_kwargs = {"name": dist_name, "version": version, "zip_safe": False}

if CYTHONIZE:
    cmds = {**wheel_build["build_commands"]("link.exe"), "build_py": CleanBuildPy}
    setup_kwargs.update(
        {
            "ext_modules": cythonize(
                extensions,
                compiler_directives=wheel_build["COMPILER_DIRECTIVES"],
            ),
            "cmdclass": cmds,
            "package_data": {"": ["*.c", "*.so", "*.pyd"]},
        }
    )
else:
    setup_kwargs.update({"cmdclass": {"build_py": CleanBuildPy}})

if OXIDANT:
    from setuptools_rust import Binding, RustExtension, build_rust

    if not OXIDANT_BRIDGE.is_file():
        msg = f"ORCHESTRANT_OXIDANT=1 needs {OXIDANT_BRIDGE}: git submodule update --init third_party/OxidANT"
        raise SystemExit(msg)

    class BuildRust(build_rust):
        """Build the module, then put the notices of its crates beside it."""

        def run_for_extension(self, ext: RustExtension) -> None:
            """Build it, or take what the same inputs gave before; the notices are staged anew either way."""
            module = Path(self.get_dylib_ext_path(ext, ext.name))
            target = self.target if isinstance(self.target, str) else None

            def key() -> str:
                return built_modules["module_key"](
                    oxidant_wheel["MODULE_INPUTS"],
                    oxidant_wheel["MODULE_TOOLS"],
                    f"{module.name} {target}",
                    os.environ,
                )

            def build() -> None:
                build_rust.run_for_extension(self, ext)

            built_modules["built_once"](module, key, build)
            oxidant_wheel["stage_notices"](module.parent, target)

    setup_kwargs["cmdclass"]["build_rust"] = BuildRust
    setup_kwargs["rust_extensions"] = [
        RustExtension(
            "orchestrant._oxidant",
            str(OXIDANT_MANIFEST),
            binding=Binding.PyO3,
            # An editable install builds debug otherwise, where tract runs a frame in seconds.
            debug=False,
            args=["--locked"],
        )
    ]

setup(**setup_kwargs)
