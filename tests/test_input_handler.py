"""Tests for keyboard direction input."""

from src.shared.game_data import Direction
from src.views.input_handler import InputHandler


def test_arrow_keys_and_wasd() -> None:
    """Arrow names and WASD letters should give the same directions."""
    handler = InputHandler()

    assert handler.get_direction("up") == Direction.UP
    assert handler.get_direction("w") == Direction.UP
    assert handler.get_direction("down") == Direction.DOWN
    assert handler.get_direction("s") == Direction.DOWN
    assert handler.get_direction("left") == Direction.LEFT
    assert handler.get_direction("a") == Direction.LEFT
    assert handler.get_direction("right") == Direction.RIGHT
    assert handler.get_direction("d") == Direction.RIGHT
    assert handler.get_direction("space") is None
