"""Service for drawing train car cards during a turn."""

from __future__ import annotations

from typing import TYPE_CHECKING

from game.cards.locomotive_card import LocomotiveCard
from game.enums import TurnActionType

if TYPE_CHECKING:
    from game.cards.train_car_card import TrainCarCard
    from game.models.game import Game
    from game.models.player import Player


class TrainCarDrawService:
    """Handle train car drawing rules and the related turn state changes."""

    def draw_train_car_card(
        self,
        game: "Game",
        player: "Player",
        face_up_index: int | None = None,
    ) -> "TrainCarCard | None":
        """Draw a train car card for the current player.

        A blind draw may be followed by another draw, including when it reveals
        a Locomotive. Drawing a face-up Locomotive ends the train-card draw
        action immediately, and a face-up Locomotive cannot be taken as the
        second draw.
        """
        if game.current_turn is None or game.current_turn.current_player != player:
            return None

        if not game.current_turn.can_draw_train_car_cards():
            return None

        game.last_turn_summary = None
        card = self._draw_card(game, face_up_index)
        if card is None:
            return None

        player.draw_card_action(card)
        self._record_train_card_draw(game, card, face_up_index)

        if self._should_end_turn_after_draw(game):
            game.end_turn()

        return card

    def _draw_card(
        self,
        game: "Game",
        face_up_index: int | None,
    ) -> "TrainCarCard | None":
        """Draw either a blind card or a valid face-up card."""
        if face_up_index is None:
            return game.train_car_deck.draw_blind()

        if self._is_invalid_face_up_index(game, face_up_index):
            return None

        selected_card = game.train_car_deck.face_up_cards[face_up_index]
        if self._is_blocked_second_face_up_locomotive(game, selected_card):
            return None

        return game.train_car_deck.draw_face_up(face_up_index)

    def _record_train_card_draw(
        self,
        game: "Game",
        card: "TrainCarCard",
        face_up_index: int | None,
    ) -> None:
        """Update the turn after a train car card is drawn."""
        if game.current_turn is None:
            return

        game.current_turn.mark_action_taken(TurnActionType.DRAW_TRAIN_CARD)
        game.current_turn.drawn_train_cards_count += 1

        if face_up_index is not None and isinstance(card, LocomotiveCard):
            game.current_turn.face_up_locomotive_drawn = True

    def _should_end_turn_after_draw(self, game: "Game") -> bool:
        """Check whether the train-card draw action has completed the turn."""
        if game.current_turn is None:
            return False

        return (
            game.current_turn.drawn_train_cards_count == 2
            or game.current_turn.face_up_locomotive_drawn
        )

    def _is_invalid_face_up_index(self, game: "Game", face_up_index: int) -> bool:
        """Check whether a face-up card index is outside the visible cards."""
        return (
            face_up_index < 0
            or face_up_index >= len(game.train_car_deck.face_up_cards)
        )

    def _is_blocked_second_face_up_locomotive(
        self,
        game: "Game",
        selected_card: "TrainCarCard",
    ) -> bool:
        """Check whether the player is trying to take a second face-up locomotive."""
        if game.current_turn is None:
            return False

        return (
            game.current_turn.drawn_train_cards_count == 1
            and isinstance(selected_card, LocomotiveCard)
        )
