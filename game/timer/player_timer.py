"""Player countdown timer model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from game.enums import TimerStatus

if TYPE_CHECKING:
    from game.models.player import Player


@dataclass(slots=True)
class PlayerTimer:
    """Track the remaining time for one player.

    Attributes:
        player (Player): The player that owns this timer.
        initial_seconds (int): The starting amount of time in seconds.
        remaining_seconds (int): The amount of time left in seconds.
        is_running (bool): Whether this timer is currently counting down.
        status (TimerStatus): The current state of this timer.
    """

    player: "Player"
    initial_seconds: int
    remaining_seconds: int = field(init=False)
    is_running: bool = False
    status: TimerStatus = TimerStatus.READY

    def __post_init__(self) -> None:
        """Initialise the remaining time from the configured time limit."""
        self.remaining_seconds = max(0, self.initial_seconds)
        if self.remaining_seconds == 0:
            self.status = TimerStatus.EXPIRED

    def start(self) -> None:
        """Start or resume the timer if it still has time remaining."""
        if self.has_expired():
            self.status = TimerStatus.EXPIRED
            self.is_running = False
            return

        self.is_running = True
        self.status = TimerStatus.RUNNING

    def pause(self) -> None:
        """Pause the timer without changing the remaining time."""
        if self.has_expired():
            self.status = TimerStatus.EXPIRED
        else:
            self.status = TimerStatus.PAUSED
        self.is_running = False

    def tick(self) -> None:
        """Reduce the timer by one second when it is running."""
        if not self.is_running or self.has_expired():
            return

        self.remaining_seconds = max(0, self.remaining_seconds - 1)
        if self.remaining_seconds == 0:
            self.is_running = False
            self.status = TimerStatus.EXPIRED

    def has_expired(self) -> bool:
        """Check whether the timer has run out.

        Returns:
            bool: True if no time remains, otherwise False.
        """
        return self.remaining_seconds <= 0 or self.status == TimerStatus.EXPIRED

    def get_formatted_time(self) -> str:
        """Return the remaining time in MM:SS format.

        Returns:
            str: The formatted remaining time.
        """
        minutes, seconds = divmod(max(0, self.remaining_seconds), 60)
        return f"{minutes:02d}:{seconds:02d}"