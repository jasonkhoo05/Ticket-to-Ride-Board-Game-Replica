"""Route model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from game.enums import CardColour, CardColourOrGray

if TYPE_CHECKING:
    from game.models.city import City
    from game.models.player import Player
    from game.models.route import Route


@dataclass(slots=True)
class Route:
    length: int
    colour_requirement: CardColourOrGray
    city_a: "City"
    city_b: "City"
    claimed_by: "Player | None" = None
    parallel_route: "Route | None" = None

    def is_available(self) -> bool:
        return self.claimed_by is None

    def accepts_colour(self, chosen_colour: CardColour) -> bool:
        if self.colour_requirement == CardColourOrGray.GRAY:
            return True
        return self.colour_requirement.name == chosen_colour.name

    def claim_by(self, player: "Player") -> None:
        self.claimed_by = player
