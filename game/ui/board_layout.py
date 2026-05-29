"""Board layout metadata used by the UI renderer."""

from __future__ import annotations

from dataclasses import dataclass, field

from game.models.city import City


@dataclass(frozen=True, slots=True)
class BoardLayout:
    """
    Stores board coordinate metadata for the UI.

    The layout records the original board dimensions and the unscaled city
    coordinates used by the demo map. It provides helpers for retrieving raw
    positions and scaling them to the current canvas size.

    Attributes:
        width (int): The reference board width used by stored coordinates.
        height (int): The reference board height used by stored coordinates.
        city_positions (dict[str, tuple[int, int]]): City names mapped to
            unscaled board coordinates.
    """

    width: int
    height: int
    city_positions: dict[str, tuple[int, int]] = field(default_factory=dict)

    def get_city_position(self, city: City) -> tuple[int, int]:
        """
        Return the original layout position for a city.

        Args:
            city (City): The city whose stored position is being requested.

        Returns:
            tuple[int, int]: The city's x and y coordinates in layout space.
        """
        return self.city_positions[city.name]

    def get_scaled_city_position(
        self,
        city: City,
        canvas_width: int,
        canvas_height: int,
    ) -> tuple[float, float]:
        """
        Return the city position scaled to the current canvas size.

        Args:
            city (City): The city whose position is being scaled.
            canvas_width (int): The current board canvas width.
            canvas_height (int): The current board canvas height.

        Returns:
            tuple[float, float]: The scaled x and y coordinates for the city.
        """
        x, y = self.get_city_position(city)
        scale_x = canvas_width / self.width
        scale_y = canvas_height / self.height
        return x * scale_x, y * scale_y
