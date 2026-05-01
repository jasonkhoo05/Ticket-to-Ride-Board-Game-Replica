"""
Provides the public domain model classes used by the game package.

This module collects the core gameplay model classes, including the board,
cities, routes, players, scoring marker, turn, and overall game state. The
__all__ list defines which model classes are intended to be imported when this
package is used by other parts of the system.
"""

from .board import Board
from .city import City
from .game import Game
from .player import Player
from .route import Route
from .scoring_marker import ScoringMarker
from .turn import Turn

__all__ = ["Board", "City", "Game", "Player", "Route", "ScoringMarker", "Turn"]
