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
    """Represent the actions available during a player's turn.

    Attributes:
        current_player (Player): The player taking the turn.
        action_taken (TurnActionType): The action taken during the turn.
        pending_destination_tickets (list[DestinationTicketCard]): Destination
            ticket cards awaiting player selection.
        drawn_train_cards_count (int): The number of train car cards drawn
            during the turn.
        face_up_locomotive_drawn (bool): Whether a face-up locomotive has been
            drawn during the turn.
        replacement_face_up_locomotive_blocked (bool): Whether replacing a
            face-up locomotive is blocked.
    """
    current_player: "Player"
    action_taken: TurnActionType = TurnActionType.NONE
    pending_destination_tickets: list["DestinationTicketCard"] = field(default_factory=list)
    drawn_train_cards_count: int = 0
    face_up_locomotive_drawn: bool = False
    replacement_face_up_locomotive_blocked: bool = False

    def can_claim_route(self) -> bool:
        """Check whether the current player can claim a route.

        Returns:
            bool: True if no action has been taken this turn, otherwise False.
        """
        return self.action_taken == TurnActionType.NONE
    
    def can_draw_destination_tickets(self) -> bool:
        """Check whether the current player can draw destination tickets.

        Returns:
            bool: True if destination tickets can be drawn, otherwise False.
        """
        return (
            self.action_taken == TurnActionType.NONE
            and not self.pending_destination_tickets
        )

    def set_pending_destination_tickets(
        self,
        cards: list["DestinationTicketCard"],
    ) -> None:
        """Set pending destination tickets for player selection.

        Args:
            cards (list[DestinationTicketCard]): The destination ticket cards
                awaiting player selection.

        Returns:
            None.
        """
        self.pending_destination_tickets = list(cards)
        self.action_taken = TurnActionType.DRAW_DESTINATION_TICKETS

    def clear_pending_destination_tickets(self) -> None:
        """Clear pending destination tickets after selection.

        Returns:
            None.
        """
        self.pending_destination_tickets.clear()

    def has_pending_destination_ticket_selection(self) -> bool:
        """Check whether destination ticket selection is pending.

        Returns:
            bool: True if there are pending destination tickets, otherwise
            False.
        """
        return bool(self.pending_destination_tickets)

    def mark_action_taken(self, action: TurnActionType) -> None:
        """Mark an action as taken during the turn.

        Args:
            action (TurnActionType): The action taken during the turn.

        Returns:
            None.
        """
        self.action_taken = action

    def can_draw_train_car_cards(self) -> bool:
        """Check whether the current player can draw train car cards.

        Returns:
            bool: True if train car cards can be drawn, otherwise False.
        """
        return (
            self.action_taken in (TurnActionType.NONE, TurnActionType.DRAW_TRAIN_CARD)
            and self.drawn_train_cards_count < 2
            and not self.face_up_locomotive_drawn
            and not self.pending_destination_tickets
        )
