"""Locomotive card model."""

from __future__ import annotations

from dataclasses import dataclass, field

from game.cards.train_car_card import TrainCarCard
from game.enums import Colour


@dataclass(slots=True)
class LocomotiveCard(TrainCarCard):
    colour: Colour = field(default=Colour.LOCOMOTIVE, init=False)

    def matches(self, colour: Colour) -> bool:
        return True
