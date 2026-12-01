"""Tests for persistent highscores."""

import json

import pytest

from src.services.highscore import HighScoreService
from src.shared.errors import BackendError


def test_highscores_are_sorted_and_limited(tmp_path) -> None:
    """Only the ten best valid scores should remain."""
    path = tmp_path / "scores.json"
    service = HighScoreService(str(path))

    for number in range(12):
        service.save_score(f"P{number}", number)

    scores = service.load_scores()

    assert len(scores) == 10
    assert scores[0].score == 11
    assert scores[-1].score == 2


def test_invalid_saved_rows_are_ignored(tmp_path) -> None:
    """Broken rows should not stop valid scores from loading."""
    path = tmp_path / "scores.json"
    path.write_text(
        json.dumps([
            {"name": "Good", "score": 20},
            {"name": "Bad!", "score": 30},
            {"name": "Wrong", "score": -1},
        ]),
        encoding="utf-8",
    )

    scores = HighScoreService(str(path)).load_scores()

    assert [(score.name, score.score) for score in scores] == [("Good", 20)]


def test_file_changes_during_game_are_not_loaded(tmp_path) -> None:
    """The running game should use its loaded scores."""
    path = tmp_path / "scores.json"
    service = HighScoreService(str(path))
    service.save_score("First", 20)
    path.write_text(
        json.dumps([{"name": "Changed", "score": 9999}]),
        encoding="utf-8",
    )

    service.save_score("Second", 30)
    scores = json.loads(path.read_text(encoding="utf-8"))

    assert [(score["name"], score["score"]) for score in scores] == [
        ("Second", 30),
        ("First", 20),
    ]


@pytest.mark.parametrize("name", ["", "TooLongName", "Bad!"])
def test_invalid_name_raises_error(tmp_path, name: str) -> None:
    """Names outside the rules should be rejected."""
    service = HighScoreService(str(tmp_path / "scores.json"))

    with pytest.raises(BackendError):
        service.save_score(name, 10)
