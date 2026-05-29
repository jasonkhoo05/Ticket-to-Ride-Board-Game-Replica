"""Player model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from game.cards.card import Card
from game.cards.destination_ticket_card import DestinationTicketCard
from game.cards.train_car_card import TrainCarCard
from game.enums import Colour
from game.models.scoring_marker import ScoringMarker

if TYPE_CHECKING:    
    from game.models.route import Route
    from game.economy.money_account import MoneyAccount


@dataclass(slots=True)
class Player:
    """Represent a player in the Ticket to Ride game.

    Attributes:
        name (str): The player's name.
        piece_colour (Colour | None): The colour of the player's train pieces.
        hand (list[TrainCarCard]): The train car cards held by the player.
        claimed_routes (list[Route]): The routes claimed by the player.
        scoring_marker (ScoringMarker): The player's scoring marker.
        destination_tickets (list[DestinationTicketCard]): The player's
            destination ticket cards.
        remaining_train_pieces (int): The number of train pieces the player
            has remaining.
        has_lost (bool): Whether the player has been eliminated by timeout or
            bankruptcy.
        loss_reason (str | None): The recorded reason the player lost.
        money_account (MoneyAccount | None): The player's economy account when
            the money extension is active.
    """
    name: str
    piece_colour: Colour | None = None
    hand: list[TrainCarCard] = field(default_factory=list)
    claimed_routes: list["Route"] = field(default_factory=list)
    scoring_marker: ScoringMarker = field(default_factory=ScoringMarker)
    destination_tickets: list[DestinationTicketCard] = field(default_factory=list)
    remaining_train_pieces: int = 17
    has_lost: bool = False
    loss_reason: str | None = None
    money_account: "MoneyAccount | None" = None

    def mark_as_lost(self, reason: str) -> None:
        """Mark the player as having lost the game.

        Args:
            reason (str): The reason the player lost.

        Returns:
            None.
        """
        self.has_lost = True
        self.loss_reason = reason

    def remove_cards(self, cards: list[TrainCarCard]) -> None:
        """Remove train car cards from the player's hand.

        Args:
            cards (list[TrainCarCard]): The cards to remove from the player's hand.

        Returns:
            None.
        """
        for card in cards:
            if card in self.hand:
                self.hand.remove(card)

    def use_train_pieces(self, count: int) -> None:
        """Use a number of the player's train pieces.

        Args:
            count (int): The number of train pieces to use.

        Returns:
            None.
        """
        self.remaining_train_pieces -= count

    def add_claimed_route(self, route: "Route") -> None:
        """Add a claimed route to the player.

        Args:
            route (Route): The route claimed by the player.

        Returns:
            None.
        """
        self.claimed_routes.append(route)

    def add_destination_tickets(self, cards: list[DestinationTicketCard]) -> None:
        """Add destination ticket cards to the player.

        Args:
            cards (list[DestinationTicketCard]): The destination ticket cards to add.

        Returns:
            None.
        """
        self.destination_tickets.extend(cards)

    def draw_card_action(self, card: "Card") -> None:
        """Add a drawn train car card to the player's hand.

        Args:
            card (Card): The card drawn by the player.

        Returns:
            None.
        """
        if isinstance(card, TrainCarCard):
            self.hand.append(card)

    def get_remaining_train_pieces(self) -> int:
        """Get the number of train pieces the player has remaining.

        Returns:
            int: The number of remaining train pieces.
        """
        return self.remaining_train_pieces

    def is_bankrupt(self) -> bool:
        """Check whether the player is bankrupt.

        Returns:
            bool: True if the player has a bankrupt money account, otherwise
            False.
        """
        return self.money_account is not None and self.money_account.is_bankrupt()

    def get_money_balance(self) -> int:
        """Return the player's current money balance.

        Returns:
            int: The player's money balance, or 0 if no account exists.
        """
        if self.money_account is None:
            return 0
        return self.money_account.balance
