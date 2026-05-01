"""Longest path bonus card model used during final scoring."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game.models.player import Player


@dataclass(slots=True)
class LongestPathBonusCard:
    """
    Represents the longest continuous path bonus card.

    This bonus is awarded during final scoring to the player or players who have
    the longest continuous path of claimed routes. If multiple players tie for
    the longest path, all tied players should receive the bonus.
    """
    bonus_points: int = 10

    def award_to(self, players: list["Player"]) -> None:
        """
        Award the longest path bonus to one or more players.

        This method is intended to add the bonus points to every player who
        qualifies for the longest continuous path bonus. The method is not fully
        implemented yet and should be completed when final scoring logic is
        integrated.

        Args:
            players (list[Player]): The player or players receiving the bonus.

        Returns:
            None

        Raises:
            NotImplementedError: If the bonus awarding logic has not been
            implemented yet.
        """
        raise NotImplementedError("Longest path bonus logic is not implemented yet.")
