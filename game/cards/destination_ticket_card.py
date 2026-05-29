"""Destination ticket card model used for end-game scoring."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game.models.city import City


@dataclass(slots=True)
class DestinationTicketCard:
    """
    Represents a destination ticket card in Ticket to Ride.

    A destination ticket stores two cities that a player needs to connect using
    their claimed routes. At the end of the game, the player gains the listed
    points if the cities are connected, or loses the same number of points if
    they are not connected.

    Attributes:
        from_city (City): The origin city for the ticket.
        to_city (City): The destination city for the ticket.
        points (int): The point value gained or lost during final scoring.
    """
    from_city: "City"
    to_city: "City"
    points: int

    def get_point_value(self) -> int:
        """
        Return the point value of this destination ticket.

        The returned value is used during final scoring to either add points for
        a completed ticket or subtract points for an incomplete ticket.

        Returns:
            int: The number of points associated with this destination ticket.
        """
        return self.points
