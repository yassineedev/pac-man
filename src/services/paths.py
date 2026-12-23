"""Find files both in the source tree and in the packaged game."""

import os
import sys
from pathlib import Path

APP_NAME = "pac-man"


def is_packaged() -> bool:
    """Return True when running from a PyInstaller build."""
    return bool(getattr(sys, "frozen", False))


def default_config_path() -> str:
    """Return the config file shipped next to the packaged executable."""
    return str(Path(sys.executable).resolve().parent / "config.json")


def user_data_dir() -> Path:
    """Return the per-user folder where the packaged game can write."""
    if sys.platform == "win32":
        base = os.environ.get("APPDATA")
        fallback = Path.home() / "AppData" / "Roaming"
    elif sys.platform == "darwin":
        base = None
        fallback = Path.home() / "Library" / "Application Support"
    else:
        base = os.environ.get("XDG_DATA_HOME")
        fallback = Path.home() / ".local" / "share"
    return (Path(base) if base else fallback) / APP_NAME


def resolve_highscore_path(filename: str) -> str:
    """Return where highscores are stored.

    From source, the configured path is used unchanged. In the packaged
    game, a relative path is placed in the user's data folder, so scores
    survive game updates and do not depend on the launch folder.
    """
    if not is_packaged() or Path(filename).is_absolute():
        return filename
    return str(user_data_dir() / filename)
