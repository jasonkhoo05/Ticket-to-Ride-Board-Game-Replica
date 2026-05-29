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

    Attributes:
        bonus_points (int): The number of points awarded to each bonus winner.
    """
    bonus_points: int = 10

    def award_to(self, players: list["Player"]) -> None:
        """
        Award the longest path bonus to one or more players.

        Each player in the provided list receives the bonus points stored in this
        card. This supports the Ticket to Ride rule where all players tied for
        the longest continuous path receive the bonus.

        Args:
            players (list[Player]): The player or players receiving the bonus.

        Returns:
            None
        """
        for player in players:
            player.scoring_marker.add_points(self.bonus_points)
