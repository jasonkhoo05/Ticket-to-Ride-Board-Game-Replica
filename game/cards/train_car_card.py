"""Train car card model."""

from __future__ import annotations

from dataclasses import dataclass

from game.cards.card import Card
from game.enums import Colour


@dataclass(slots=True)
class TrainCarCard(Card):
    colour: Colour

    def matches(self, colour: Colour) -> bool:
        return self.colour == colour
