"""Train car card model used when claiming routes."""

from __future__ import annotations

from dataclasses import dataclass

from game.cards.card import Card
from game.enums import Colour


@dataclass(slots=True)
class TrainCarCard(Card):
    """
    Represents a standard train car card.

    Train car cards are collected by players and used in matching colour sets
    to claim routes. A normal train car card only matches the colour stored in
    the card itself.
    """
    colour: Colour

    def matches(self, colour: Colour) -> bool:
        """
        Check whether this train car card matches the given colour.

        Args:
            colour (Colour): The colour being checked against this card.

        Returns:
            bool: True if this card has the same colour, otherwise False.
        """
        return self.colour == colour
