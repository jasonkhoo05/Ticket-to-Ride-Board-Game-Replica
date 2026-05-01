"""Validation rules for drawing and keeping destination tickets."""

from __future__ import annotations

from typing import TYPE_CHECKING

from game.enums import GamePhase

if TYPE_CHECKING:
    from game.cards.destination_ticket_card import DestinationTicketCard
    from game.models.game import Game
    from game.models.player import Player


class DestinationTicketDrawValidator:
    """
    Validates destination ticket draw and confirmation rules.

    This service checks whether a player is allowed to draw destination tickets
    during the current game phase and turn. It also verifies that confirmed
    destination ticket choices came from the drawn cards and keep the required
    minimum number of tickets.
    """

    def can_draw(self, player: "Player", game: "Game") -> bool:
        """
        Check whether the given player can draw destination tickets.

        A player can draw destination tickets only during an active gameplay
        phase, on their own turn, before another turn action has been taken,
        and while the destination ticket deck still has cards.

        Args:
            player (Player): The player attempting to draw destination tickets.
            game (Game): The game state used to validate the draw.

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
        """
        Check whether a destination ticket confirmation is valid.

        The confirmation is valid when the provided drawn cards match the cards
        currently expected by the game, the kept cards all come from that drawn
        set, and the player keeps at least the required minimum number of cards.

        Args:
            expected_drawn (list[DestinationTicketCard]): The cards the game
            expects the player to choose from.
            provided_drawn (list[DestinationTicketCard]): The drawn cards
            provided by the caller.
            kept (list[DestinationTicketCard]): The cards the player wants to
            keep.
            minimum_to_keep (int): The minimum number of tickets that must be
            kept.

        Returns:
            bool: True if the ticket choice is valid, otherwise False.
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
        """
        Check whether two destination ticket lists contain the same cards.

        This method compares card membership while respecting duplicate cards by
        removing each provided card from a working copy of the expected list.

        Args:
            expected_cards (list[DestinationTicketCard]): The cards expected by
            the game.
            provided_cards (list[DestinationTicketCard]): The cards being
            checked against the expected list.

        Returns:
            bool: True if both lists contain the same cards, otherwise False.
        """
        remaining_expected = list(expected_cards)

        for card in provided_cards:
            if card not in remaining_expected:
                return False
            remaining_expected.remove(card)

        return not remaining_expected
