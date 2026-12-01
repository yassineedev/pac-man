"""Read keys from the player."""

from src.shared.game_data import Direction


class InputHandler:
    """Turn keyboard keys into game commands."""

    def get_direction(self, key: str) -> Direction | None:
        """Get a direction from a key."""
        directions = {
            "up": Direction.UP,
            "w": Direction.UP,
            "down": Direction.DOWN,
            "s": Direction.DOWN,
            "left": Direction.LEFT,
            "a": Direction.LEFT,
            "right": Direction.RIGHT,
            "d": Direction.RIGHT,
        }
        return directions.get(key.lower())
