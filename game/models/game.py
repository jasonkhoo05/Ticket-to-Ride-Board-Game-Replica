"""Top-level game model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from game.cards.destination_ticket_card import DestinationTicketCard
from game.cards.destination_ticket_deck import DestinationTicketDeck
from game.enums import CardColour, GamePhase
from game.models.board import Board
from game.models.player import Player
from game.models.route import Route
from game.models.turn import Turn

if TYPE_CHECKING:
    from game.cards.train_car_card import TrainCarCard


@dataclass(slots=True)
class Game:
    players: list[Player] = field(default_factory=list)
    board: Board = field(default_factory=Board)
    destination_ticket_deck: DestinationTicketDeck = field(default_factory=DestinationTicketDeck)
    current_turn: Turn | None = None
    current_player_index: int = 0
    phase: GamePhase = GamePhase.SETUP
    final_round_triggered_by: Player | None = None

    def claim_route(
        self,
        player: Player,
        route: Route,
        chosen_cards: list["TrainCarCard"],
        chosen_colour: CardColour,
    ) -> bool:
        if self.current_turn is None:
            return False

        if self.current_turn.current_player is not player:
            return False

        return self.current_turn.claim_route(
            game=self,
            route=route,
            chosen_cards=chosen_cards,
            chosen_colour=chosen_colour,
        )

    def can_draw_destination_tickets(self, player: Player) -> bool:
        raise NotImplementedError("Destination ticket draw rules are not implemented yet.")

    def draw_destination_tickets(self, player: Player) -> list[DestinationTicketCard]:
        raise NotImplementedError("Destination ticket drawing is not implemented yet.")

    def confirm_destination_ticket_choice(
        self,
        player: Player,
        drawn: list[DestinationTicketCard],
        kept: list[DestinationTicketCard],
    ) -> None:
        raise NotImplementedError("Destination ticket confirmation is not implemented yet.")

    def check_end_game_trigger(self) -> bool:
        raise NotImplementedError("End-game trigger logic is not implemented yet.")

    def start_final_round(self, trigger_player: Player) -> None:
        self.final_round_triggered_by = trigger_player
        self.phase = GamePhase.FINAL_ROUND

    def advance_turn(self) -> None:
        raise NotImplementedError("Turn advancement logic is not implemented yet.")

    def is_final_round_complete(self) -> bool:
        raise NotImplementedError("Final-round completion logic is not implemented yet.")

    def calculate_final_scores(self) -> None:
        raise NotImplementedError("Final score calculation is not implemented yet.")

    def determine_winner(self) -> Player:
        raise NotImplementedError("Winner determination is not implemented yet.")
