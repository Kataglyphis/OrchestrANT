"""Prove the packaged model executes operators on a physical AMD or NVIDIA GPU via DirectML."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from orchestrant.hub import hub_module
from orchestrant.smoke.ort_profile import operator_counts


if TYPE_CHECKING:
    import dxgi_adapters
else:
    dxgi_adapters = hub_module("dxgi_adapters")


def physical_adapter(vendor: str | None = None) -> tuple[int, str]:
    """Index and name of the vendor's biggest card, or of the biggest one a package is built for."""
    return dxgi_adapters.physical_adapter((vendor,) if vendor else ("amd", "nvidia"))


def _profile_session(model: str, index: int, device: str) -> dict[str, int]:
    """Profile the actual YOLO session, not a separate test-only session."""
    import numpy as np

    from orchestrant.yolo.providers import create_session

    with tempfile.TemporaryDirectory(prefix="orchestrant-directml-") as directory:
        session = create_session(
            model, index, device, profile_prefix=str(Path(directory) / "profile")
        )
        if "DmlExecutionProvider" not in session.get_providers():
            msg = f"DirectML was not activated in the {device} session"
            raise RuntimeError(msg)
        inputs = {
            entry.name: np.zeros(
                [dim if isinstance(dim, int) and dim > 0 else 1 for dim in entry.shape],
                dtype=np.float32,
            )
            for entry in session.get_inputs()
        }
        session.run(None, inputs)
        events = json.loads(Path(session.end_profiling()).read_text(encoding="utf-8"))
    counts = operator_counts(events)
    if not counts["DmlExecutionProvider"]:
        msg = f"No profiled model operator ran on DirectML in the {device} session"
        raise RuntimeError(msg)
    return dict(counts)


def main() -> int:
    """Profile explicit, packaged-default and automatic sessions on a matching GPU."""
    if len(sys.argv) not in (2, 3) or (
        len(sys.argv) == 3 and sys.argv[2] not in {"amd", "nvidia"}
    ):
        msg = "usage: python -m orchestrant.smoke.directml MODEL.onnx [amd|nvidia]"
        raise SystemExit(msg)
    index, adapter = physical_adapter(sys.argv[2] if len(sys.argv) == 3 else None)
    counts = _profile_session(sys.argv[1], index, "directml")
    from orchestrant.yolo.cli import parse_args

    defaults = parse_args(["--model", sys.argv[1]])
    if defaults.device != "directml" or defaults.gpu != index:
        msg = "The packaged default does not select the verified GPU adapter"
        raise RuntimeError(msg)
    default_counts = _profile_session(sys.argv[1], defaults.gpu, defaults.device)
    auto_counts = _profile_session(sys.argv[1], index, "auto")
    sys.stdout.write(
        json.dumps(
            {
                "adapter": adapter,
                "device_id": index,
                "providers": counts,
                "default_providers": default_counts,
                "auto_providers": auto_counts,
            }
        )
        + "\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
