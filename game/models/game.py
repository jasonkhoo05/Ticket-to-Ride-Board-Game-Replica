"""Top-level game model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from game.cards.destination_ticket_card import DestinationTicketCard
from game.cards.destination_ticket_deck import DestinationTicketDeck
from game.cards.train_car_deck import TrainCarDeck
from game.enums import Colour, GamePhase
from game.models.board import Board
from game.models.player import Player
from game.models.route import Route
from game.models.turn import Turn
from game.services.destination_ticket_service import DestinationTicketService
from game.services.route_claim_service import RouteClaimService
from game.services.train_car_draw_service import TrainCarDrawService
from game.services.turn_manager import TurnManager
from game.timer.timer_manager import TimerManager
from game.economy.economy_manager import EconomyManager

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
        timer_manager (TimerManager): The service that coordinates player
            countdown timers.
        timed_out_players (list[Player]): Players who have lost by timer expiry.
        economy_manager (EconomyManager): The service that coordinates player
            money accounts, route costs, income, maintenance, and bankruptcy.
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
    timer_manager: TimerManager = field(default_factory=TimerManager)
    timed_out_players: list[Player] = field(default_factory=list)
    economy_manager: EconomyManager = field(default_factory=EconomyManager)

    def __post_init__(self) -> None:
        """Create default money accounts for manually constructed games."""
        if self.players and not self.economy_manager.accounts:
            self.economy_manager = EconomyManager.create_for_players(self.players)

    def get_active_players(self) -> list[Player]:
        """Return all players who have not lost the game.

        Returns:
            list[Player]: The players who are still active.
        """
        return [player for player in self.players if self.is_player_active(player)]

    def handle_bankruptcy(self, player: Player) -> None:
        """Handle a player losing because their money reached zero or below.

        Args:
            player (Player): The player who became bankrupt.

        Returns:
            None.
        """
        player.mark_as_lost("Bankrupt.")

        if player is self.timer_manager.active_player:
            self.timer_manager.pause_current_timer()

        active_players = self.get_active_players()
        if len(active_players) > 1:
            return

        self.phase = GamePhase.FINISHED
        self.current_turn = None
        self.timer_manager.pause_current_timer()
        self.winner = active_players[0] if active_players else None
        self.last_turn_summary = {
            "finished_player": player,
            "next_player": None,
            "final_round_started": False,
            "game_finished": True,
            "winner": self.winner,
            "bankrupt_player": player,
        }

    def handle_timer_timeout(self, player: Player) -> None:
        """Handle a player losing because their timer reached zero.

        Args:
            player (Player): The player whose timer has expired.

        Returns:
            None.
        """
        if player not in self.timed_out_players:
            self.timed_out_players.append(player)

        player.mark_as_lost("Timer reached zero.")
        self.timer_manager.pause_current_timer()
        self.phase = GamePhase.FINISHED
        self.current_turn = None
        self.winner = self._choose_timeout_winner(player)
        self.last_turn_summary = {
            "finished_player": player,
            "next_player": None,
            "final_round_started": False,
            "game_finished": True,
            "winner": self.winner,
            "timed_out_player": player,
        }

    def is_player_active(self, player: Player) -> bool:
        """Check whether a player has not lost the game.

        Args:
            player (Player): The player to check.

        Returns:
            bool: True if the player is still active, otherwise False.
        """
        return not player.has_lost

    def _choose_timeout_winner(self, timed_out_player: Player) -> Player | None:
        """Choose the winner after a timer expiry.

        Args:
            timed_out_player (Player): The player who ran out of time.

        Returns:
            Player | None: The remaining active player with the highest score,
            or None if no active player exists.
        """
        active_players = [
            player
            for player in self.players
            if player is not timed_out_player and not player.has_lost
        ]

        if not active_players:
            return None

        return max(
            active_players,
            key=lambda player: player.scoring_marker.score,
        )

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
        return RouteClaimService().claim_route(
            self,
            player,
            route,
            chosen_cards,
            chosen_colour,
        )

    def can_draw_destination_tickets(self, player: Player) -> bool:
        """Check whether a player can draw destination tickets.

        Args:
            player (Player): The player attempting to draw destination tickets.

        Returns:
            bool: True if the player can draw destination tickets, otherwise False.
        """
        return DestinationTicketService().can_draw_destination_tickets(self, player)

    def draw_destination_tickets(self, player: Player) -> list[DestinationTicketCard]:
        """Draw destination tickets for the current player.

        Args:
            player (Player): The player drawing destination tickets.

        Returns:
            list[DestinationTicketCard]: The destination tickets drawn, or an empty
                list if the player cannot draw.
        """
        return DestinationTicketService().draw_destination_tickets(self, player)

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
        DestinationTicketService().confirm_destination_ticket_choice(
            self,
            player,
            drawn,
            kept,
        )

    def begin_initial_destination_ticket_selection(self) -> None:
        """Begin the initial destination ticket selection during setup.

        Returns:
            None.
        """
        DestinationTicketService().begin_initial_destination_ticket_selection(self)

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
        DestinationTicketService().confirm_initial_destination_ticket_choice(
            self,
            player,
            kept,
        )

    def check_end_game_trigger(self) -> bool:
        """Check whether the current player has triggered the end game.

        Returns:
            bool: True if the current player has 0, 1, or 2 train pieces remaining,
                otherwise False.
        """
        return TurnManager().check_end_game_trigger(self)

    def start_final_round(self, trigger_player: Player) -> None:
        """Start the final round of the game.

        Args:
            trigger_player (Player): The player who triggered the final round.

        Returns:
            None.
        """
        TurnManager().start_final_round(self, trigger_player)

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
        return TurnManager().end_turn(self)

    def advance_turn(self) -> None:
        """Advance the game to the next player's turn.

        Returns:
            None.
        """
        TurnManager().advance_turn(self)

    def is_final_round_complete(self) -> bool:
        """Check whether the final round is complete.

        Returns:
            bool: True if the game is in the final round and no final round turns
                remain, otherwise False.
        """
        return TurnManager().is_final_round_complete(self)

    def calculate_final_scores(self) -> None:
        """Calculate and apply final scores for all players.

        Returns:
            None.
        """
        TurnManager().calculate_final_scores(self)

    def determine_winner(self) -> Player:
        """Determine the winner of the game.

        Returns:
            Player: The player who wins the game.
        """
        return TurnManager().determine_winner(self)
    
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
        return TrainCarDrawService().draw_train_car_card(self, player, face_up_index)
