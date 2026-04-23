"""Turn model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from game.enums import TurnActionType

if TYPE_CHECKING:
    from game.cards.destination_ticket_card import DestinationTicketCard
    from game.models.player import Player


@dataclass(slots=True)
class Turn:
    current_player: "Player"
    action_taken: TurnActionType = TurnActionType.NONE
    pending_destination_tickets: list["DestinationTicketCard"] = field(default_factory=list)
    drawn_train_cards_count: int = 0
    face_up_locomotive_drawn: bool = False
    replacement_face_up_locomotive_blocked: bool = False

    def can_claim_route(self) -> bool:
        return self.action_taken == TurnActionType.NONE
    
    def can_draw_destination_tickets(self) -> bool:
        return (
            self.action_taken == TurnActionType.NONE
            and not self.pending_destination_tickets
        )

    def set_pending_destination_tickets(
        self,
        cards: list["DestinationTicketCard"],
    ) -> None:
        self.pending_destination_tickets = list(cards)
        self.action_taken = TurnActionType.DRAW_DESTINATION_TICKETS

    def clear_pending_destination_tickets(self) -> None:
        self.pending_destination_tickets.clear()

    def has_pending_destination_ticket_selection(self) -> bool:
        return bool(self.pending_destination_tickets)

    def mark_action_taken(self, action: TurnActionType) -> None:
        self.action_taken = action

    def can_draw_train_car_cards(self) -> bool:
        return (
            self.action_taken in (TurnActionType.NONE, TurnActionType.DRAW_TRAIN_CARD)
            and self.drawn_train_cards_count < 2
            and not self.face_up_locomotive_drawn
            and not self.pending_destination_tickets
        )
