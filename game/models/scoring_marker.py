"""Player score marker."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class ScoringMarker:
    score: int = 0

    def add_points(self, points: int) -> None:
        self.score += points
