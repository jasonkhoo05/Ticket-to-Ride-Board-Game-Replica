"""Final scoring service."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game.models.board import Board
    from game.models.player import Player
    from game.models.city import City
    from game.models.route import Route


class ScoreCalculator:
    """Calculate final scoring values and determine the game winner."""

    def calculate_destination_ticket_score(self, player: "Player", board: "Board") -> int:
        """Calculate a player's destination ticket score.

        Args:
            player (Player): The player whose destination tickets are scored.
            board (Board): The game board used to check city connections.

        Returns:
            int: The total destination ticket score for the player.
        """
        total = 0

        for ticket in player.destination_tickets:
            if board.are_cities_connected(player, ticket.from_city, ticket.to_city):
                total += ticket.points
            else:
                total -= ticket.points

        return total

    def calculate_longest_path_bonus(self, players: list["Player"], board: "Board") -> list["Player"]:
        """Find the players who qualify for the longest path bonus.

        Args:
            players (list[Player]): The players to compare.
            board (Board): The game board containing claimed routes.

        Returns:
            list[Player]: The players tied for the longest path.
        """
        if not players:
            return []

        player_lengths: list[tuple["Player", int]] = []

        for player in players:
            length = self._get_longest_path_length_for_player(player, board)
            player_lengths.append((player, length))

        max_length = max(length for _, length in player_lengths)

        return [
            player
            for player, length in player_lengths
            if length == max_length
        ]

    def _get_longest_path_length_for_player(self, player: "Player", board: "Board") -> int:
        """Get the longest path length for a player.

        Args:
            player (Player): The player whose claimed routes are checked.
            board (Board): The game board containing claimed routes.

        Returns:
            int: The length of the player's longest continuous path.
        """
        claimed_routes = board.get_routes_claimed_by(player)

        if not claimed_routes:
            return 0

        longest = 0

        for route in claimed_routes:
            longest = max(
                longest,
                self._dfs_longest_path(route.city_a, claimed_routes, set()),
                self._dfs_longest_path(route.city_b, claimed_routes, set()),
            )

        return longest

    def _dfs_longest_path(
        self,
        current_city: "City",
        claimed_routes: list["Route"],
        used_route_ids: set[int],
    ) -> int:
        """Search claimed routes for the longest path from a city.

        Args:
            current_city (City): The city currently being searched from.
            claimed_routes (list[Route]): The routes claimed by the player.
            used_route_ids (set[int]): The route object IDs already used in the
                current path.

        Returns:
            int: The longest path length from the current city.
        """
        longest = 0

        for route in claimed_routes:
            route_id = id(route)

            if route_id in used_route_ids:
                continue

            if route.city_a == current_city:
                next_city = route.city_b
            elif route.city_b == current_city:
                next_city = route.city_a
            else:
                continue

            new_used_route_ids = set(used_route_ids)
            new_used_route_ids.add(route_id)

            path_length = route.length + self._dfs_longest_path(
                next_city,
                claimed_routes,
                new_used_route_ids,
            )

            longest = max(longest, path_length)

        return longest

    def calculate_final_score(self, player: "Player", board: "Board") -> int:
        """Calculate a player's final score.

        Args:
            player (Player): The player whose final score is calculated.
            board (Board): The game board used for destination ticket scoring.

        Returns:
            int: The player's final score.
        """
        route_score = player.scoring_marker.score
        destination_ticket_score = self.calculate_destination_ticket_score(player, board)
        return route_score + destination_ticket_score

    def determine_winner(self, players: list["Player"]) -> "Player":
        """Determine the winning player.

        Args:
            players (list[Player]): The players to compare.

        Returns:
            Player: The winning player.
        """
        highest_score = max(player.scoring_marker.score for player in players)
        tied_players = [
            player for player in players
            if player.scoring_marker.score == highest_score
        ]

        if len(tied_players) == 1:
            return tied_players[0]

        return self.apply_tie_break_rules(tied_players)

    def apply_tie_break_rules(self, tied_players: list["Player"]) -> "Player":
        """Apply tie-break rules to choose a winner.

        Args:
            tied_players (list[Player]): The players tied on score.

        Returns:
            Player: The player selected by the tie-break rules.
        """
        return tied_players[0]
        # TODO: compare completed destination tickets
        # TODO: compare longest path bonus
