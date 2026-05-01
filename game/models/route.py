"""Route model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from game.enums import Colour

if TYPE_CHECKING:
    from game.models.city import City
    from game.models.player import Player
    from game.models.route import Route


@dataclass(slots=True)
class Route:
    """Represent a route between two cities on the board.

    Attributes:
        length (int): The number of train pieces required to claim the route.
        colour_requirement (Colour): The train car card colour required to
            claim the route.
        city_a (City): One city connected by the route.
        city_b (City): The other city connected by the route.
        claimed_by (Player | None): The player who has claimed the route, if
            any.
        parallel_route (Route | None): The matching parallel route, if one
            exists.
    """
    length: int
    colour_requirement: Colour
    city_a: "City"
    city_b: "City"
    claimed_by: "Player | None" = None
    parallel_route: "Route | None" = None

    def is_available(self) -> bool:
        """Check whether the route is available to be claimed.

        Returns:
            bool: True if no player has claimed the route, otherwise False.
        """
        return self.claimed_by is None

    def accepts_colour(self, chosen_colour: Colour) -> bool:
        """Check whether the route accepts a chosen train car card colour.

        Args:
            chosen_colour (Colour): The colour selected to claim the route.

        Returns:
            bool: True if the route accepts the chosen colour, otherwise False.
        """
        if self.colour_requirement == Colour.GRAY:
            return True
        return self.colour_requirement.name == chosen_colour.name

    def claim_by(self, player: "Player") -> None:
        """Claim the route for a player.

        Args:
            player (Player): The player claiming the route.

        Returns:
            None.
        """
        self.claimed_by = player
