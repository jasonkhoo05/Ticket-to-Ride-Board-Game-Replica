"""Destination ticket card model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game.models.city import City


@dataclass(slots=True)
class DestinationTicketCard:
    from_city: "City"
    to_city: "City"
    points: int

    def get_point_value(self) -> int:
        return self.points
