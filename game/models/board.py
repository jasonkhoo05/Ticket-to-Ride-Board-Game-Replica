"""Board model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game.models.city import City
    from game.models.player import Player
    from game.models.route import Route


@dataclass(slots=True)
class Board:
    cities: list["City"] = field(default_factory=list)
    routes: list["Route"] = field(default_factory=list)

    def get_routes_claimed_by(self, player: "Player") -> list["Route"]:
        return [route for route in self.routes if route.claimed_by == player]
    

    def are_cities_connected(
        self,
        player: "Player",
        from_city: "City",
        to_city: "City",
    ) -> bool:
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