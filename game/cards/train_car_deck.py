"""Train car deck model."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from game.cards.locomotive_card import LocomotiveCard
from game.cards.train_car_card import TrainCarCard
from game.enums import CardColour


@dataclass(slots=True)
class TrainCarDeck:
    draw_pile: list[TrainCarCard] = field(default_factory=list)
    face_up_cards: list[TrainCarCard] = field(default_factory=list)
    discard_pile: list[TrainCarCard] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.draw_pile:
            self.draw_pile = self._create_standard_deck()
            self.shuffle()

    def _create_standard_deck(self) -> list[TrainCarCard]:
        cards: list[TrainCarCard] = []

        regular_colours = [
            CardColour.RED,
            CardColour.BLUE,
            CardColour.GREEN,
            CardColour.YELLOW,
            CardColour.BLACK,
            CardColour.WHITE,
            CardColour.ORANGE,
            CardColour.PURPLE,
        ]

        for colour in regular_colours:
            for _ in range(12):
                cards.append(TrainCarCard(colour=colour))

        for _ in range(14):
            cards.append(LocomotiveCard())

        return cards

    def shuffle(self) -> None:
        random.shuffle(self.draw_pile)

    def deal_initial_cards(self, count: int) -> list[TrainCarCard]:
        dealt_cards: list[TrainCarCard] = []

        for _ in range(count):
            dealt_cards.append(self.draw_blind())

        return dealt_cards

    def reveal_initial_face_up(self) -> None:
        self.face_up_cards = []

        for _ in range(5):
            if self.remaining_count() == 0:
                break
            self.face_up_cards.append(self.draw_blind())

        self.reset_face_up_if_needed()

    def draw_blind(self) -> TrainCarCard:
        if not self.draw_pile:
            self._reshuffle_discards_into_draw_pile()

        if not self.draw_pile:
            raise ValueError("No train car cards left to draw.")

        return self.draw_pile.pop()

    def draw_face_up(self, index: int) -> TrainCarCard:
        if index < 0 or index >= len(self.face_up_cards):
            raise IndexError("Face-up card index out of range.")

        card = self.face_up_cards.pop(index)
        self.replace_face_up(index)
        self.reset_face_up_if_needed()
        return card

    def replace_face_up(self, index: int) -> None:
        if self.remaining_count() == 0:
            return

        new_card = self.draw_blind()

        if index >= len(self.face_up_cards):
            self.face_up_cards.append(new_card)
        else:
            self.face_up_cards.insert(index, new_card)

    def discard(self, cards: list[TrainCarCard]) -> None:
        self.discard_pile.extend(cards)

    def reset_face_up_if_needed(self) -> None:
        locomotive_count = sum(
            1 for card in self.face_up_cards if isinstance(card, LocomotiveCard)
        )

        if locomotive_count >= 3:
            self.discard_pile.extend(self.face_up_cards)
            self.face_up_cards = []

            for _ in range(5):
                if self.remaining_count() == 0:
                    break
                self.face_up_cards.append(self.draw_blind())

    def remaining_count(self) -> int:
        return len(self.draw_pile)

    def _reshuffle_discards_into_draw_pile(self) -> None:
        if not self.discard_pile:
            return

        self.draw_pile = list(self.discard_pile)
        self.discard_pile.clear()
        self.shuffle()