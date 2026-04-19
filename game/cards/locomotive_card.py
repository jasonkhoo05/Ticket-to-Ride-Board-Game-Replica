"""Locomotive card model."""

from __future__ import annotations

from dataclasses import dataclass, field

from game.cards.train_car_card import TrainCarCard
from game.enums import CardColour


@dataclass(slots=True)
class LocomotiveCard(TrainCarCard):
    colour: CardColour = field(default=CardColour.LOCOMOTIVE, init=False)

    def matches(self, colour: CardColour) -> bool:
        return True
