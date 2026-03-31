"""Tests for BlackBird settings. Personal, educational, and legitimate research use only."""

from blackbird.core.config import Settings


def test_default_depth_in_range() -> None:
    settings = Settings()
    assert 1 <= settings.default_depth <= 5
