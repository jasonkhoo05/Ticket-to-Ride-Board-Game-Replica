"""Final scoring service."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game.models.board import Board
    from game.models.player import Player


class ScoreCalculator:
    def calculate_destination_ticket_score(self, player: "Player", board: "Board") -> int:
        total = 0

        for ticket in player.destination_tickets:
            if board.are_cities_connected(player, ticket.from_city, ticket.to_city):
                total += ticket.points
            else:
                total -= ticket.points

        return total

    def calculate_longest_path_bonus(self, players: list["Player"], board: "Board") -> list["Player"]:
        raise NotImplementedError("Longest path bonus calculation is not implemented yet.")

    def calculate_final_score(self, player: "Player", board: "Board") -> int:
        route_score = player.scoring_marker.score
        destination_ticket_score = self.calculate_destination_ticket_score(player, board)
        return route_score + destination_ticket_score

    def determine_winner(self, players: list["Player"]) -> "Player":
        highest_score = max(player.scoring_marker.score for player in players)
        tied_players = [
            player for player in players
            if player.scoring_marker.score == highest_score
        ]

        if len(tied_players) == 1:
            return tied_players[0]

        return self.apply_tie_break_rules(tied_players)

    def apply_tie_break_rules(self, tied_players: list["Player"]) -> "Player":
        return tied_players[0]
        #TODO: compare completed destination tickets
        #TODO: compare longest path bonus
