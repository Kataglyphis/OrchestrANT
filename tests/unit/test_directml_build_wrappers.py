"""Check that each DirectML build wrapper names its own vendor and mode."""

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class BuildWrappers(unittest.TestCase):
    """The Windows GPU workflow picks a wrapper by the vendor in its name."""

    def test_each_wrapper_passes_its_own_vendor(self) -> None:
        """Each declared wrapper passes its own vendor and inventory mode."""
        for vendor in ("amd", "nvidia"):
            for mode in ("inventory", "candidate"):
                script = ROOT / f"scripts/windows/Build-DirectML-{vendor}-{mode}.ps1"
                content = script.read_text(encoding="utf-8")
                assert f"-Vendor {vendor}" in content
                assert ("-InventoryOnly" in content) == (mode == "inventory")
        builder = (ROOT / "scripts/windows/Build-DirectML.ps1").read_text(
            encoding="utf-8"
        )
        assert "[ValidateSet('amd', 'nvidia')]" in builder
        assert "orchestrant-directml-$Vendor" in builder

    def test_both_windows_x64_builds_take_the_wheel_from_the_checkout(self) -> None:
        """The sdist carries neither native/ nor OxidANT, so a wheel from it has no Rust engine."""
        windows = ROOT / "scripts/windows"
        settings = (windows / "python-ci.psd1").read_text(encoding="utf-8")
        assert re.search(r"(?m)^\s*BinaryWheelSource\s*=\s*'checkout'\s*$", settings)
        directml = (windows / "Build-DirectML.ps1").read_text(encoding="utf-8")
        assert "-BinaryWheelSource $settings.BinaryWheelSource\n" in directml


if __name__ == "__main__":
    unittest.main()
