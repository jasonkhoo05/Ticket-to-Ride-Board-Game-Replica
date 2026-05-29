"""Board view for rendering and selecting routes on the Tkinter canvas."""

from __future__ import annotations

import math
import tkinter as tk
from collections.abc import Callable
from pathlib import Path
from tkinter import ttk

from game.enums import Colour

BACKGROUND_MAP_PATH = Path(__file__).resolve().parent.parent / "assets" / "backgroundmap.png"

BOARD_BACKGROUND = "#efe6d3"
BOARD_BORDER = "#7a6548"
BOARD_BORDER_WIDTH = 2
CITY_FILL = "#f8f1df"
CITY_OUTLINE = "#3b3126"
CITY_LABEL_COLOUR = "#2b2118"
CITY_LABEL_BACKGROUND = BOARD_BACKGROUND
CITY_LABEL_BACKGROUND_OUTLINE = "#d8c7a8"
CITY_LABEL_PADDING = 3.0
CITY_RADIUS = 7.0
ROUTE_CITY_PADDING = CITY_RADIUS + 10.0
ROUTE_OUTLINE = "#5b4632"
ROUTE_HALO = "#ffffff"
ROUTE_HALO_WIDTH = 2.0
CLAIMED_ROUTE_COLOUR = "#ff0000"
SELECTED_ROUTE_OUTLINE = "#d4af37"
SELECTED_ROUTE_HALO_WIDTH = 5.0
ROUTE_HIT_DISTANCE = 24.0
FERRY_ICON_FILL = "#111111"
FERRY_ICON_MAX_LENGTH = 26.0
FERRY_ICON_MIN_LENGTH = 14.0
FERRY_ICON_MAX_HEIGHT = 9.0

ROUTE_COLOURS = {
    Colour.RED: "#d64545",
    Colour.BLUE: "#2f80ed",
    Colour.GREEN: "#3a9d5d",
    Colour.YELLOW: "#ffd400",
    Colour.BLACK: "#2d2d2d",
    Colour.WHITE: "#f7f2e7",
    Colour.ORANGE: "#df7f2a",
    Colour.PINK: "#c85ca8",
    Colour.GRAY: "#858585",
}


class BoardView:
    """Render the board, ferry icons, and route selection on a Tkinter canvas."""

    def __init__(
        self,
        parent: ttk.Frame,
        game,
        board_layout,
        selected_route_index: tk.IntVar,
        city_font,
        on_route_selected: Callable[[], None],
    ) -> None:
        """Create the board canvas and bind board-specific UI events.

        Args:
            parent (ttk.Frame): The parent panel that contains the board.
            game: The current game model.
            board_layout: Converts city positions into canvas coordinates.
            selected_route_index (tk.IntVar): Shared selected route index.
            city_font: Font used for city labels.
            on_route_selected (Callable[[], None]): Callback run after a
                route is selected.
        """
        self.game = game
        self.board_layout = board_layout
        self.selected_route_index = selected_route_index
        self.city_font = city_font
        self.on_route_selected = on_route_selected
        self.background_image = self._load_background_image()

        self.canvas = tk.Canvas(parent, bg=BOARD_BACKGROUND, highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda _event: self.draw())
        self.canvas.bind("<Button-1>", self._handle_canvas_click)

    def draw(self) -> None:
        """Redraw the full board canvas."""
        self.canvas.delete("all")
        width = max(self.canvas.winfo_width(), 1)
        height = max(self.canvas.winfo_height(), 1)
        route_offsets = self._route_parallel_offsets()

        if self.background_image is not None:
            self.canvas.create_image(
                width / 2,
                height / 2,
                image=self.background_image,
                anchor=tk.CENTER,
            )

        for index, route in enumerate(self.game.board.routes):
            x1, y1 = self.board_layout.get_scaled_city_position(route.city_a, width, height)
            x2, y2 = self.board_layout.get_scaled_city_position(route.city_b, width, height)
            self._draw_route_segments(
                x1,
                y1,
                x2,
                y2,
                route.length,
                required_locomotives=self._required_locomotive_count(route),
                fill_colour=self._route_colour(route),
                is_selected=index == self.selected_route_index.get(),
                parallel_offset=route_offsets.get(id(route), 0.0),
            )

        for city in self.game.board.cities:
            x, y = self.board_layout.get_scaled_city_position(city, width, height)
            self.canvas.create_oval(
                x - CITY_RADIUS,
                y - CITY_RADIUS,
                x + CITY_RADIUS,
                y + CITY_RADIUS,
                fill=CITY_FILL,
                outline=CITY_OUTLINE,
                width=1,
            )
            label = self.canvas.create_text(
                x,
                y + 20,
                text=city.name,
                fill=CITY_LABEL_COLOUR,
                font=self.city_font,
            )
            label_bounds = self.canvas.bbox(label)
            if label_bounds is not None:
                label_background = self.canvas.create_rectangle(
                    label_bounds[0] - CITY_LABEL_PADDING,
                    label_bounds[1] - CITY_LABEL_PADDING,
                    label_bounds[2] + CITY_LABEL_PADDING,
                    label_bounds[3] + CITY_LABEL_PADDING,
                    fill=CITY_LABEL_BACKGROUND,
                    outline=CITY_LABEL_BACKGROUND_OUTLINE,
                    width=1,
                )
                self.canvas.tag_lower(label_background, label)

        self.canvas.create_rectangle(
            BOARD_BORDER_WIDTH / 2,
            BOARD_BORDER_WIDTH / 2,
            width - BOARD_BORDER_WIDTH / 2,
            height - BOARD_BORDER_WIDTH / 2,
            outline=BOARD_BORDER,
            width=BOARD_BORDER_WIDTH,
        )

    def _handle_canvas_click(self, event: tk.Event) -> None:
        """Select the closest route to a mouse click.

        Args:
            event (tk.Event): The Tkinter mouse click event.
        """
        closest_index = self._find_route_index_at(event.x, event.y)
        if closest_index is None:
            return

        self.selected_route_index.set(closest_index)
        self.on_route_selected()

    def _find_route_index_at(self, x: float, y: float) -> int | None:
        """Return the route index closest to the given canvas position.

        Args:
            x (float): The clicked x coordinate.
            y (float): The clicked y coordinate.

        Returns:
            int | None: The closest route index, or None when no route is close
            enough to the click.
        """
        width = max(self.canvas.winfo_width(), 1)
        height = max(self.canvas.winfo_height(), 1)
        closest_index = 0
        closest_distance = float("inf")
        route_offsets = self._route_parallel_offsets()

        for index, route in enumerate(self.game.board.routes):
            x1, y1 = self.board_layout.get_scaled_city_position(route.city_a, width, height)
            x2, y2 = self.board_layout.get_scaled_city_position(route.city_b, width, height)
            distance = self._distance_to_segment(
                x,
                y,
                x1,
                y1,
                x2,
                y2,
                parallel_offset=route_offsets.get(id(route), 0.0),
            )
            if distance < closest_distance:
                closest_distance = distance
                closest_index = index

        if closest_distance <= ROUTE_HIT_DISTANCE:
            return closest_index
        return None

    def _draw_route_segments(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        length: int,
        *,
        required_locomotives: int = 0,
        fill_colour: str,
        is_selected: bool,
        parallel_offset: float = 0.0,
    ) -> None:
        """Draw one route as rectangular train segments."""
        dx = x2 - x1
        dy = y2 - y1
        distance = math.hypot(dx, dy)
        if distance == 0:
            return

        unit_x = dx / distance
        unit_y = dy / distance

        start_x = x1 + unit_x * ROUTE_CITY_PADDING
        start_y = y1 + unit_y * ROUTE_CITY_PADDING
        end_x = x2 - unit_x * ROUTE_CITY_PADDING
        end_y = y2 - unit_y * ROUTE_CITY_PADDING

        usable_dx = end_x - start_x
        usable_dy = end_y - start_y
        usable_distance = math.hypot(usable_dx, usable_dy)
        if usable_distance == 0:
            return

        gap = min(8.0, max(3.0, usable_distance * 0.03))
        segment_length = max(12.0, (usable_distance - gap * (length - 1)) / length)
        perpendicular_x = -unit_y
        perpendicular_y = unit_x
        start_x += perpendicular_x * parallel_offset
        start_y += perpendicular_y * parallel_offset

        locomotive_segment_indexes = self._locomotive_segment_indexes(
            length,
            required_locomotives,
        )

        for index in range(length):
            offset = index * (segment_length + gap)
            segment_start_x = start_x + unit_x * offset
            segment_start_y = start_y + unit_y * offset
            segment_end_x = segment_start_x + unit_x * segment_length
            segment_end_y = segment_start_y + unit_y * segment_length

            self._draw_single_segment(
                segment_start_x,
                segment_start_y,
                segment_end_x,
                segment_end_y,
                perpendicular_x,
                perpendicular_y,
                fill_colour=fill_colour,
                is_selected=is_selected,
            )

            if index in locomotive_segment_indexes:
                self._draw_locomotive_icon(
                    (segment_start_x + segment_end_x) / 2.0,
                    (segment_start_y + segment_end_y) / 2.0,
                    unit_x,
                    unit_y,
                    perpendicular_x,
                    perpendicular_y,
                    segment_length,
                )

    def _draw_single_segment(
        self,
        start_x: float,
        start_y: float,
        end_x: float,
        end_y: float,
        perpendicular_x: float,
        perpendicular_y: float,
        *,
        fill_colour: str,
        is_selected: bool,
    ) -> None:
        """Draw one rectangular segment of a route."""
        segment_half_width = 5.0
        halo_half_width = segment_half_width + ROUTE_HALO_WIDTH
        selected_halo_half_width = segment_half_width + SELECTED_ROUTE_HALO_WIDTH
        outline = SELECTED_ROUTE_OUTLINE if is_selected else ROUTE_OUTLINE

        points = self._segment_polygon_points(
            start_x,
            start_y,
            end_x,
            end_y,
            perpendicular_x,
            perpendicular_y,
            segment_half_width,
        )
        halo_points = self._segment_polygon_points(
            start_x,
            start_y,
            end_x,
            end_y,
            perpendicular_x,
            perpendicular_y,
            halo_half_width,
        )

        if is_selected:
            selected_halo_points = self._segment_polygon_points(
                start_x,
                start_y,
                end_x,
                end_y,
                perpendicular_x,
                perpendicular_y,
                selected_halo_half_width,
            )
            self.canvas.create_polygon(
                selected_halo_points,
                fill=SELECTED_ROUTE_OUTLINE,
                outline=SELECTED_ROUTE_OUTLINE,
                width=1,
            )

        self.canvas.create_polygon(
            halo_points,
            fill=ROUTE_HALO,
            outline=ROUTE_HALO,
            width=1,
        )
        self.canvas.create_polygon(points, fill=fill_colour, outline=outline, width=1)

    def _draw_locomotive_icon(
        self,
        center_x: float,
        center_y: float,
        unit_x: float,
        unit_y: float,
        perpendicular_x: float,
        perpendicular_y: float,
        segment_length: float,
    ) -> None:
        """Draw a small Locomotive icon inside one ferry route space."""
        icon_length = min(
            FERRY_ICON_MAX_LENGTH,
            max(FERRY_ICON_MIN_LENGTH, segment_length * 0.58),
        )
        icon_height = min(FERRY_ICON_MAX_HEIGHT, max(6.0, segment_length * 0.25))

        self._draw_oriented_polygon(
            center_x,
            center_y,
            unit_x,
            unit_y,
            perpendicular_x,
            perpendicular_y,
            [
                (-0.45 * icon_length, -0.05 * icon_height),
                (0.30 * icon_length, -0.05 * icon_height),
                (0.43 * icon_length, 0.22 * icon_height),
                (-0.45 * icon_length, 0.22 * icon_height),
            ],
            fill=FERRY_ICON_FILL,
        )

        self._draw_oriented_polygon(
            center_x,
            center_y,
            unit_x,
            unit_y,
            perpendicular_x,
            perpendicular_y,
            [
                (-0.38 * icon_length, -0.48 * icon_height),
                (-0.08 * icon_length, -0.48 * icon_height),
                (-0.08 * icon_length, -0.05 * icon_height),
                (-0.38 * icon_length, -0.05 * icon_height),
            ],
            fill=FERRY_ICON_FILL,
        )

        self._draw_oriented_polygon(
            center_x,
            center_y,
            unit_x,
            unit_y,
            perpendicular_x,
            perpendicular_y,
            [
                (0.10 * icon_length, -0.38 * icon_height),
                (0.23 * icon_length, -0.38 * icon_height),
                (0.23 * icon_length, -0.05 * icon_height),
                (0.10 * icon_length, -0.05 * icon_height),
            ],
            fill=FERRY_ICON_FILL,
        )

        wheel_radius = max(1.6, min(2.6, icon_height * 0.24))
        for local_x in (-0.28 * icon_length, 0.0, 0.25 * icon_length):
            wheel_x, wheel_y = self._local_to_canvas_point(
                center_x,
                center_y,
                unit_x,
                unit_y,
                perpendicular_x,
                perpendicular_y,
                local_x,
                0.34 * icon_height,
            )
            self.canvas.create_oval(
                wheel_x - wheel_radius,
                wheel_y - wheel_radius,
                wheel_x + wheel_radius,
                wheel_y + wheel_radius,
                fill=FERRY_ICON_FILL,
                outline=FERRY_ICON_FILL,
            )

    def _draw_oriented_polygon(
        self,
        center_x: float,
        center_y: float,
        unit_x: float,
        unit_y: float,
        perpendicular_x: float,
        perpendicular_y: float,
        local_points: list[tuple[float, float]],
        *,
        fill: str,
    ) -> None:
        """Draw a polygon using points relative to a route segment."""
        points: list[float] = []

        for local_x, local_y in local_points:
            canvas_x, canvas_y = self._local_to_canvas_point(
                center_x,
                center_y,
                unit_x,
                unit_y,
                perpendicular_x,
                perpendicular_y,
                local_x,
                local_y,
            )
            points.extend([canvas_x, canvas_y])

        self.canvas.create_polygon(points, fill=fill, outline=fill, width=1)

    def _local_to_canvas_point(
        self,
        center_x: float,
        center_y: float,
        unit_x: float,
        unit_y: float,
        perpendicular_x: float,
        perpendicular_y: float,
        local_x: float,
        local_y: float,
    ) -> tuple[float, float]:
        """Convert a local route-space point into a canvas coordinate."""
        return (
            center_x + unit_x * local_x + perpendicular_x * local_y,
            center_y + unit_y * local_x + perpendicular_y * local_y,
        )

    def _locomotive_segment_indexes(
        self,
        route_length: int,
        required_locomotives: int,
    ) -> set[int]:
        """Return route segment indexes that should display Locomotive icons."""
        required_locomotives = max(0, min(route_length, required_locomotives))
        if required_locomotives == 0:
            return set()

        start_index = max(0, (route_length - required_locomotives) // 2)
        return set(range(start_index, start_index + required_locomotives))

    def _required_locomotive_count(self, route) -> int:
        """Return how many Locomotive icons should be drawn on a route."""
        claim_rule = getattr(route, "claim_rule", None)
        required_locomotives = getattr(claim_rule, "required_locomotives", 0)
        return max(0, min(route.length, int(required_locomotives)))

    def _segment_polygon_points(
        self,
        start_x: float,
        start_y: float,
        end_x: float,
        end_y: float,
        perpendicular_x: float,
        perpendicular_y: float,
        half_width: float,
    ) -> list[float]:
        """Return polygon points for one rectangular route segment."""
        return [
            start_x + perpendicular_x * half_width,
            start_y + perpendicular_y * half_width,
            end_x + perpendicular_x * half_width,
            end_y + perpendicular_y * half_width,
            end_x - perpendicular_x * half_width,
            end_y - perpendicular_y * half_width,
            start_x - perpendicular_x * half_width,
            start_y - perpendicular_y * half_width,
        ]

    def _distance_to_segment(
        self,
        px: float,
        py: float,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        *,
        parallel_offset: float = 0.0,
    ) -> float:
        """Calculate the distance from a point to a route segment."""
        dx = x2 - x1
        dy = y2 - y1
        if dx == 0 and dy == 0:
            return math.hypot(px - x1, py - y1)

        distance = math.hypot(dx, dy)
        perpendicular_x = -dy / distance
        perpendicular_y = dx / distance
        x1 += perpendicular_x * parallel_offset
        y1 += perpendicular_y * parallel_offset
        x2 += perpendicular_x * parallel_offset
        y2 += perpendicular_y * parallel_offset
        dx = x2 - x1
        dy = y2 - y1

        t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
        nearest_x = x1 + t * dx
        nearest_y = y1 + t * dy
        return math.hypot(px - nearest_x, py - nearest_y)

    def _route_parallel_offsets(self) -> dict[int, float]:
        """Calculate drawing offsets for parallel routes."""
        route_indexes = {id(route): index for index, route in enumerate(self.game.board.routes)}
        offsets: dict[int, float] = {}

        for index, route in enumerate(self.game.board.routes):
            parallel_route = route.parallel_route
            if parallel_route is None:
                continue

            parallel_index = route_indexes.get(id(parallel_route))
            if parallel_index is None:
                continue

            parallel_offset = 5.0 + (ROUTE_HALO_WIDTH / 2.0)
            offsets[id(route)] = -parallel_offset if index < parallel_index else parallel_offset

        return offsets

    def _route_colour(self, route) -> str:
        """Return the display colour for a route."""
        if route.claimed_by is not None:
            return CLAIMED_ROUTE_COLOUR
        return ROUTE_COLOURS[route.colour_requirement]

    def _load_background_image(self) -> tk.PhotoImage | None:
        """Load the board background image, if available."""
        if not BACKGROUND_MAP_PATH.exists():
            return None
        return tk.PhotoImage(file=str(BACKGROUND_MAP_PATH))
