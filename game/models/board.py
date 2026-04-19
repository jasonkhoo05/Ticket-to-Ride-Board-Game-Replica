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
