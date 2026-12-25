"""orchestrant.hub: the hub's modules, compiled into the wheel or read from a checkout (ANTfrastructure CON289)."""

import ast
import re
import sys
from pathlib import Path

import pytest

from orchestrant import cpus, hub
from orchestrant.smoke import ort_profile


ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.source_tree
@pytest.mark.parametrize(
    "name", ["dxgi_adapters", "ort_plugin_eps", "usable_cpus", "verify_ort_profile"]
)
def test_a_checkout_reads_the_hub_file_itself(name: str) -> None:
    """A checkout never runs a stale copy from orchestrant/_hub, and registers what it runs as an import does."""
    module = hub.hub_module(name)
    assert module.__file__ == str(hub.CHECKOUT_DIR / f"{name}.py")
    assert sys.modules[f"orchestrant._hub.{name}"] is module


@pytest.mark.source_tree
def test_setup_copies_every_hub_module_the_package_loads() -> None:
    """A module missing from setup.py's list is missing in the wheel alone, where no checkout shows it."""
    setup = ast.parse((ROOT / "setup.py").read_text(encoding="utf-8"))
    copied = [
        ast.literal_eval(node.value)
        for node in setup.body
        if isinstance(node, ast.Assign)
        and ast.unparse(node.targets[0]) == "HUB_MODULES"
    ]
    loaded = {
        name
        for path in (ROOT / "orchestrant").rglob("*.py")
        for name in re.findall(
            r'hub_module\("(\w+)"\)', path.read_text(encoding="utf-8")
        )
    }
    assert [sorted(loaded)] == [sorted(names) for names in copied]


def test_the_thread_rules_count_by_the_hubs_rule() -> None:
    """orchestrant.cpus holds the hub's own count, and on this host it gives at least one CPU."""
    assert cpus.usable_cpus is hub.hub_module("usable_cpus").usable_cpus
    assert cpus.usable_cpus() >= 1


def test_the_bundle_counts_by_the_hubs_rule() -> None:
    """ort_profile's count is the hub's, memcpy left out."""
    events = [
        {
            "cat": "Node",
            "args": {"provider": "CPUExecutionProvider", "op_name": "Conv"},
        },
        {
            "cat": "Node",
            "args": {"provider": "CPUExecutionProvider", "op_name": "MemcpyToHost"},
        },
    ]
    assert dict(ort_profile.operator_counts(events)) == {"CPUExecutionProvider": 1}
