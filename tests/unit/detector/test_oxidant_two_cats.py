"""OxidANT's Rust detector on the lossless two_cats.png, held to the Python engine's golden by the hub's comparator."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

from orchestrant import oxidant


if TYPE_CHECKING:
    from types import ModuleType, SimpleNamespace

# The Python engine's recorded run, which test_modelant_contracts.py holds that engine to.
GOLDEN = Path(__file__).with_name("two_cats_golden.json")
CAT = 15

# The golden's threshold: scripts/diagnostics/detector_parity.py captures at 0.25.
THRESHOLD = 0.25


@pytest.fixture(scope="module")
def bridge() -> Any:  # noqa: ANN401
    """The built module, or a skip where this install has none (ORCHESTRANT_REQUIRE_OXIDANT=1 fails instead)."""
    if not oxidant.available():
        if os.environ.get("ORCHESTRANT_REQUIRE_OXIDANT") == "1":
            pytest.fail(
                "ORCHESTRANT_REQUIRE_OXIDANT=1 but orchestrant._oxidant is not built"
            )
        pytest.skip("no orchestrant._oxidant here; ORCHESTRANT_OXIDANT=1 builds it")
    return oxidant.load()


@pytest.mark.parametrize("device", ["tract", "auto", "cpu", "xnnpack", "dnnl"])
def test_the_rust_engine_matches_the_python_golden(
    bridge: Any,  # noqa: ANN401
    device: str,
    model: Path,
    contracts: Path,
    runtime: SimpleNamespace,
    comparator: ModuleType,
    tmp_path: Path,
) -> None:
    """Both cats, the same count, IoU >= 0.90 and scores within 0.05 of the recorded Python run, on each CPU device."""
    if device not in bridge.devices():
        pytest.skip(f"{device} is not a device on this platform")
    image = runtime.cv2.imread(
        str(contracts / "two_cats.png"), runtime.cv2.IMREAD_COLOR
    )
    try:
        detector = oxidant.RustDetector.open(model, device)
    except RuntimeError as error:
        if device in {"tract", "auto"}:
            raise
        # A named ORT device needs the chain ORT, which only the images and packages carry.
        pytest.skip(f"{device} did not load here: {error}")
    found = detector.detect(image, conf_threshold=THRESHOLD).detections
    shot = {
        "schema_version": 1,
        "width": int(image.shape[1]),
        "height": int(image.shape[0]),
        "detections": [
            {
                "class": d["class_id"],
                "score": d["score"],
                "box": [float(v) for v in d["bbox"]],
            }
            for d in found
        ],
    }
    fresh = tmp_path / f"two_cats-{device}.json"
    fresh.write_text(json.dumps(shot), encoding="utf-8")
    assert sum(1 for d in found if d["class_id"] == CAT) >= 2, found
    comparator.compare(comparator.load(GOLDEN), comparator.load(fresh))
