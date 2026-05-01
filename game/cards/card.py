"""Base card type."""

from __future__ import annotations

from dataclasses import dataclass

from game.enums import Colour


@dataclass(slots=True)
class Card:
    """
    Represents the base type for all game cards.

    This class defines the common interface that card subclasses should follow.
    Specific card types, such as train car cards and locomotive cards, should
    implement their own matching logic.
    """
    def matches(self, colour: Colour) -> bool:
        """
        Check whether this card matches a given colour.

        This method is intended to be overridden by subclasses because different
        card types have different matching rules. For example, a normal train car
        card only matches its own colour, while a locomotive card may match any
        colour.

        Args:
            colour (Colour): The colour being checked against this card.

        Returns:
            bool: True if the card matches the given colour, otherwise False.

        Raises:
            NotImplementedError: If the subclass has not implemented this method.
        """
        raise NotImplementedError("Card matching logic is not implemented yet.")
