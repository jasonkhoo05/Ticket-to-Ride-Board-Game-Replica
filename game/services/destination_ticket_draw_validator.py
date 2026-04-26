"""Validation rules for drawing and keeping destination tickets."""

from __future__ import annotations

from typing import TYPE_CHECKING

from game.enums import GamePhase

if TYPE_CHECKING:
    from game.cards.destination_ticket_card import DestinationTicketCard
    from game.models.game import Game
    from game.models.player import Player


class DestinationTicketDrawValidator:
    def can_draw(self, player: "Player", game: "Game") -> bool:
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
        remaining_expected = list(expected_cards)

        for card in provided_cards:
            if card not in remaining_expected:
                return False
            remaining_expected.remove(card)

        return not remaining_expected
