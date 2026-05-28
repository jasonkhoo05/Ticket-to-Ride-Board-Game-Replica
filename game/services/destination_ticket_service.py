"""Service for drawing and confirming destination tickets."""

from __future__ import annotations

from typing import TYPE_CHECKING

from game.enums import GamePhase
from game.models.turn import Turn
from game.services.destination_ticket_draw_validator import (
    DestinationTicketDrawValidator,
)

if TYPE_CHECKING:
    from game.cards.destination_ticket_card import DestinationTicketCard
    from game.models.game import Game
    from game.models.player import Player


class DestinationTicketService:
    """Handle destination ticket setup, drawing, keeping, and returning."""

    def can_draw_destination_tickets(self, game: "Game", player: "Player") -> bool:
        """Check whether a player can draw destination tickets."""
        return DestinationTicketDrawValidator().can_draw(player, game)

    def draw_destination_tickets(
        self,
        game: "Game",
        player: "Player",
    ) -> list["DestinationTicketCard"]:
        """Draw destination tickets for the current player."""
        if game.current_turn is None or game.current_turn.current_player != player:
            return []

        if game.current_turn.has_pending_destination_ticket_selection():
            return list(game.current_turn.pending_destination_tickets)

        if not self.can_draw_destination_tickets(game, player):
            return []

        drawn_cards = game.destination_ticket_deck.draw_up_to(3)
        if not drawn_cards:
            return []

        game.current_turn.set_pending_destination_tickets(drawn_cards)
        return list(drawn_cards)

    def confirm_destination_ticket_choice(
        self,
        game: "Game",
        player: "Player",
        drawn: list["DestinationTicketCard"],
        kept: list["DestinationTicketCard"],
    ) -> None:
        """Confirm the destination tickets a player chooses to keep."""
        if game.current_turn is None or game.current_turn.current_player != player:
            raise ValueError("Only the current player can confirm destination ticket choices.")

        expected_drawn = list(game.current_turn.pending_destination_tickets)
        if not DestinationTicketDrawValidator().is_valid_confirmation(
            expected_drawn,
            drawn,
            kept,
        ):
            raise ValueError(
                "A destination ticket draw must keep at least one of the drawn tickets, "
                "and only drawn tickets can be kept."
            )

        player.add_destination_tickets(list(kept))
        self._return_unkept_tickets_to_bottom(game, expected_drawn, kept)
        game.current_turn.clear_pending_destination_tickets()

    def begin_initial_destination_ticket_selection(self, game: "Game") -> None:
        """Begin the initial destination ticket selection during setup."""
        if not game.players:
            return

        game.phase = GamePhase.SETUP
        game.current_player_index = 0
        game.current_turn = Turn(current_player=game.players[game.current_player_index])
        self._draw_initial_tickets_for_current_player(game)

    def confirm_initial_destination_ticket_choice(
        self,
        game: "Game",
        player: "Player",
        kept: list["DestinationTicketCard"],
    ) -> None:
        """Confirm a player's initial destination ticket choice during setup."""
        if game.phase != GamePhase.SETUP:
            raise ValueError("Initial destination ticket selection is only available during setup.")

        if game.current_turn is None or game.current_turn.current_player != player:
            raise ValueError("Only the current setup player can confirm destination ticket choices.")

        expected_drawn = list(game.current_turn.pending_destination_tickets)
        if not DestinationTicketDrawValidator().is_valid_confirmation(
            expected_drawn,
            expected_drawn,
            kept,
            minimum_to_keep=game.initial_destination_ticket_minimum_keep,
        ):
            raise ValueError(
                "During setup, a player must keep at least "
                f"{game.initial_destination_ticket_minimum_keep} destination tickets."
            )

        player.add_destination_tickets(list(kept))
        self._return_unkept_tickets_to_bottom(game, expected_drawn, kept)
        game.current_turn.clear_pending_destination_tickets()
        self._advance_initial_selection(game)

    def _advance_initial_selection(self, game: "Game") -> None:
        """Advance setup ticket selection to the next player or start the game."""
        if game.current_player_index < len(game.players) - 1:
            game.current_player_index += 1
            game.current_turn = Turn(current_player=game.players[game.current_player_index])
            self._draw_initial_tickets_for_current_player(game)
            return

        game.phase = GamePhase.IN_PROGRESS
        game.current_player_index = 0
        game.current_turn = Turn(current_player=game.players[game.current_player_index])
        game.timer_manager.start_timer_for(game.current_turn.current_player)

    def _draw_initial_tickets_for_current_player(self, game: "Game") -> None:
        """Draw setup destination tickets for the current setup player."""
        if game.current_turn is None:
            return

        game.current_turn.set_pending_destination_tickets(
            game.destination_ticket_deck.draw_up_to(
                game.initial_destination_ticket_draw_count,
            )
        )

    def _return_unkept_tickets_to_bottom(
        self,
        game: "Game",
        drawn: list["DestinationTicketCard"],
        kept: list["DestinationTicketCard"],
    ) -> None:
        """Return destination tickets that the player did not keep."""
        returned_cards = list(drawn)
        for card in kept:
            returned_cards.remove(card)

        game.destination_ticket_deck.return_to_bottom(returned_cards)