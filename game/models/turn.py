"""Turn model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from game.enums import TurnActionType

if TYPE_CHECKING:
    from game.models.player import Player


@dataclass(slots=True)
class Turn:
    current_player: "Player"
    action_taken: TurnActionType = TurnActionType.NONE

    def can_claim_route(self) -> bool:
        return self.action_taken == TurnActionType.NONE

    def mark_action_taken(self, action: TurnActionType) -> None:
        self.action_taken = action
