"""Board layout metadata used by the UI renderer."""

from __future__ import annotations

from dataclasses import dataclass, field

from game.models.city import City


@dataclass(frozen=True, slots=True)
class BoardLayout:
    width: int
    height: int
    city_positions: dict[str, tuple[int, int]] = field(default_factory=dict)

    def get_city_position(self, city: City) -> tuple[int, int]:
        return self.city_positions[city.name]

    def get_scaled_city_position(
        self,
        city: City,
        canvas_width: int,
        canvas_height: int,
    ) -> tuple[float, float]:
        x, y = self.get_city_position(city)
        scale_x = canvas_width / self.width
        scale_y = canvas_height / self.height
        return x * scale_x, y * scale_y
