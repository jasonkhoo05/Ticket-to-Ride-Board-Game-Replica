"""Locomotive card model used as a wild card."""

from __future__ import annotations

from dataclasses import dataclass, field

from game.cards.train_car_card import TrainCarCard
from game.enums import Colour


@dataclass(slots=True)
class LocomotiveCard(TrainCarCard):
    """
    Represents a locomotive card in Ticket to Ride.

    A locomotive card is a special train car card that can be used as a wild
    card when claiming a route. Unlike normal train car cards, it can match any
    chosen route colour.
    """
    colour: Colour = field(default=Colour.LOCOMOTIVE, init=False)

    def matches(self, colour: Colour) -> bool:
        """
        Check whether this locomotive card matches the given colour.

        Since locomotive cards are wild cards, they can match any colour when
        used as part of a set of cards to claim a route.

        Args:
            colour (Colour): The colour being checked against this card.

        Returns:
            bool: Always True because locomotive cards match any colour.
        """
        return True
