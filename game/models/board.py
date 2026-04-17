"""Board model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game.models.city import City
    from game.models.route import Route


@dataclass(slots=True)
class Board:
    cities: list["City"] = field(default_factory=list)
    routes: list["Route"] = field(default_factory=list)
