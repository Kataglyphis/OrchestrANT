"""The CPUs the thread rules count: the affinity mask, capped by every cgroup v2 quota up to the root (hub CON304)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from orchestrant.hub import hub_module


if TYPE_CHECKING:
    import usable_cpus as rule
else:
    rule = hub_module("usable_cpus")


usable_cpus = rule.usable_cpus
