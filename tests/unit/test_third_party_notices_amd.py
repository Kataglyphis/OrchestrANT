"""What the AMD package carries beside its wheels."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .third_party_notices_fixtures import ELF, ROOT, SITE, _dist, _tar, notices


if TYPE_CHECKING:
    from pathlib import Path


def test_the_core_that_the_amd_plugin_links_is_inventoried(tmp_path: Path) -> None:
    """The second core has the short name and no wheel, so its row points at the texts of the wheel beside it."""
    components, supplied = notices.load_components(
        ROOT / "packaging" / "third-party-native.toml"
    )
    core = f"{SITE}/onnxruntime/capi/libonnxruntime.so.1"
    (owner,) = notices.covering(core, components)
    texts = [
        f"{SITE}/onnxruntime/{name}" for name in ("LICENSE", "ThirdPartyNotices.txt")
    ]
    members = {
        **_dist("onnxruntime", "1.31.1"),
        core: ELF,
        **dict.fromkeys(texts, b"MIT"),
    }
    name = "orchestrant-gpu-amd-0.0.1-linux-x86_64.tar.gz"
    built = notices.read_package(_tar(tmp_path / name, members))
    notice = notices.generate([built], components, supplied)
    assert f"- {owner.name} | MIT | linux-x86_64-amd" in notice
    assert f"linux-x86_64-amd: {'; '.join(texts)}" in notice
