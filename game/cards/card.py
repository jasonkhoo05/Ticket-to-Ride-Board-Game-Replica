"""Base card type."""

from __future__ import annotations

from dataclasses import dataclass

from game.enums import Colour


@dataclass(slots=True)
class Card:
    def matches(self, colour: Colour) -> bool:
        raise NotImplementedError("Card matching logic is not implemented yet.")
