"""Enum types shared across the application."""

from enum import Enum, auto


class GamePhase(Enum):
    """
    Represents the current phase of the game.

    The phase controls which actions are available and how the game advances
    through setup, normal play, final round, and finished states.

    Values:
        SETUP: Initial destination ticket selection is in progress.
        IN_PROGRESS: Normal player turns are being played.
        FINAL_ROUND: The end-game countdown has started.
        FINISHED: The game has ended and a winner has been determined.
    """

    SETUP = auto()
    IN_PROGRESS = auto()
    FINAL_ROUND = auto()
    FINISHED = auto()


class TurnActionType(Enum):
    """
    Represents the action taken during a player's turn.

    A turn starts with no action taken. Once the player draws cards, draws
    destination tickets, or claims a route, the turn uses that action type to
    enforce turn rules.

    Values:
        NONE: No turn action has been taken yet.
        DRAW_TRAIN_CARD: The player is using the train-card draw action.
        DRAW_DESTINATION_TICKETS: The player is resolving destination tickets.
        CLAIM_ROUTE: The player claimed a route this turn.
    """

    NONE = auto()
    DRAW_TRAIN_CARD = auto()
    DRAW_DESTINATION_TICKETS = auto()
    CLAIM_ROUTE = auto()


class Colour(Enum):
    """
    Represents colours used by train cards and route requirements.

    Regular colours can appear on both cards and routes. Gray is used for
    flexible route requirements, while locomotive is used for wild train cards.

    Values:
        RED: Red train card or route colour.
        BLUE: Blue train card or route colour.
        GREEN: Green train card or route colour.
        YELLOW: Yellow train card or route colour.
        BLACK: Black train card or route colour.
        WHITE: White train card or route colour.
        ORANGE: Orange train card or route colour.
        PINK: Pink train card or route colour.
        GRAY: Flexible route colour decided by the selected cards.
        LOCOMOTIVE: Wild train card colour.
    """

    RED = auto()
    BLUE = auto()
    GREEN = auto()
    YELLOW = auto()
    BLACK = auto()
    WHITE = auto()
    ORANGE = auto()
    PINK = auto()
    GRAY = auto()
    LOCOMOTIVE = auto()

class TimerStatus(Enum):
    """
    Represents the current state of a player's countdown timer.

    READY means the timer has not started yet. RUNNING means it is
    counting down. PAUSED means the timer is stopped but still has time
    left. EXPIRED means the player has no time remaining.
    """

    READY = auto()
    RUNNING = auto()
    PAUSED = auto()
    EXPIRED = auto()

class MoneyStatus(Enum):
    """
    Represents the state of a player's money account.

    ACTIVE means the player still has money available. BANKRUPT means the
    player's balance has reached zero or below and the player has lost.
    """

    ACTIVE = auto()
    BANKRUPT = auto()
