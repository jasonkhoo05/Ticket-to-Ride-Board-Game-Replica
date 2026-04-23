"""Enum types shared across the application."""

from enum import Enum, auto


class GamePhase(Enum):
    SETUP = auto()
    IN_PROGRESS = auto()
    FINAL_ROUND = auto()
    FINISHED = auto()


class TurnActionType(Enum):
    NONE = auto()
    DRAW_TRAIN_CARD = auto()
    DRAW_DESTINATION_TICKETS = auto()
    CLAIM_ROUTE = auto()


class CardColour(Enum):
    RED = auto()
    BLUE = auto()
    GREEN = auto()
    YELLOW = auto()
    BLACK = auto()
    WHITE = auto()
    ORANGE = auto()
    PURPLE = auto()
    LOCOMOTIVE = auto()


class CardColourOrGray(Enum):
    RED = auto()
    BLUE = auto()
    GREEN = auto()
    YELLOW = auto()
    BLACK = auto()
    WHITE = auto()
    ORANGE = auto()
    PURPLE = auto()
    GRAY = auto()
