"""Destination ticket deck model."""

from __future__ import annotations

from dataclasses import dataclass, field

from game.cards.destination_ticket_card import DestinationTicketCard


@dataclass(slots=True)
class DestinationTicketDeck:
    cards: list[DestinationTicketCard] = field(default_factory=list)

    def draw_up_to(self, count: int) -> list[DestinationTicketCard]:
        raise NotImplementedError("Drawing cards from the destination ticket deck is not implemented yet.")

    def return_to_bottom(self, cards: list[DestinationTicketCard]) -> None:
        self.cards.extend(cards)

    def remaining_count(self) -> int:
        return len(self.cards)
