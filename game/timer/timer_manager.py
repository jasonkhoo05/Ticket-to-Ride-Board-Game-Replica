"""Service for managing all player timers."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from game.timer.player_timer import PlayerTimer

if TYPE_CHECKING:
    from game.models.player import Player


def _player_key(player: "Player") -> str:
    """Return the dictionary key used to store a player's timer."""
    return player.name


@dataclass(slots=True)
class TimerManager:
    """Coordinate the countdown timers for all players.

    Attributes:
        timers (dict[str, PlayerTimer]): Player timers keyed by player name.
        active_player (Player | None): The player whose timer is running.
        timer_limit_seconds (int): The starting time for each player.
    """

    timers: dict[str, PlayerTimer] = field(default_factory=dict)
    active_player: "Player | None" = None
    timer_limit_seconds: int = 15 * 60

    @classmethod
    def create_for_players(
        cls,
        players: list["Player"],
        timer_limit_seconds: int = 15 * 60,
    ) -> "TimerManager":
        """Create a timer manager with one timer for each player.

        Args:
            players (list[Player]): The players that need countdown timers.
            timer_limit_seconds (int): The starting time for every player.

        Returns:
            TimerManager: A manager containing one PlayerTimer per player.
        """
        timers = {
            _player_key(player): PlayerTimer(player, timer_limit_seconds)
            for player in players
        }
        return cls(
            timers=timers,
            active_player=None,
            timer_limit_seconds=timer_limit_seconds,
        )

    def start_timer_for(self, player: "Player") -> None:
        """Start the timer for the given player.

        Args:
            player (Player): The player whose timer should start.
        """
        timer = self.get_timer_for(player)
        self.active_player = player
        timer.start()

    def pause_current_timer(self) -> None:
        """Pause the currently running timer, if one exists."""
        if self.active_player is None:
            return

        self.get_timer_for(self.active_player).pause()
        self.active_player = None

    def switch_to_player(self, player: "Player") -> None:
        """Pause the current timer and start another player's timer.

        Args:
            player (Player): The player whose timer should run next.
        """
        if self.active_player is not player:
            self.pause_current_timer()

        self.start_timer_for(player)

    def tick(self) -> None:
        """Advance the active timer by one second."""
        if self.active_player is None:
            return

        self.get_timer_for(self.active_player).tick()

    def get_timer_for(self, player: "Player") -> PlayerTimer:
        """Return the timer that belongs to the given player.

        Args:
            player (Player): The player whose timer should be returned.

        Returns:
            PlayerTimer: The timer owned by the player.

        Raises:
            KeyError: If no timer exists for the player.
        """
        return self.timers[_player_key(player)]

    def get_all_timers(self) -> list[PlayerTimer]:
        """Return every player timer in display order.

        Returns:
            list[PlayerTimer]: The timers managed by this manager.
        """
        return list(self.timers.values())

    def get_losing_player(self) -> "Player | None":
        """Return the first player whose timer has expired.

        Returns:
            Player | None: The player who has run out of time, or None if all
            players still have time remaining.
        """
        for timer in self.timers.values():
            if timer.has_expired():
                return timer.player
        return None