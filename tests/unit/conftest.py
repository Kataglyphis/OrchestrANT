"""Fixtures shared by the unit tests under tests/unit."""

from __future__ import annotations

import importlib
import os
from typing import TYPE_CHECKING, Any

import pytest

from .third_party_notices_fixtures import NATIVE_TOML


if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture(scope="session")
def bridge() -> Any:  # noqa: ANN401
    """``orchestrant._oxidant``, or a skip without it; ``ORCHESTRANT_REQUIRE_OXIDANT=1``, as in CI, fails instead."""
    oxidant = importlib.import_module("orchestrant.oxidant")
    if not oxidant.available():
        if os.environ.get("ORCHESTRANT_REQUIRE_OXIDANT") == "1":
            pytest.fail(
                "ORCHESTRANT_REQUIRE_OXIDANT=1 but orchestrant._oxidant is not built"
            )
        pytest.skip("no orchestrant._oxidant here; ORCHESTRANT_OXIDANT=1 builds it")
    return oxidant.load()


@pytest.fixture(
    params=[
        ("top_p must be between 0.0 and 1.0", "invalid_options"),
        ("top_k must be 0 or greater", "invalid_options"),
        (
            "top_k (258) must be less than or equal to vocab_size (257)",
            "invalid_options",
        ),
        (
            "max_length (5000) cannot be greater than model context_length (512)",
            "invalid_options",
        ),
        ("search max_length is 0", "invalid_options"),
        # Only the model's own genai_config.json sets it.
        ("num_beams (0) must be in [1, 32]", "generation_failed"),
        (
            'Guidance is unavailable in this build (guidance_type="json_schema"). Rebuild with use_guidance=true.',
            "json_schema_unsupported",
        ),
        (
            "Error creating grammar: Pointer '/definitions/guidance' does not exist",
            "generation_failed",
        ),
        (
            "Unable to open guidance tokenizer data: tokenizer.json",
            "generation_failed",
        ),
        (
            (
                "Could not allocate the key-value cache buffer of shape: [batch_size (1), num_key_value_heads (1), "
                "max_length (7), head_size (4)] for 1 layers. Try reducing the max_length requested or reducing the "
                "batch size."
            ),
            "generation_failed",
        ),
        (
            "D3D12 device removed: DXGI_ERROR_DEVICE_HUNG (0x887A0006)",
            "generation_failed",
        ),
        ("max_length needs more memory than is free", "generation_failed"),
    ],
    ids=[
        "top_p",
        "top_k_below_zero",
        "top_k_over_the_vocabulary",
        "max_length",
        "no_length",
        "num_beams",
        "no_llguidance",
        "grammar",
        "guidance_file",
        "out_of_memory",
        "device_lost",
        "unknown_words",
    ],
)
def generator_words(request: pytest.FixtureRequest) -> tuple[str, str]:
    """What GenAI 0.19 says when it creates no generator, and the kind of that failure; the last two texts are invented."""
    return request.param


@pytest.fixture
def native_toml(tmp_path: Path) -> Path:
    """The curated native components for the fixture packages."""
    path = tmp_path / "native.toml"
    path.write_text(NATIVE_TOML, encoding="utf-8")
    return path
