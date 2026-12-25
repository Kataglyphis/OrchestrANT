"""The two uploads of the Windows GPU lane: the packages as the candidate, and FFmpeg's sources for the release."""

from __future__ import annotations

import glob
import hashlib
import json
import os
import re
import shutil

# Only the hub's own scripts, on files made here.
import subprocess  # nosec B404
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml


pytestmark = pytest.mark.source_tree

ROOT = Path(__file__).resolve().parents[2]
HUB = ROOT / "third_party/ANTfrastructure"
PACKAGES = {
    f"orchestrant-directml-amd-1.0-windows-x64{kind}"
    for kind in (".zip", ".msi", ".msix", "-test-signing.cer")
}
SOURCES = {"ffmpeg-9.tar.xz", "ffmpeg-sources.json"}


def job(workflow: str, name: str) -> dict[str, Any]:
    """One job of a workflow of this repository."""
    text = (ROOT / ".github/workflows" / workflow).read_text(encoding="utf-8")
    return yaml.safe_load(text)["jobs"][name]


def given(action: str, built: Path) -> dict[str, str]:
    """What the licence job gives to its one step with this action, for the folder that it downloaded."""
    steps = job("windows-directml.yml", "licences")["steps"]
    (step,) = [step for step in steps if f"/{action}@" in step.get("uses", "")]
    folder = "${{ runner.temp }}/orchestrant-directml"
    return {
        key: re.sub(r"\$\{\{.*?\}\}", "1", str(text).replace(folder, built.as_posix()))
        for key, text in step["with"].items()
    }


def run(command: list[str], **env: str) -> subprocess.CompletedProcess[str]:
    """One script of the hub, with a few more settings."""
    return subprocess.run(  # nosec B603  # noqa: S603
        command,
        env={**os.environ, **env},
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.fixture
def built(tmp_path: Path) -> Path:
    """The folder as the hub's packager leaves it: four packages, and FFmpeg's sources in a folder beside them."""
    folder = tmp_path / "orchestrant-directml"
    offer = folder / "source-offer"
    offer.mkdir(parents=True)
    for name in PACKAGES:
        (folder / name).write_text(name, encoding="utf-8")
    source = {
        "file": "share/sources/ffmpeg/ffmpeg-9.tar.xz",
        "sha256": hashlib.sha256(b"source").hexdigest(),
    }
    (offer / "ffmpeg-9.tar.xz").write_bytes(b"source")
    (offer / "ffmpeg-sources.json").write_text(
        json.dumps({"sources": [source]}), encoding="utf-8"
    )
    return folder


def test_the_packages_alone_become_the_candidate(built: Path, tmp_path: Path) -> None:
    """The hub takes files only: a folder among them ends every GPU build at its upload."""
    stage = tmp_path / "stage"
    facts = {"platform": "windows", "vendor": "amd", "arch": "x64"}
    upload = given("upload-gpu-candidate", built)
    done = run(
        [
            sys.executable,
            "-I",
            str(HUB / "shared/python/gpu_candidate.py"),
            "stage",
            f"--directory={stage}",
            f"--packages={upload['packages']}",
            "--layout=zip-installers",
            *(f"--{key}={fact}" for key, fact in facts.items()),
        ],
        GITHUB_REPOSITORY="owner/repo",
        GITHUB_SHA="a" * 40,
        GITHUB_RUN_ID="1",
        GITHUB_RUN_ATTEMPT="1",
    )
    assert done.returncode == 0, done.stderr
    assert {path.name for path in stage.iterdir()} == PACKAGES


@pytest.mark.skipif(sys.platform == "win32", reason="a release collects on Linux")
def test_a_release_gets_ffmpegs_sources_from_the_gpu_build(
    built: Path, tmp_path: Path
) -> None:
    """The licence of FFmpeg wants its exact sources beside the packages, and a GPU image may have another FFmpeg."""
    upload = given("upload-artifact", built)
    # The action keeps the folders below the last one without a wildcard, so a path without one loses its own name.
    head, wildcard, _ = upload["path"].partition("*")
    top = Path(head).parent if wildcard else Path(head)
    artifacts = tmp_path / "artifacts"
    for found in glob.glob(upload["path"]):  # noqa: PTH207
        shutil.copytree(
            found, artifacts / upload["name"] / Path(found).relative_to(top)
        )
    options = tmp_path / "collect.options"
    options.write_text(
        job("release.yml", "release")["with"]["collect"], encoding="utf-8"
    )
    release = tmp_path / "release"
    done = run(
        [
            shutil.which("bash") or "bash",
            (HUB / "linux/scripts/06-packaging/collect-release-assets.sh").as_posix(),
            "--options",
            options.as_posix(),
            artifacts.as_posix(),
            release.as_posix(),
        ]
    )
    assert done.returncode == 0, done.stderr
    assert {path.name for path in release.iterdir()} == SOURCES
