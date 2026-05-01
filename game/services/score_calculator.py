"""Final scoring service."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game.models.board import Board
    from game.models.player import Player
    from game.models.city import City
    from game.models.route import Route


class ScoreCalculator:
    """
    Calculates final scoring values for players.

    This service handles destination ticket scoring, longest path bonus
    calculations, final score totals, and winner selection. It uses the board's
    connectivity helpers to decide whether destination tickets are completed.
    """

    def calculate_destination_ticket_score(self, player: "Player", board: "Board") -> int:
        """
        Calculate the player's destination ticket score.

        Completed destination tickets add their point value, while uncompleted
        tickets subtract their point value from the player's final score.

        Args:
            player (Player): The player whose tickets are being scored.
            board (Board): The board used to check city connectivity.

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
        """
        Determine which players receive the longest path bonus.

        This method calculates each player's longest continuous claimed route
        path and returns every player tied for the longest length.

        Args:
            players (list[Player]): The players being compared.
            board (Board): The board containing all claimed routes.

        Returns:
            list[Player]: The players tied for the longest path. If no players
            are provided, an empty list is returned.
        """
        if not players:
            return []

        player_lengths: list[tuple["Player", int]] = []

        for player in players:
            length = self._get_longest_path_length_for_player(player, board)
            player_lengths.append((player, length))

        max_length = max(length for _, length in player_lengths)

        if max_length == 0:
            return []

        return [
            player
            for player, length in player_lengths
            if length == max_length
        ]

    def _get_longest_path_length_for_player(self, player: "Player", board: "Board") -> int:
        """
        Calculate the longest claimed route path for one player.

        The search starts from both ends of each claimed route and keeps the
        largest route-length total found.

        Args:
            player (Player): The player whose claimed routes are searched.
            board (Board): The board containing all routes.

        Returns:
            int: The longest path length for the player, or 0 if the player has
            no claimed routes.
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
        """
        Search for the longest unused-route path from the current city.

        This depth-first search treats each route as usable once in a path. It
        can revisit cities, but it does not reuse the same route.

        Args:
            current_city (City): The city where the current search starts.
            claimed_routes (list[Route]): The claimed routes available to the
            player.
            used_route_ids (set[int]): Route identities already used in the
            current path.

        Returns:
            int: The longest additional path length from the current city.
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
        """
        Calculate a player's final score before bonuses already applied.

        This combines the player's current route score with their destination
        ticket score.

        Args:
            player (Player): The player being scored.
            board (Board): The board used to check destination ticket
            completion.

        Returns:
            int: The player's route score plus destination ticket score.
        """
        route_score = player.scoring_marker.score
        destination_ticket_score = self.calculate_destination_ticket_score(player, board)
        return route_score + destination_ticket_score

    def determine_winner(self, players: list["Player"], board: "Board") -> "Player":
        """
        Determine the winner from the list of players.

        The player with the highest current score wins. If more than one player
        has the same highest score, the official tie-break rules are applied.

        Args:
            players (list[Player]): The players being compared.
            board (Board): The board used to check completed destination tickets
            and longest path results.

        Returns:
            Player: The winning player.

        Raises:
            ValueError: If no players are provided.
        """
        if not players:
            raise ValueError("Cannot determine winner without players.")

        highest_score = max(player.scoring_marker.score for player in players)

        tied_players = [
            player
            for player in players
            if player.scoring_marker.score == highest_score
        ]

        if len(tied_players) == 1:
            return tied_players[0]

        return self.apply_tie_break_rules(tied_players, board, players)

    def apply_tie_break_rules(
        self,
        tied_players: list["Player"],
        board: "Board",
        all_players: list["Player"],
    ) -> "Player":
        """
        Apply tie-break rules to players with the same highest score.

        The first tie-break compares how many destination tickets each tied
        player completed. If players are still tied, the method checks whether
        any of them received the longest continuous path bonus. If the official
        tie-break rules still cannot separate the players, the first remaining
        tied player is returned as a deterministic fallback.

        Args:
            tied_players (list[Player]): The players still tied after score comparison.
            board (Board): The board used to check completed destination tickets.
            all_players (list[Player]): All players in the game, used to calculate
            the longest path bonus winners.

        Returns:
            Player: The player selected as the winner after applying tie-break rules.
        """
        # Tie-break 1: completed destination tickets
        highest_completed_ticket_count = max(
            self._count_completed_destination_tickets(player, board)
            for player in tied_players
        )

        ticket_tied_players = [
            player
            for player in tied_players
            if self._count_completed_destination_tickets(player, board)
            == highest_completed_ticket_count
        ]

        if len(ticket_tied_players) == 1:
            return ticket_tied_players[0]

        # Tie-break 2: longest continuous path bonus
        longest_path_bonus_players = self.calculate_longest_path_bonus(all_players, board)

        longest_path_tied_players = [
            player
            for player in ticket_tied_players
            if player in longest_path_bonus_players
        ]

        if len(longest_path_tied_players) == 1:
            return longest_path_tied_players[0]

        if longest_path_tied_players:
            return longest_path_tied_players[0]

        # If the official tie-break rules still cannot separate players,
        # return the first player as a deterministic fallback.
        return ticket_tied_players[0]
    

    def _count_completed_destination_tickets(
    self,
    player: "Player",
    board: "Board",
    ) -> int:
        """
        Count how many destination tickets a player has completed.

        A destination ticket is completed when the ticket's two cities are
        connected through the player's claimed routes.

        Args:
            player (Player): The player whose tickets are being checked.
            board (Board): The board used to check city connectivity.

        Returns:
            int: The number of completed destination tickets.
        """
        completed_count = 0

        for ticket in player.destination_tickets:
            if board.are_cities_connected(player, ticket.from_city, ticket.to_city):
                completed_count += 1

        return completed_count