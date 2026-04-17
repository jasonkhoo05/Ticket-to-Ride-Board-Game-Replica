"""Player model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from game.cards.card import Card
from game.cards.destination_ticket_card import DestinationTicketCard
from game.cards.train_car_card import TrainCarCard
from game.models.scoring_marker import ScoringMarker

if TYPE_CHECKING:
    from game.enums import CardColour
    from game.models.route import Route


@dataclass(slots=True)
class Player:
    name: str
    hand: list[TrainCarCard] = field(default_factory=list)
    claimed_routes: list["Route"] = field(default_factory=list)
    scoring_marker: ScoringMarker = field(default_factory=ScoringMarker)
    destination_tickets: list[DestinationTicketCard] = field(default_factory=list)
    remaining_train_pieces: int = 45

    def has_enough_matching_cards(
        self,
        route: "Route",
        chosen_cards: list[TrainCarCard],
        chosen_colour: "CardColour",
    ) -> bool:
        raise NotImplementedError("Route-claim card validation is not implemented yet.")

    def remove_cards(self, cards: list[TrainCarCard]) -> None:
        for card in cards:
            if card in self.hand:
                self.hand.remove(card)

    def use_train_pieces(self, count: int) -> None:
        self.remaining_train_pieces -= count

    def add_claimed_route(self, route: "Route") -> None:
        self.claimed_routes.append(route)

    def add_destination_tickets(self, cards: list[DestinationTicketCard]) -> None:
        self.destination_tickets.extend(cards)

    def draw_card_action(self, card: "Card") -> None:
        if isinstance(card, TrainCarCard):
            self.hand.append(card)

    def get_remaining_train_pieces(self) -> int:
        return self.remaining_train_pieces
