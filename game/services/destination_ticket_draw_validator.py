"""Validation rules for drawing and keeping destination tickets."""

from __future__ import annotations

from typing import TYPE_CHECKING

from game.enums import GamePhase

if TYPE_CHECKING:
    from game.cards.destination_ticket_card import DestinationTicketCard
    from game.models.game import Game
    from game.models.player import Player


class DestinationTicketDrawValidator:
    """Validate destination ticket draw and confirmation actions."""

    def can_draw(self, player: "Player", game: "Game") -> bool:
        """Check whether a player can draw destination tickets.

        Args:
            player (Player): The player attempting to draw destination tickets.
            game (Game): The current game state.

        Returns:
            bool: True if the player can draw destination tickets, otherwise
            False.
        """
        if game.phase not in {GamePhase.IN_PROGRESS, GamePhase.FINAL_ROUND}:
            return False

        if game.current_turn is None:
            return False

        if game.current_turn.current_player != player:
            return False

        if not game.current_turn.can_draw_destination_tickets():
            return False

        return game.destination_ticket_deck.remaining_count() > 0

    def is_valid_confirmation(
        self,
        expected_drawn: list["DestinationTicketCard"],
        provided_drawn: list["DestinationTicketCard"],
        kept: list["DestinationTicketCard"],
        minimum_to_keep: int = 1,
    ) -> bool:
        """Check whether a destination ticket confirmation is valid.

        Args:
            expected_drawn (list[DestinationTicketCard]): The cards originally
                drawn by the player.
            provided_drawn (list[DestinationTicketCard]): The drawn cards
                provided for confirmation.
            kept (list[DestinationTicketCard]): The cards the player chose to
                keep.
            minimum_to_keep (int): The minimum number of cards the player must
                keep.

        Returns:
            bool: True if the confirmation is valid, otherwise False.
        """
        if not expected_drawn or len(kept) < minimum_to_keep:
            return False

        if not self._contains_same_cards(expected_drawn, provided_drawn):
            return False

        remaining_drawn = list(expected_drawn)
        for card in kept:
            if card not in remaining_drawn:
                return False
            remaining_drawn.remove(card)

        return True

    def _contains_same_cards(
        self,
        expected_cards: list["DestinationTicketCard"],
        provided_cards: list["DestinationTicketCard"],
    ) -> bool:
        """Check whether two card lists contain the same cards.

        Args:
            expected_cards (list[DestinationTicketCard]): The expected cards.
            provided_cards (list[DestinationTicketCard]): The cards to compare
                against the expected cards.

        Returns:
            bool: True if both lists contain the same cards, otherwise False.
        """
        remaining_expected = list(expected_cards)

        for card in provided_cards:
            if card not in remaining_expected:
                return False
            remaining_expected.remove(card)

        return not remaining_expected
