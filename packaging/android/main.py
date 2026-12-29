"""Starts OrchestrANT's window in the Android app."""

import os
from pathlib import Path

import flet


# Read before orchestrant looks for its model, its texts and a place to keep what it downloads.
os.environ["ORCHESTRANT_DATA_DIR"] = str(Path(__file__).parent / "data")
os.environ["XDG_DATA_HOME"] = os.environ["FLET_APP_STORAGE_DATA"]

from orchestrant.phone import main


flet.run(main)
