"""Train car card model."""

from __future__ import annotations

from dataclasses import dataclass

from game.cards.card import Card
from game.enums import CardColour


@dataclass(slots=True)
class TrainCarCard(Card):
    colour: CardColour

    def matches(self, colour: CardColour) -> bool:
        return self.colour == colour
