"""Board model for storing cities and routes."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game.models.city import City
    from game.models.player import Player
    from game.models.route import Route


@dataclass(slots=True)
class Board:
    """
    Represents the game board in Ticket to Ride.

    The board stores all cities and routes used in the game. It also provides
    helper methods for checking which routes are claimed by a player and whether
    two cities are connected through that player's claimed routes.
    """
    cities: list["City"] = field(default_factory=list)
    routes: list["Route"] = field(default_factory=list)

    def get_routes_claimed_by(self, player: "Player") -> list["Route"]:
        """
        Return all routes claimed by the given player.

        This method filters the board's route list and returns only the routes
        whose claimed_by value matches the given player.

        Args:
            player (Player): The player whose claimed routes are being searched.

        Returns:
            list[Route]: The routes claimed by the player.
        """
        return [route for route in self.routes if route.claimed_by == player]
    

    def are_cities_connected(
        self,
        player: "Player",
        from_city: "City",
        to_city: "City",
    ) -> bool:
        """
        Check whether two cities are connected by a player's claimed routes.

        This method builds an adjacency map using only the routes claimed by the
        given player. It then searches through the player's route network to see
        whether there is a continuous path from the starting city to the target
        city. This is mainly used when checking whether a destination ticket has
        been completed during final scoring.

        Args:
            player (Player): The player whose claimed routes are checked.
            from_city (City): The starting city.
            to_city (City): The target city.

        Returns:
            bool: True if the player has connected the two cities, otherwise
            False.
        """
        if from_city == to_city:
            return True

        claimed_routes = self.get_routes_claimed_by(player)

        adjacency: dict[City, list[City]] = {}
        for route in claimed_routes:
            adjacency.setdefault(route.city_a, []).append(route.city_b)
            adjacency.setdefault(route.city_b, []).append(route.city_a)

        visited: set[City] = set()
        stack: list[City] = [from_city]

        while stack:
            current_city = stack.pop()

            if current_city == to_city:
                return True

            if current_city in visited:
                continue

            visited.add(current_city)

            for neighbour in adjacency.get(current_city, []):
                if neighbour not in visited:
                    stack.append(neighbour)

        return False