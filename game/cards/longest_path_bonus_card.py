"""Longest path bonus card model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game.models.player import Player


@dataclass(slots=True)
class LongestPathBonusCard:
    bonus_points: int = 10

    def award_to(self, players: list["Player"]) -> None:
        raise NotImplementedError("Longest path bonus logic is not implemented yet.")
