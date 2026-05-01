"""City model used as route endpoints on the game board."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class City:
    """Represent a city on the game board.

    Attributes:
        name: The name of the city.
    """
    name: str
