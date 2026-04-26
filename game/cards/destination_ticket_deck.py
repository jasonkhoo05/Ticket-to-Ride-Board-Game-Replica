"""Destination ticket deck model."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from game.cards.destination_ticket_card import DestinationTicketCard


@dataclass(slots=True)
class DestinationTicketDeck:
    cards: list[DestinationTicketCard] = field(default_factory=list)

    def shuffle(self) -> None:
        random.shuffle(self.cards)

    def draw_up_to(self, count: int) -> list[DestinationTicketCard]:
        draw_count = min(count, len(self.cards))
        drawn_cards = self.cards[:draw_count]
        del self.cards[:draw_count]
        return drawn_cards

    def return_to_bottom(self, cards: list[DestinationTicketCard]) -> None:
        self.cards.extend(cards)

    def remaining_count(self) -> int:
        return len(self.cards)
