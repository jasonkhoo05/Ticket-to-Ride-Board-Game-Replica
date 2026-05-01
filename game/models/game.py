"""Top-level game model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from game.cards.destination_ticket_card import DestinationTicketCard
from game.cards.destination_ticket_deck import DestinationTicketDeck
from game.enums import Colour, GamePhase
from game.models.board import Board
from game.models.player import Player
from game.models.route import Route
from game.models.turn import Turn
from game.services.route_claim_validator import RouteClaimValidator
from game.services.route_scorer import RouteScorer
from game.services.destination_ticket_draw_validator import DestinationTicketDrawValidator
from game.enums import TurnActionType
from game.cards.train_car_deck import TrainCarDeck
from game.cards.locomotive_card import LocomotiveCard

if TYPE_CHECKING:
    from game.cards.train_car_card import TrainCarCard


@dataclass(slots=True)
class Game:
    """Represent the main game session and overall game state.

    Attributes:
        players (list[Player]): The players participating in the game.
        board (Board): The game board containing cities and routes.
        destination_ticket_deck (DestinationTicketDeck): The deck of destination
            ticket cards.
        current_turn (Turn | None): The current turn being played, or None if
            no turn is active.
        current_player_index (int): The index of the current player.
        phase (GamePhase): The current phase of the game.
        final_round_triggered_by (Player | None): The player who triggered the
            final round, or None if it has not started.
        final_round_turns_remaining (int): The number of turns remaining in the
            final round.
        train_car_deck (TrainCarDeck): The deck of train car cards.
        initial_destination_ticket_draw_count (int): The number of destination
            tickets drawn during setup.
        initial_destination_ticket_minimum_keep (int): The minimum number of
            destination tickets each player must keep during setup.
        winner (Player | None): The winner of the game, or None if the game has
            not finished.
        last_turn_summary (dict[str, object] | None): A summary of the most
            recently completed turn.
    """
    players: list[Player] = field(default_factory=list)
    board: Board = field(default_factory=Board)
    destination_ticket_deck: DestinationTicketDeck = field(default_factory=DestinationTicketDeck)
    current_turn: Turn | None = None
    current_player_index: int = 0
    phase: GamePhase = GamePhase.SETUP
    final_round_triggered_by: Player | None = None
    final_round_turns_remaining: int = 0
    train_car_deck: TrainCarDeck = field(default_factory=TrainCarDeck)
    initial_destination_ticket_draw_count: int = 3
    initial_destination_ticket_minimum_keep: int = 2
    winner: Player | None = None
    last_turn_summary: dict[str, object] | None = None

    def claim_route(
        self,
        player: Player,
        route: Route,
        chosen_cards: list["TrainCarCard"],
        chosen_colour: Colour,
    ) -> bool:
        """Attempt to claim a route for a player.

        Args:
            player (Player): The player attempting to claim the route.
            route (Route): The route being claimed.
            chosen_cards (list[TrainCarCard]): The train car cards used to claim
                the route.
            chosen_colour (Colour): The colour chosen to claim the route.

        Returns:
            bool: True if the route was successfully claimed, otherwise False.
        """
        validator = RouteClaimValidator()
        if not validator.can_claim(player, route, chosen_cards, chosen_colour, self):
            return False

        route.claim_by(player)
        player.remove_cards(chosen_cards)
        self.train_car_deck.discard(list(chosen_cards))
        player.use_train_pieces(route.length)
        player.add_claimed_route(route)

        points = RouteScorer().get_points_for_length(route.length)
        player.scoring_marker.add_points(points)

        if self.current_turn is not None:
            self.current_turn.mark_action_taken(TurnActionType.CLAIM_ROUTE)

        return True

    def can_draw_destination_tickets(self, player: Player) -> bool:
        """Check whether a player can draw destination tickets.

        Args:
            player (Player): The player attempting to draw destination tickets.

        Returns:
            bool: True if the player can draw destination tickets, otherwise False.
        """
        validator = DestinationTicketDrawValidator()
        return validator.can_draw(player, self)

    def draw_destination_tickets(self, player: Player) -> list[DestinationTicketCard]:
        """Draw destination tickets for the current player.

        Args:
            player (Player): The player drawing destination tickets.

        Returns:
            list[DestinationTicketCard]: The destination tickets drawn, or an empty
                list if the player cannot draw.
        """
        if self.current_turn is None or self.current_turn.current_player != player:
            return []

        if self.current_turn.has_pending_destination_ticket_selection():
            return list(self.current_turn.pending_destination_tickets)

        if not self.can_draw_destination_tickets(player):
            return []

        drawn_cards = self.destination_ticket_deck.draw_up_to(3)
        if not drawn_cards:
            return []

        self.current_turn.set_pending_destination_tickets(drawn_cards)
        return list(drawn_cards)

    def confirm_destination_ticket_choice(
        self,
        player: Player,
        drawn: list[DestinationTicketCard],
        kept: list[DestinationTicketCard],
    ) -> None:
        """Confirm the destination tickets a player chooses to keep.

        Args:
            player (Player): The player confirming their ticket choice.
            drawn (list[DestinationTicketCard]): The destination tickets drawn.
            kept (list[DestinationTicketCard]): The destination tickets the player
                chooses to keep.

        Raises:
            ValueError: If the player is not the current player, or if the ticket
                selection is invalid.
        """
        if self.current_turn is None or self.current_turn.current_player != player:
            raise ValueError("Only the current player can confirm destination ticket choices.")

        expected_drawn = list(self.current_turn.pending_destination_tickets)
        validator = DestinationTicketDrawValidator()
        if not validator.is_valid_confirmation(expected_drawn, drawn, kept):
            raise ValueError(
                "A destination ticket draw must keep at least one of the drawn tickets, "
                "and only drawn tickets can be kept."
            )

        player.add_destination_tickets(list(kept))

        returned_cards = list(expected_drawn)
        for card in kept:
            returned_cards.remove(card)

        self.destination_ticket_deck.return_to_bottom(returned_cards)
        self.current_turn.clear_pending_destination_tickets()

    def begin_initial_destination_ticket_selection(self) -> None:
        """Begin the initial destination ticket selection during setup.

        Returns:
            None.
        """
        if not self.players:
            return

        self.phase = GamePhase.SETUP
        self.current_player_index = 0
        self.current_turn = Turn(current_player=self.players[self.current_player_index])
        self.current_turn.set_pending_destination_tickets(
            self.destination_ticket_deck.draw_up_to(self.initial_destination_ticket_draw_count)
        )

    def confirm_initial_destination_ticket_choice(
        self,
        player: Player,
        kept: list[DestinationTicketCard],
    ) -> None:
        """Confirm a player's initial destination ticket choice during setup.

        Args:
            player (Player): The setup player confirming their ticket choice.
            kept (list[DestinationTicketCard]): The destination tickets the player
                chooses to keep.

        Raises:
            ValueError: If the game is not in setup, the player is not the current
                setup player, or the ticket selection is invalid.
        """
        if self.phase != GamePhase.SETUP:
            raise ValueError("Initial destination ticket selection is only available during setup.")

        if self.current_turn is None or self.current_turn.current_player != player:
            raise ValueError("Only the current setup player can confirm destination ticket choices.")

        expected_drawn = list(self.current_turn.pending_destination_tickets)
        validator = DestinationTicketDrawValidator()
        if not validator.is_valid_confirmation(
            expected_drawn,
            expected_drawn,
            kept,
            minimum_to_keep=self.initial_destination_ticket_minimum_keep,
        ):
            raise ValueError(
                "During setup, a player must keep at least "
                f"{self.initial_destination_ticket_minimum_keep} destination tickets."
            )

        player.add_destination_tickets(list(kept))

        returned_cards = list(expected_drawn)
        for card in kept:
            returned_cards.remove(card)

        self.destination_ticket_deck.return_to_bottom(returned_cards)
        self.current_turn.clear_pending_destination_tickets()

        if self.current_player_index < len(self.players) - 1:
            self.current_player_index += 1
            self.current_turn = Turn(current_player=self.players[self.current_player_index])
            self.current_turn.set_pending_destination_tickets(
                self.destination_ticket_deck.draw_up_to(self.initial_destination_ticket_draw_count)
            )
            return

        self.phase = GamePhase.IN_PROGRESS
        self.current_player_index = 0
        self.current_turn = Turn(current_player=self.players[self.current_player_index])

    def check_end_game_trigger(self) -> bool:
        """Check whether the current player has triggered the end game.

        Returns:
            bool: True if the current player has 0, 1, or 2 train pieces remaining,
                otherwise False.
        """
        current_player = self.players[self.current_player_index]
        return current_player.get_remaining_train_pieces() <= 2

    def start_final_round(self, trigger_player: Player) -> None:
        """Start the final round of the game.

        Args:
            trigger_player (Player): The player who triggered the final round.

        Returns:
            None.
        """
        self.final_round_triggered_by = trigger_player
        self.phase = GamePhase.FINAL_ROUND
        self.final_round_turns_remaining = len(self.players)

    def end_turn(self) -> dict[str, object]:
        """End the current player's turn and advance the game state.

        Returns:
            dict[str, object]: A summary of the completed turn, including the
                finished player, next player, final round status, game finished
                status, and winner if the game has ended.

        Raises:
            ValueError: If there is no active turn, a destination ticket selection
                is still pending, the game is in setup, or the game has already
                finished.
        """
        if self.current_turn is None:
            raise ValueError("Cannot end a turn when no current turn exists.")

        if self.current_turn.has_pending_destination_ticket_selection():
            raise ValueError("Destination ticket selection must be completed before ending the turn.")

        if self.phase == GamePhase.SETUP:
            raise ValueError("Cannot end turns manually during setup.")

        if self.phase == GamePhase.FINISHED:
            raise ValueError("The game is already finished.")

        finished_player = self.current_turn.current_player
        was_in_final_round = self.phase == GamePhase.FINAL_ROUND
        final_round_started = False

        if self.phase == GamePhase.IN_PROGRESS and self.check_end_game_trigger():
            self.start_final_round(finished_player)
            final_round_started = True

        if was_in_final_round:
            if self.final_round_turns_remaining > 0:
                self.final_round_turns_remaining -= 1

            if self.final_round_turns_remaining <= 0:
                self.calculate_final_scores()
                self.winner = self.determine_winner()
                self.phase = GamePhase.FINISHED
                self.current_turn = None
                self.last_turn_summary = {
                    "finished_player": finished_player,
                    "next_player": None,
                    "final_round_started": False,
                    "game_finished": True,
                    "winner": self.winner,
                }
                return dict(self.last_turn_summary)

        self.current_player_index = (self.current_player_index + 1) % len(self.players)
        next_player = self.players[self.current_player_index]
        self.current_turn = Turn(current_player=next_player)
        self.last_turn_summary = {
            "finished_player": finished_player,
            "next_player": next_player,
            "final_round_started": final_round_started,
            "game_finished": False,
            "winner": None,
        }
        return dict(self.last_turn_summary)

    def advance_turn(self) -> None:
        """Advance the game to the next player's turn.

        Returns:
            None.
        """
        if self.phase == GamePhase.FINAL_ROUND and self.final_round_turns_remaining > 0:
            self.final_round_turns_remaining -= 1

        self.current_player_index = (self.current_player_index + 1) % len(self.players)
        self.current_turn = Turn(current_player=self.players[self.current_player_index])

    def is_final_round_complete(self) -> bool:
        """Check whether the final round is complete.

        Returns:
            bool: True if the game is in the final round and no final round turns
                remain, otherwise False.
        """
        return self.phase == GamePhase.FINAL_ROUND and self.final_round_turns_remaining <= 0

    def calculate_final_scores(self) -> None:
        """Calculate and apply final scores for all players.

        Returns:
            None.
        """
        from game.services.score_calculator import ScoreCalculator
        from game.cards.longest_path_bonus_card import LongestPathBonusCard

        score_calculator = ScoreCalculator()
        bonus_winners = score_calculator.calculate_longest_path_bonus(self.players, self.board)

        for player in self.players:
            ticket_score = score_calculator.calculate_destination_ticket_score(player, self.board)
            player.scoring_marker.add_points(ticket_score)

        LongestPathBonusCard().award_to(bonus_winners)

    def determine_winner(self) -> Player:
        """Determine the winner of the game.

        Returns:
            Player: The player who wins the game.
        """
        from game.services.score_calculator import ScoreCalculator

        score_calculator = ScoreCalculator()
        return score_calculator.determine_winner(self.players, self.board)
    
    def draw_train_car_card(
        self,
        player: Player,
        face_up_index: int | None = None,
    ) -> TrainCarCard | None:
        """Draw a train car card for the current player.

        A player may draw blindly from the deck or choose one of the face-up cards.
        If a face-up locomotive is drawn, the player's train card draw action ends
        immediately. A face-up locomotive cannot be taken as the second train card
        draw, but a locomotive drawn blindly does not stop the player from taking a
        second card.

        Args:
            player (Player): The player drawing a train car card.
            face_up_index (int | None): The index of the face-up card to draw. If
                None, the player draws blindly from the deck.

        Returns:
            TrainCarCard | None: The card drawn, or None if the draw is not allowed.
        """
        if self.current_turn is None or self.current_turn.current_player != player:
            return None

        if not self.current_turn.can_draw_train_car_cards():
            return None

        self.last_turn_summary = None

        if face_up_index is None:
            card = self.train_car_deck.draw_blind()
            drew_face_up_locomotive = False
        else:
            if face_up_index < 0 or face_up_index >= len(self.train_car_deck.face_up_cards):
                return None

            selected_card = self.train_car_deck.face_up_cards[face_up_index]

            # A face-up locomotive cannot be taken as the second train card draw.
            if (
                self.current_turn.drawn_train_cards_count == 1
                and isinstance(selected_card, LocomotiveCard)
            ):
                return None

            card = self.train_car_deck.draw_face_up(face_up_index)
            drew_face_up_locomotive = isinstance(card, LocomotiveCard)

        player.draw_card_action(card)

        self.current_turn.mark_action_taken(TurnActionType.DRAW_TRAIN_CARD)
        self.current_turn.drawn_train_cards_count += 1

        if drew_face_up_locomotive:
            self.current_turn.face_up_locomotive_drawn = True

        should_end_turn = (
            self.current_turn.drawn_train_cards_count == 2
            or self.current_turn.face_up_locomotive_drawn
        )

        if should_end_turn:
            self.end_turn()

        return card
