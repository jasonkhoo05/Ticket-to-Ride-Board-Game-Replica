"""Base card type."""

from __future__ import annotations

from dataclasses import dataclass

from game.enums import CardColour


@dataclass(slots=True)
class Card:
    def matches(self, colour: CardColour) -> bool:
        raise NotImplementedError("Card matching logic is not implemented yet.")
