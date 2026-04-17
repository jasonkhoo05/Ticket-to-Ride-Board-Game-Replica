"""Final scoring service."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game.models.board import Board
    from game.models.player import Player


class ScoreCalculator:
    def calculate_destination_ticket_score(self, player: "Player", board: "Board") -> int:
        raise NotImplementedError("Destination ticket scoring is not implemented yet.")

    def calculate_longest_path_bonus(self, players: list["Player"], board: "Board") -> list["Player"]:
        raise NotImplementedError("Longest path bonus calculation is not implemented yet.")

    def calculate_final_score(self, player: "Player", board: "Board") -> int:
        raise NotImplementedError("Final score calculation is not implemented yet.")

    def determine_winner(self, players: list["Player"]) -> "Player":
        raise NotImplementedError("Winner calculation is not implemented yet.")

    def apply_tie_break_rules(self, tied_players: list["Player"]) -> "Player":
        raise NotImplementedError("Tie-break rules are not implemented yet.")
