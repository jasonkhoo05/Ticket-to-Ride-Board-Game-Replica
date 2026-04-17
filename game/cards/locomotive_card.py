"""Locomotive card model."""

from __future__ import annotations

from dataclasses import dataclass, field

from game.cards.card import Card
from game.enums import CardColour


@dataclass(slots=True)
class LocomotiveCard(Card):
    colour: CardColour = field(default=CardColour.LOCOMOTIVE, init=False)

    def matches(self, colour: CardColour) -> bool:
        return True
