"""Player score marker."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class ScoringMarker:
    """Represent a player's scoring marker.

    Attributes:
        score (int): The player's current score.
    """
    score: int = 0

    def add_points(self, points: int) -> None:
        """Add points to the scoring marker.

        Args:
            points (int): The number of points to add.

        Returns:
            None.
        """
        self.score += points
