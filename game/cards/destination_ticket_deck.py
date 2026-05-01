"""Destination ticket deck model for managing destination ticket cards."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from game.cards.destination_ticket_card import DestinationTicketCard


@dataclass(slots=True)
class DestinationTicketDeck:
    """
    Represents the deck of destination ticket cards.

    This class manages the destination ticket cards that can be drawn by players.
    It supports shuffling the deck, drawing up to a requested number of cards,
    returning unkept cards to the bottom of the deck, and checking how many
    destination tickets remain.
    """
    cards: list[DestinationTicketCard] = field(default_factory=list)

    def shuffle(self) -> None:
        """
        Randomly shuffle the destination ticket deck.

        This is normally used during game setup before destination ticket cards
        are dealt to players.

        Returns:
            None
        """
        random.shuffle(self.cards)

    def draw_up_to(self, count: int) -> list[DestinationTicketCard]:
        """
        Draw up to the requested number of destination ticket cards.

        If the deck contains fewer cards than the requested count, only the
        available cards are drawn. Drawn cards are removed from the top of the
        deck.

        Args:
            count (int): The maximum number of destination ticket cards to draw.

        Returns:
            list[DestinationTicketCard]: The destination ticket cards drawn from
            the deck.
        """
        draw_count = min(count, len(self.cards))
        drawn_cards = self.cards[:draw_count]
        del self.cards[:draw_count]
        return drawn_cards

    def return_to_bottom(self, cards: list[DestinationTicketCard]) -> None:
        """
        Return destination ticket cards to the bottom of the deck.

        This is used when a player draws destination tickets but chooses not to
        keep all of them. The returned cards are placed at the bottom of the deck.

        Args:
            cards (list[DestinationTicketCard]): The destination ticket cards to
            return to the deck.

        Returns:
            None
        """
        self.cards.extend(cards)

    def remaining_count(self) -> int:
        """
        Return the number of destination ticket cards left in the deck.

        Returns:
            int: The number of remaining destination ticket cards.
        """
        return len(self.cards)
