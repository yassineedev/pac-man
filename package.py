"""Build the itch.io package, and optionally upload it with butler.

Usage:
    python3 package.py
    python3 package.py --publish <itch-user>/<game>
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAME = "pac-man"
GAME_DIR = ROOT / "dist" / NAME


def platform_name() -> str:
    """Return the itch.io channel name for this system."""
    if sys.platform == "win32":
        return "windows"
    if sys.platform == "darwin":
        return "osx"
    return "linux"


def build() -> Path:
    """Build the game folder and return the path of its zip archive."""
    subprocess.run(
        [
            sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
            str(ROOT / f"{NAME}.spec"),
        ],
        cwd=ROOT,
        check=True,
    )

    # Files the player can read and edit, next to the executable.
    shutil.copy(ROOT / "config.json", GAME_DIR / "config.json")
    shutil.copy(ROOT / "HOW_TO_PLAY.txt", GAME_DIR / "HOW_TO_PLAY.txt")

    # Tells the itch.io app which file to launch.
    executable = f"{NAME}.exe" if sys.platform == "win32" else NAME
    (GAME_DIR / ".itch.toml").write_text(
        f'[[actions]]\nname = "play"\npath = "{executable}"\n',
        encoding="utf-8",
    )

    archive = shutil.make_archive(
        str(ROOT / "dist" / f"{NAME}-{platform_name()}"),
        "zip",
        root_dir=GAME_DIR,
    )
    return Path(archive)


def publish(target: str) -> None:
    """Upload the game folder to the itch.io project with butler."""
    if shutil.which("butler") is None:
        raise OSError("butler is not installed or not in your PATH.")
    subprocess.run(
        ["butler", "push", str(GAME_DIR), f"{target}:{platform_name()}"],
        check=True,
    )


def main() -> int:
    """Run the build, then the upload when asked."""
    parser = argparse.ArgumentParser(description="Package Pac-Man.")
    parser.add_argument("--publish", metavar="USER/GAME")
    args = parser.parse_args()

    if args.publish is not None and "/" not in args.publish:
        print("Error: the target must look like user/game.", file=sys.stderr)
        return 1

    try:
        archive = build()
        print(f"Package ready: {archive}")
        if args.publish is not None:
            publish(args.publish)
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"Packaging failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
