"""Service for turn progression, final round handling, and final scoring."""

from __future__ import annotations

from typing import TYPE_CHECKING

from game.cards.longest_path_bonus_card import LongestPathBonusCard
from game.enums import GamePhase
from game.models.turn import Turn
from game.services.score_calculator import ScoreCalculator

if TYPE_CHECKING:
    from game.models.game import Game
    from game.models.player import Player


class TurnManager:
    """Manage high-level turn progression and end-game state transitions."""

    def check_end_game_trigger(self, game: "Game") -> bool:
        """Check whether the current player has triggered the end game."""
        current_player = game.players[game.current_player_index]
        return (
            game.is_player_active(current_player)
            and current_player.get_remaining_train_pieces() <= 2
        )

    def start_final_round(self, game: "Game", trigger_player: "Player") -> None:
        """Start the final round of the game."""
        game.final_round_triggered_by = trigger_player
        game.phase = GamePhase.FINAL_ROUND
        game.final_round_turns_remaining = len(game.players)

    def end_turn(self, game: "Game") -> dict[str, object]:
        """End the current player's turn and advance the game state."""
        self._validate_can_end_turn(game)

        finished_player = game.current_turn.current_player
        game.timer_manager.pause_current_timer()
        was_in_final_round = game.phase == GamePhase.FINAL_ROUND
        final_round_started = False
        economy_summary = None

        if game.phase == GamePhase.IN_PROGRESS and self.check_end_game_trigger(game):
            self.start_final_round(game, finished_player)
            final_round_started = True

        if self._is_round_complete(game, finished_player):
            economy_summary = game.economy_manager.process_end_of_round(game)
            if game.phase == GamePhase.FINISHED:
                bankrupt_players = economy_summary.get("bankrupt_players", [])
                bankrupt_player = bankrupt_players[0] if bankrupt_players else None
                game.last_turn_summary = {
                    "finished_player": finished_player,
                    "next_player": None,
                    "final_round_started": final_round_started,
                    "game_finished": True,
                    "winner": game.winner,
                    "bankrupt_player": bankrupt_player,
                    "economy_summary": economy_summary,
                }
                return dict(game.last_turn_summary)

        if was_in_final_round:
            final_round_summary = self._process_final_round_turn(game, finished_player)
            if final_round_summary is not None:
                final_round_summary["economy_summary"] = economy_summary
                game.last_turn_summary = dict(final_round_summary)
                return final_round_summary

        next_player = self._move_to_next_player(game)
        self._start_timer_for_turn_player(game, next_player)
        game.last_turn_summary = {
            "finished_player": finished_player,
            "next_player": next_player,
            "final_round_started": final_round_started,
            "game_finished": False,
            "winner": None,
            "economy_summary": economy_summary,
        }
        return dict(game.last_turn_summary)

    def advance_turn(self, game: "Game") -> None:
        """Advance the game to the next player's turn."""
        if game.phase == GamePhase.FINAL_ROUND and game.final_round_turns_remaining > 0:
            game.final_round_turns_remaining -= 1

        next_player = self._move_to_next_player(game)
        self._start_timer_for_turn_player(game, next_player)

    def is_final_round_complete(self, game: "Game") -> bool:
        """Check whether the final round is complete."""
        return (
            game.phase == GamePhase.FINAL_ROUND
            and game.final_round_turns_remaining <= 0
        )

    def calculate_final_scores(self, game: "Game") -> None:
        """Calculate and apply final scores for all players."""
        score_calculator = ScoreCalculator()
        bonus_winners = score_calculator.calculate_longest_path_bonus(
            game.players,
            game.board,
        )

        for player in game.players:
            ticket_score = score_calculator.calculate_destination_ticket_score(
                player,
                game.board,
            )
            player.scoring_marker.add_points(ticket_score)

        LongestPathBonusCard().award_to(bonus_winners)

    def determine_winner(self, game: "Game") -> "Player":
        """Determine the winner of the game."""
        return ScoreCalculator().determine_winner(game.players, game.board)

    def handle_timer_expiry(self, game: "Game") -> None:
        """End the game if one of the player timers has expired."""
        losing_player = game.timer_manager.get_losing_player()
        if losing_player is not None:
            game.handle_timer_timeout(losing_player)

    def _validate_can_end_turn(self, game: "Game") -> None:
        """Validate that the current turn is allowed to end."""
        if game.current_turn is None:
            raise ValueError("Cannot end a turn when no current turn exists.")

        if game.current_turn.has_pending_destination_ticket_selection():
            raise ValueError("Destination ticket selection must be completed before ending the turn.")

        if game.phase == GamePhase.SETUP:
            raise ValueError("Cannot end turns manually during setup.")

        if game.phase == GamePhase.FINISHED:
            raise ValueError("The game is already finished.")

    def _process_final_round_turn(
        self,
        game: "Game",
        finished_player: "Player",
    ) -> dict[str, object] | None:
        """Process final-round countdown and finish the game when needed."""
        if game.final_round_turns_remaining > 0:
            game.final_round_turns_remaining -= 1

        if game.final_round_turns_remaining > 0:
            return None

        self.calculate_final_scores(game)
        game.winner = self.determine_winner(game)
        game.phase = GamePhase.FINISHED
        game.current_turn = None
        game.timer_manager.pause_current_timer()
        game.last_turn_summary = {
            "finished_player": finished_player,
            "next_player": None,
            "final_round_started": False,
            "game_finished": True,
            "winner": game.winner,
        }
        return dict(game.last_turn_summary)

    def _is_round_complete(self, game: "Game", finished_player: "Player") -> bool:
        """Check whether the finished player completed the current round.

        Args:
            game (Game): The current game state.
            finished_player (Player): The player whose turn just ended.

        Returns:
            bool: True if every active player has had a turn this round.
        """
        active_players = game.get_active_players()
        return bool(active_players) and finished_player is active_players[-1]

    def _move_to_next_player(self, game: "Game") -> "Player":
        """Move the current turn to the next active player and return that player."""
        if not game.players:
            raise ValueError("Cannot advance turn when there are no players.")

        for _ in game.players:
            game.current_player_index = (game.current_player_index + 1) % len(game.players)
            next_player = game.players[game.current_player_index]
            if game.is_player_active(next_player):
                game.current_turn = Turn(current_player=next_player)
                return next_player

        raise ValueError("Cannot advance turn because no active players remain.")

    def _start_timer_for_turn_player(self, game: "Game", player: "Player") -> None:
        """Start the timer for the current player when the game is active."""
        if game.phase in {GamePhase.IN_PROGRESS, GamePhase.FINAL_ROUND}:
            game.timer_manager.switch_to_player(player)