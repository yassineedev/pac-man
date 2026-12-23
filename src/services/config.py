"""Load and validate the game configuration."""

import json
import logging
from dataclasses import dataclass
from typing import Any

from src.shared.errors import BackendError

DEFAULT_HIGHSCORE_FILE = "data/highscores.json"
MIN_LEVELS = 10


@dataclass(frozen=True)
class LevelConfig:
    """Settings for one level."""

    width: int
    height: int
    seed: int
    level_max_time: int


@dataclass(frozen=True)
class GameConfig:
    """All settings used by the game engine."""

    highscore_filename: str
    levels: tuple[LevelConfig, ...]
    lives: int
    pacgum: int
    points_per_pacgum: int
    points_per_super_pacgum: int
    points_per_ghost: int


class ConfigService:
    """Read comments, parse JSON, and validate game settings.

    A missing or invalid value never stops the game: it is replaced by a
    safe default or clamped to its limits, and a warning is logged.
    Only a file that cannot be read or parsed raises an error.
    """

    def _warn(self, message: str) -> None:
        """Log one configuration problem."""
        logging.warning("Config warning: %s", message)

    def _read_file(self, file_path: str) -> str:
        """Return the configuration file contents."""
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                return file.read()
        except (OSError, ValueError):
            raise BackendError(
                "I could not read the config file."
            ) from None

    def _strip_comments(self, data: str) -> str:
        """Remove full-line comments before reading JSON."""
        lines = []
        for line in data.splitlines():
            stripped_line = line.lstrip()
            if stripped_line.startswith("#"):
                lines.append("")
            elif stripped_line.startswith("//"):
                lines.append("")
            else:
                lines.append(line)
        return "\n".join(lines)

    def _read_integer(
        self,
        values: dict[str, Any],
        name: str,
        default: int,
        minimum: int,
        maximum: int,
        where: str = "",
    ) -> int:
        """Read one integer, using the default or a limit if needed."""
        label = f"{where}'{name}'"
        if name not in values:
            self._warn(f"{label} is missing, using {default}.")
            return default
        value: object = values[name]
        if isinstance(value, bool) or not isinstance(value, int):
            self._warn(f"{label} must be an integer, using {default}.")
            return default
        if value < minimum:
            self._warn(f"{label} is too small, using {minimum}.")
            return minimum
        if value > maximum:
            self._warn(f"{label} is too large, using {maximum}.")
            return maximum
        return value

    def _parse_level(self, values: object, number: int) -> LevelConfig:
        """Parse one level, using defaults for anything unusable."""
        where = f"level {number}: "
        if not isinstance(values, dict):
            self._warn(f"{where}not an object, using a default level.")
            return self._default_level(number)
        return LevelConfig(
            width=self._read_integer(values, "width", 15, 7, 25, where),
            height=self._read_integer(values, "height", 15, 7, 25, where),
            seed=self._read_integer(
                values, "seed", number, 1, 2**31 - 1, where
            ),
            level_max_time=self._read_integer(
                values, "level_max_time", 90, 1, 3600, where
            ),
        )

    def _default_level(self, number: int) -> LevelConfig:
        """Return the default settings for one level."""
        return LevelConfig(
            width=15, height=15, seed=number, level_max_time=90
        )

    def _parse_levels(
        self,
        parsed: dict[str, Any],
    ) -> tuple[LevelConfig, ...]:
        """Read the level list and complete it to the minimum count."""
        # ``levels`` is the documented key. ``level`` is also accepted
        # because the subject describes a level array in the singular.
        data = parsed.get("levels", parsed.get("level"))
        if not isinstance(data, list):
            self._warn("'levels' is missing or is not a list.")
            data = []

        levels = [
            self._parse_level(item, number)
            for number, item in enumerate(data, start=1)
        ]

        if len(levels) < MIN_LEVELS:
            self._warn(
                f"only {len(levels)} level(s), "
                f"adding default levels up to {MIN_LEVELS}."
            )
            for number in range(len(levels) + 1, MIN_LEVELS + 1):
                levels.append(self._default_level(number))

        return tuple(levels)

    def _read_highscore_filename(self, parsed: dict[str, Any]) -> str:
        """Return the highscore file name or its default."""
        name = parsed.get("highscore_filename")
        if isinstance(name, str) and name.strip() and "\0" not in name:
            return name
        self._warn(
            "'highscore_filename' is missing or invalid, "
            f"using {DEFAULT_HIGHSCORE_FILE}."
        )
        return DEFAULT_HIGHSCORE_FILE

    def load_config(self, file_path: str) -> GameConfig:
        """Parse a file and return validated game settings."""
        data = self._strip_comments(self._read_file(file_path))
        try:
            parsed = json.loads(data)
        except (ValueError, RecursionError):
            raise BackendError("The config file has invalid JSON.") from None
        if not isinstance(parsed, dict):
            self._warn("the file is not a JSON object, using defaults.")
            parsed = {}

        return GameConfig(
            highscore_filename=self._read_highscore_filename(parsed),
            levels=self._parse_levels(parsed),
            lives=self._read_integer(parsed, "lives", 3, 1, 99),
            pacgum=self._read_integer(parsed, "pacgum", 42, 0, 10_000),
            points_per_pacgum=self._read_integer(
                parsed, "points_per_pacgum", 10, 0, 1_000_000
            ),
            points_per_super_pacgum=self._read_integer(
                parsed, "points_per_super_pacgum", 50, 0, 1_000_000
            ),
            points_per_ghost=self._read_integer(
                parsed, "points_per_ghost", 200, 0, 1_000_000
            ),
        )
