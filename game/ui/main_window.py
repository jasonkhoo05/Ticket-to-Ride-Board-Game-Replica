"""Main Tkinter application window."""

from __future__ import annotations

import math
import tkinter as tk
import tkinter.font as tkfont
from tkinter import messagebox, ttk

from game import config
from game.cards.destination_ticket_card import DestinationTicketCard
from game.cards.train_car_card import TrainCarCard
from game.enums import CardColour, CardColourOrGray, GamePhase, TurnActionType
from game.factories.demo_game_factory import DemoGameFactory
from game.models.player import Player

ROUTE_COLOURS = {
    CardColourOrGray.BLUE: "#2f80ed",
    CardColourOrGray.RED: "#d64545",
    CardColourOrGray.GREEN: "#3a9d5d",
    CardColourOrGray.YELLOW: "#c79617",
    CardColourOrGray.BLACK: "#2d2d2d",
    CardColourOrGray.WHITE: "#d8d8d8",
    CardColourOrGray.ORANGE: "#df7f2a",
    CardColourOrGray.PURPLE: "#c85ca8",
    CardColourOrGray.GRAY: "#858585",
}

BOARD_BACKGROUND = "#efe6d3"
CITY_FILL = "#f8f1df"
CITY_OUTLINE = "#3b3126"
CITY_LABEL_COLOUR = "#2b2118"
ROUTE_OUTLINE = "#4a3b2b"
SELECTED_ROUTE_OUTLINE = "#d4af37"
TRAIN_CARD_COLOURS = {
    CardColour.BLUE: ("#d9ebff", "#2f80ed", "#12355b"),
    CardColour.RED: ("#ffe0e0", "#d64545", "#5e1d1d"),
    CardColour.GREEN: ("#def5e5", "#3a9d5d", "#1f4f30"),
    CardColour.YELLOW: ("#fff1bf", "#c79617", "#5c460d"),
    CardColour.BLACK: ("#d8d8d8", "#2d2d2d", "#111111"),
    CardColour.WHITE: ("#ffffff", "#b8b8b8", "#3b3126"),
    CardColour.ORANGE: ("#ffe6d1", "#df7f2a", "#6b3c12"),
    CardColour.PURPLE: ("#f1dcff", "#9b59b6", "#432252"),
    CardColour.LOCOMOTIVE: ("#fff4d8", "#d4af37", "#5f4b10"),
}


class MainWindow:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title(config.APP_TITLE)
        self.root.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.root.minsize(1400, 840)

        demo_setup = DemoGameFactory().create()
        self.game = demo_setup.game
        self.board_layout = demo_setup.board_layout
        self.selected_route_index = tk.IntVar(value=0)
        self.selected_colour = tk.StringVar(value=CardColour.BLUE.name)
        self.status_text = tk.StringVar(value="Choose a route and matching cards to claim it.")
        self.card_vars: list[tk.BooleanVar] = []
        self.selected_hand_indices: set[int] = set()
        self.ticket_vars: list[tk.BooleanVar] = []
        self.train_market_text = tk.StringVar()

        self._configure_styles()
        self._build_layout()
        self._refresh_all()
        if self.game.phase == GamePhase.SETUP:
            self.status_text.set(
                f"Setup: {self._current_player().name} must keep at least "
                f"{self.game.initial_destination_ticket_minimum_keep} destination tickets."
            )

    def _configure_styles(self) -> None:
        city_font = tkfont.nametofont("TkDefaultFont").copy()
        city_font.configure(size=9, weight="bold")
        self.city_font = city_font

    def _build_layout(self) -> None:
        container = ttk.Frame(self.root, padding=16)
        container.pack(fill=tk.BOTH, expand=True)

        content = ttk.Frame(container)
        content.pack(fill=tk.BOTH, expand=True)
        content.columnconfigure(0, weight=7)
        content.columnconfigure(1, weight=3)
        content.rowconfigure(0, weight=1)

        self.board_panel = self._create_panel(content, "Board", 0, 0)
        self.sidebar_panel = self._create_panel(content, "Player Actions", 0, 1)

        self.canvas = tk.Canvas(self.board_panel, bg=BOARD_BACKGROUND, highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda _event: self._draw_board())
        self.canvas.bind("<Button-1>", self._handle_canvas_click)

        self.sidebar_canvas = tk.Canvas(self.sidebar_panel, highlightthickness=0, borderwidth=0)
        self.sidebar_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.sidebar_scrollbar = ttk.Scrollbar(
            self.sidebar_panel,
            orient=tk.VERTICAL,
            command=self.sidebar_canvas.yview,
        )
        self.sidebar_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.sidebar_canvas.configure(yscrollcommand=self.sidebar_scrollbar.set)

        self.sidebar_content = ttk.Frame(self.sidebar_canvas)
        self.sidebar_window_id = self.sidebar_canvas.create_window(
            (0, 0),
            window=self.sidebar_content,
            anchor="nw",
        )
        self.sidebar_content.bind("<Configure>", self._on_sidebar_content_configure)
        self.sidebar_canvas.bind("<Configure>", self._on_sidebar_canvas_configure)
        self.sidebar_canvas.bind("<Enter>", self._bind_sidebar_mousewheel)
        self.sidebar_canvas.bind("<Leave>", self._unbind_sidebar_mousewheel)

        self.player_summary = ttk.LabelFrame(self.sidebar_content, text="Current Player", padding=12)
        self.player_summary.pack(fill=tk.X, pady=(0, 12))
        self.player_text = tk.StringVar()
        ttk.Label(self.player_summary, textvariable=self.player_text).pack(anchor=tk.W)

        self.train_cards_section = ttk.LabelFrame(self.sidebar_content, text="Train Car Cards", padding=12)
        self.train_cards_section.pack(fill=tk.X, pady=(0, 12))
        ttk.Label(self.train_cards_section, textvariable=self.train_market_text, justify=tk.LEFT).pack(anchor=tk.W)
        self.blind_draw_button = ttk.Button(
            self.train_cards_section,
            text="Draw blind card",
            command=self._draw_blind_train_card,
        )
        self.blind_draw_button.pack(fill=tk.X, pady=(8, 8))
        self.face_up_cards_frame = ttk.Frame(self.train_cards_section)
        self.face_up_cards_frame.pack(fill=tk.X)

        self.route_section = ttk.LabelFrame(self.sidebar_content, text="Claim Route", padding=12)
        self.route_section.pack(fill=tk.BOTH, expand=True, pady=(0, 12))
        self.route_options_frame = ttk.Frame(self.route_section)
        self.route_options_frame.pack(fill=tk.X)

        colour_row = ttk.Frame(self.route_section)
        colour_row.pack(fill=tk.X, pady=(8, 8))
        ttk.Label(colour_row, text="Chosen colour").pack(side=tk.LEFT)
        colour_values = [colour.name for colour in CardColour if colour != CardColour.LOCOMOTIVE]
        ttk.Combobox(
            colour_row,
            textvariable=self.selected_colour,
            values=colour_values,
            state="readonly",
            width=14,
        ).pack(side=tk.RIGHT)

        ttk.Label(self.route_section, text="Cards to spend").pack(anchor=tk.W)
        self.card_options_frame = ttk.Frame(self.route_section)
        self.card_options_frame.pack(fill=tk.BOTH, expand=True, pady=(4, 8))
        self.card_options_frame.columnconfigure(0, weight=1)
        self.card_options_frame.rowconfigure(0, weight=1)

        self.hand_canvas = tk.Canvas(self.card_options_frame, height=180, highlightthickness=0, borderwidth=0)
        self.hand_canvas.grid(row=0, column=0, sticky="nsew")
        self.hand_scrollbar = ttk.Scrollbar(
            self.card_options_frame,
            orient=tk.VERTICAL,
            command=self.hand_canvas.yview,
        )
        self.hand_scrollbar.grid(row=0, column=1, sticky="ns")
        self.hand_canvas.configure(yscrollcommand=self.hand_scrollbar.set)

        self.hand_cards_frame = ttk.Frame(self.hand_canvas)
        self.hand_window_id = self.hand_canvas.create_window(
            (0, 0),
            window=self.hand_cards_frame,
            anchor="nw",
        )
        self.hand_cards_frame.bind("<Configure>", self._on_hand_cards_configure)
        self.hand_canvas.bind("<Configure>", self._on_hand_canvas_configure)
        self.claim_button = ttk.Button(self.route_section, text="Claim selected route", command=self._claim_route)
        self.claim_button.pack(fill=tk.X)

        self.ticket_section = ttk.LabelFrame(self.sidebar_content, text="Destination Tickets", padding=12)
        self.ticket_section.pack(fill=tk.BOTH, expand=True, pady=(0, 12))
        self.draw_tickets_button = ttk.Button(
            self.ticket_section,
            text="Draw destination tickets",
            command=self._draw_destination_tickets,
        )
        self.draw_tickets_button.pack(fill=tk.X)
        self.pending_tickets_frame = ttk.Frame(self.ticket_section)
        self.pending_tickets_frame.pack(fill=tk.X, pady=(8, 8))
        self.confirm_tickets_button = ttk.Button(
            self.ticket_section,
            text="Keep selected tickets",
            command=self._confirm_destination_tickets,
        )
        self.confirm_tickets_button.pack(fill=tk.X)

        self.end_turn_button = ttk.Button(
            self.sidebar_content,
            text="End turn",
            command=self._end_turn,
        )
        self.end_turn_button.pack(fill=tk.X)

    def _create_panel(self, parent: ttk.Frame, title: str, row: int, column: int) -> ttk.LabelFrame:
        panel = ttk.LabelFrame(parent, text=title, padding=12)
        panel.grid(row=row, column=column, sticky="nsew", padx=(0, 12) if column == 0 else 0)
        return panel

    def _on_sidebar_content_configure(self, _event: tk.Event) -> None:
        self.sidebar_canvas.configure(scrollregion=self.sidebar_canvas.bbox("all"))

    def _on_sidebar_canvas_configure(self, event: tk.Event) -> None:
        self.sidebar_canvas.itemconfigure(self.sidebar_window_id, width=event.width)

    def _bind_sidebar_mousewheel(self, _event: tk.Event) -> None:
        self.root.bind_all("<MouseWheel>", self._on_sidebar_mousewheel)

    def _unbind_sidebar_mousewheel(self, _event: tk.Event) -> None:
        self.root.unbind_all("<MouseWheel>")

    def _on_sidebar_mousewheel(self, event: tk.Event) -> None:
        if self.sidebar_canvas.winfo_height() >= self.sidebar_content.winfo_reqheight():
            return
        self.sidebar_canvas.yview_scroll(int(-event.delta / 120), "units")

    def _refresh_all(self) -> None:
        self._refresh_player_summary()
        self._refresh_train_market()
        self._refresh_route_options()
        self._refresh_card_options()
        self._refresh_ticket_options()
        self._refresh_buttons()
        self._draw_board()

    def _refresh_player_summary(self) -> None:
        player = self._current_player()
        ticket_count = len(player.destination_tickets)
        claimed_count = len(player.claimed_routes)
        action = self.game.current_turn.action_taken.name if self.game.current_turn else "NONE"
        self.player_text.set(
            f"{player.name}\n"
            f"Phase: {self.game.phase.name}\n"
            f"Pieces: {player.piece_colour.name.title() if player.piece_colour else 'Unassigned'}\n"
            f"Score: {player.scoring_marker.score}\n"
            f"Trains: {player.remaining_train_pieces}\n"
            f"Claimed routes: {claimed_count}\n"
            f"Destination tickets: {ticket_count}\n"
            f"Turn action: {action}"
        )

    def _refresh_train_market(self) -> None:
        face_up_cards = self.game.train_car_deck.face_up_cards
        self.train_market_text.set(
            f"Draw pile: {self.game.train_car_deck.remaining_count()}\n"
            f"Discard pile: {len(self.game.train_car_deck.discard_pile)}"
        )

        for child in self.face_up_cards_frame.winfo_children():
            child.destroy()

        can_draw_train_cards = self._can_draw_train_cards()
        for index, card in enumerate(face_up_cards):
            self._create_market_card(
                self.face_up_cards_frame,
                index,
                card,
                enabled=can_draw_train_cards,
            )

    def _refresh_route_options(self) -> None:
        for child in self.route_options_frame.winfo_children():
            child.destroy()

        for index, route in enumerate(self.game.board.routes):
            claimed = f" - claimed by {route.claimed_by.name}" if route.claimed_by else ""
            text = (
                f"{route.city_a.name} to {route.city_b.name} "
                f"({route.length}, {route.colour_requirement.name}){claimed}"
            )
            ttk.Radiobutton(
                self.route_options_frame,
                text=text,
                variable=self.selected_route_index,
                value=index,
            ).pack(anchor=tk.W, pady=1)

    def _refresh_card_options(self) -> None:
        for child in self.hand_cards_frame.winfo_children():
            child.destroy()

        self.card_vars = []
        for index, card in enumerate(self._current_player().hand):
            var = tk.BooleanVar(value=index in self.selected_hand_indices)
            self.card_vars.append(var)
            self._create_hand_card(self.hand_cards_frame, index, card, var)

        self._update_hand_scrollregion()

    def _refresh_ticket_options(self) -> None:
        for child in self.pending_tickets_frame.winfo_children():
            child.destroy()

        self.ticket_vars = []
        pending = self._pending_destination_tickets()
        if pending:
            minimum_keep = 2 if self.game.phase == GamePhase.SETUP else 1
            ttk.Label(
                self.pending_tickets_frame,
                text=f"Select at least {minimum_keep} ticket(s) to keep.",
            ).pack(anchor=tk.W)
            for ticket in pending:
                default_selected = True if self.game.phase != GamePhase.SETUP else len(self.ticket_vars) < minimum_keep
                var = tk.BooleanVar(value=default_selected)
                self.ticket_vars.append(var)
                ttk.Checkbutton(
                    self.pending_tickets_frame,
                    text=self._ticket_label(ticket),
                    variable=var,
                ).pack(anchor=tk.W)
        else:
            tickets = self._current_player().destination_tickets
            if tickets:
                ttk.Label(self.pending_tickets_frame, text="Kept tickets").pack(anchor=tk.W)
                for ticket in tickets:
                    ttk.Label(self.pending_tickets_frame, text=self._ticket_label(ticket)).pack(anchor=tk.W)
            else:
                ttk.Label(self.pending_tickets_frame, text="No destination tickets kept yet.").pack(anchor=tk.W)

    def _refresh_buttons(self) -> None:
        turn = self.game.current_turn
        pending = bool(self._pending_destination_tickets())
        can_take_action = turn is not None and turn.action_taken == TurnActionType.NONE
        can_confirm = pending
        in_setup = self.game.phase == GamePhase.SETUP

        self.claim_button.configure(state=tk.NORMAL if can_take_action and not in_setup else tk.DISABLED)
        self.draw_tickets_button.configure(
            state=tk.NORMAL
            if not in_setup and self.game.can_draw_destination_tickets(self._current_player())
            else tk.DISABLED
        )
        self.confirm_tickets_button.configure(state=tk.NORMAL if can_confirm else tk.DISABLED)
        can_end_turn = (
            not pending
            and not in_setup
            and self.game.phase != GamePhase.FINISHED
            and (
                turn is None
                or turn.action_taken != TurnActionType.DRAW_TRAIN_CARD
            )
        )
        self.end_turn_button.configure(state=tk.NORMAL if can_end_turn else tk.DISABLED)
        self.blind_draw_button.configure(state=tk.NORMAL if self._can_draw_train_cards() else tk.DISABLED)

    def _create_hand_card(
        self,
        parent: ttk.Frame,
        index: int,
        card: TrainCarCard,
        selected_var: tk.BooleanVar,
    ) -> None:
        fill, border, text_colour = TRAIN_CARD_COLOURS[card.colour]
        is_selected = selected_var.get()
        row = index // 3
        column = index % 3

        card_frame = tk.Frame(
            parent,
            bg=fill,
            bd=3 if is_selected else 2,
            relief=tk.SOLID,
            highlightbackground=SELECTED_ROUTE_OUTLINE if is_selected else border,
            highlightcolor=SELECTED_ROUTE_OUTLINE if is_selected else border,
            highlightthickness=2 if is_selected else 1,
            cursor="hand2",
            padx=8,
            pady=8,
        )
        card_frame.grid(row=row, column=column, sticky="nsew", padx=4, pady=4)
        parent.columnconfigure(column, weight=1)

        number_label = tk.Label(
            card_frame,
            text=f"#{index + 1}",
            bg=fill,
            fg=text_colour,
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        )
        number_label.pack(fill=tk.X)
        name_label = tk.Label(
            card_frame,
            text=self._card_label(card),
            bg=fill,
            fg=text_colour,
            font=("Segoe UI", 10, "bold"),
            anchor="center",
            justify=tk.CENTER,
            wraplength=90,
            height=2,
        )
        name_label.pack(fill=tk.BOTH, expand=True, pady=(6, 4))
        state_label = tk.Label(
            card_frame,
            text="Selected" if is_selected else "Click to use",
            bg=fill,
            fg=text_colour,
            font=("Segoe UI", 8),
        )
        state_label.pack(fill=tk.X)

        for widget in (card_frame, number_label, name_label, state_label):
            widget.bind("<Button-1>", lambda _event, idx=index: self._toggle_hand_card(idx))

    def _create_market_card(
        self,
        parent: ttk.Frame,
        index: int,
        card: TrainCarCard,
        *,
        enabled: bool,
    ) -> None:
        fill, border, text_colour = TRAIN_CARD_COLOURS[card.colour]
        display_fill = fill if enabled else "#e5e1d8"
        display_border = border if enabled else "#9a9388"
        display_text = text_colour if enabled else "#6f675c"
        row = index // 2
        column = index % 2

        card_frame = tk.Frame(
            parent,
            bg=display_fill,
            bd=2,
            relief=tk.SOLID,
            highlightbackground=display_border,
            highlightcolor=display_border,
            highlightthickness=1,
            cursor="hand2" if enabled else "arrow",
            padx=8,
            pady=8,
        )
        card_frame.grid(row=row, column=column, sticky="nsew", padx=4, pady=4)
        parent.columnconfigure(column, weight=1)

        number_label = tk.Label(
            card_frame,
            text=f"Face-up #{index + 1}",
            bg=display_fill,
            fg=display_text,
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        )
        number_label.pack(fill=tk.X)
        name_label = tk.Label(
            card_frame,
            text=self._card_label(card),
            bg=display_fill,
            fg=display_text,
            font=("Segoe UI", 10, "bold"),
            anchor="center",
            justify=tk.CENTER,
            wraplength=110,
            height=2,
        )
        name_label.pack(fill=tk.BOTH, expand=True, pady=(6, 4))
        action_label = tk.Label(
            card_frame,
            text="Click to draw" if enabled else "Unavailable",
            bg=display_fill,
            fg=display_text,
            font=("Segoe UI", 8),
        )
        action_label.pack(fill=tk.X)

        if enabled:
            for widget in (card_frame, number_label, name_label, action_label):
                widget.bind("<Button-1>", lambda _event, idx=index: self._draw_face_up_train_card(idx))

    def _toggle_hand_card(self, index: int) -> None:
        if index >= len(self.card_vars):
            return
        if index in self.selected_hand_indices:
            self.selected_hand_indices.remove(index)
        else:
            self.selected_hand_indices.add(index)
        self._refresh_card_options()

    def _on_hand_cards_configure(self, _event: tk.Event) -> None:
        self._update_hand_scrollregion()

    def _on_hand_canvas_configure(self, event: tk.Event) -> None:
        self.hand_canvas.itemconfigure(self.hand_window_id, width=event.width)

    def _update_hand_scrollregion(self) -> None:
        self.hand_canvas.configure(scrollregion=self.hand_canvas.bbox("all"))

    def _draw_board(self) -> None:
        if not hasattr(self, "canvas"):
            return

        self.canvas.delete("all")
        width = max(self.canvas.winfo_width(), 1)
        height = max(self.canvas.winfo_height(), 1)

        for index, route in enumerate(self.game.board.routes):
            x1, y1 = self.board_layout.get_scaled_city_position(route.city_a, width, height)
            x2, y2 = self.board_layout.get_scaled_city_position(route.city_b, width, height)
            colour = "#4f7f4f" if route.claimed_by else ROUTE_COLOURS[route.colour_requirement]
            self._draw_route_segments(
                x1,
                y1,
                x2,
                y2,
                route.length,
                fill_colour=colour,
                is_selected=index == self.selected_route_index.get(),
            )

        for city in self.game.board.cities:
            x, y = self.board_layout.get_scaled_city_position(city, width, height)
            self.canvas.create_oval(
                x - 7,
                y - 7,
                x + 7,
                y + 7,
                fill=CITY_FILL,
                outline=CITY_OUTLINE,
                width=1,
            )
            self.canvas.create_text(
                x,
                y + 20,
                text=city.name,
                fill=CITY_LABEL_COLOUR,
                font=self.city_font,
            )

    def _handle_canvas_click(self, event: tk.Event) -> None:
        width = max(self.canvas.winfo_width(), 1)
        height = max(self.canvas.winfo_height(), 1)
        closest_index = 0
        closest_distance = float("inf")

        for index, route in enumerate(self.game.board.routes):
            x1, y1 = self.board_layout.get_scaled_city_position(route.city_a, width, height)
            x2, y2 = self.board_layout.get_scaled_city_position(route.city_b, width, height)
            distance = self._distance_to_segment(
                event.x,
                event.y,
                x1,
                y1,
                x2,
                y2,
            )
            if distance < closest_distance:
                closest_distance = distance
                closest_index = index

        if closest_distance <= 24:
            self.selected_route_index.set(closest_index)
            self._draw_board()

    def _draw_route_segments(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        length: int,
        *,
        fill_colour: str,
        is_selected: bool,
    ) -> None:
        dx = x2 - x1
        dy = y2 - y1
        distance = math.hypot(dx, dy)
        if distance == 0:
            return

        unit_x = dx / distance
        unit_y = dy / distance

        city_padding = 14
        start_x = x1 + unit_x * city_padding
        start_y = y1 + unit_y * city_padding
        end_x = x2 - unit_x * city_padding
        end_y = y2 - unit_y * city_padding

        usable_dx = end_x - start_x
        usable_dy = end_y - start_y
        usable_distance = math.hypot(usable_dx, usable_dy)
        if usable_distance == 0:
            return

        gap = min(8.0, max(3.0, usable_distance * 0.03))
        segment_length = max(12.0, (usable_distance - gap * (length - 1)) / length)
        perpendicular_x = -unit_y
        perpendicular_y = unit_x
        segment_half_width = 5.0
        outline = SELECTED_ROUTE_OUTLINE if is_selected else ROUTE_OUTLINE
        outline_width = 2 if is_selected else 1

        for index in range(length):
            offset = index * (segment_length + gap)
            segment_start_x = start_x + unit_x * offset
            segment_start_y = start_y + unit_y * offset
            segment_end_x = segment_start_x + unit_x * segment_length
            segment_end_y = segment_start_y + unit_y * segment_length

            points = [
                segment_start_x + perpendicular_x * segment_half_width,
                segment_start_y + perpendicular_y * segment_half_width,
                segment_end_x + perpendicular_x * segment_half_width,
                segment_end_y + perpendicular_y * segment_half_width,
                segment_end_x - perpendicular_x * segment_half_width,
                segment_end_y - perpendicular_y * segment_half_width,
                segment_start_x - perpendicular_x * segment_half_width,
                segment_start_y - perpendicular_y * segment_half_width,
            ]
            self.canvas.create_polygon(
                points,
                fill=fill_colour,
                outline=outline,
                width=outline_width,
            )

    def _claim_route(self) -> None:
        player = self._current_player()
        route = self.game.board.routes[self.selected_route_index.get()]
        chosen_cards = [
            card for card, var in zip(player.hand, self.card_vars, strict=False) if var.get()
        ]
        chosen_colour = CardColour[self.selected_colour.get()]

        if self.game.claim_route(player, route, chosen_cards, chosen_colour):
            self.selected_hand_indices.clear()
            self.status_text.set(f"{player.name} claimed {route.city_a.name} to {route.city_b.name}.")
            self._refresh_all()
            return

        messagebox.showwarning(
            "Route not claimed",
            "Select an available route and exactly enough matching cards for its length.",
        )

    def _draw_destination_tickets(self) -> None:
        drawn = self.game.draw_destination_tickets(self._current_player())
        if not drawn:
            messagebox.showinfo("No tickets drawn", "Destination tickets cannot be drawn right now.")
            return

        self.status_text.set(f"Drew {len(drawn)} destination tickets. Choose which ones to keep.")
        self._refresh_all()

    def _confirm_destination_tickets(self) -> None:
        player = self._current_player()
        drawn = self._pending_destination_tickets()
        kept = [ticket for ticket, var in zip(drawn, self.ticket_vars, strict=False) if var.get()]

        try:
            if self.game.phase == GamePhase.SETUP:
                current_player_name = player.name
                self.game.confirm_initial_destination_ticket_choice(player, kept)
                if self.game.phase == GamePhase.SETUP:
                    self.status_text.set(
                        f"{current_player_name} finished setup. "
                        f"{self._current_player().name} must choose starting tickets."
                    )
                else:
                    self.status_text.set(f"Setup complete. {self._current_player().name}'s turn.")
            else:
                self.game.confirm_destination_ticket_choice(player, drawn, kept)
                self.status_text.set(f"{player.name} kept {len(kept)} destination ticket(s).")
        except ValueError as error:
            messagebox.showwarning("Tickets not kept", str(error))
            return

        self._refresh_all()

    def _end_turn(self) -> None:
        try:
            summary = self.game.end_turn()
        except ValueError as error:
            messagebox.showwarning("Turn not ended", str(error))
            return

        self.selected_hand_indices.clear()
        self.status_text.set(self._turn_summary_message(summary))
        self._refresh_all()

    def _draw_blind_train_card(self) -> None:
        self._draw_train_car_card()

    def _draw_face_up_train_card(self, face_up_index: int) -> None:
        self._draw_train_car_card(face_up_index)

    def _draw_train_car_card(self, face_up_index: int | None = None) -> None:
        player = self._current_player()
        previous_player_name = player.name
        card = self.game.draw_train_car_card(player, face_up_index)
        if card is None:
            messagebox.showinfo(
                "Train card not drawn",
                "That train card draw is not allowed right now.",
            )
            return

        drawn_label = self._card_label(card)
        self.selected_hand_indices.clear()
        summary = self.game.last_turn_summary
        if summary is not None:
            self.status_text.set(
                f"{previous_player_name} drew {drawn_label}. {self._turn_summary_message(summary)}"
            )
        else:
            remaining_draws = max(0, 2 - self.game.current_turn.drawn_train_cards_count)
            self.status_text.set(
                f"{previous_player_name} drew {drawn_label}. "
                f"{remaining_draws} train card draw(s) remaining this turn."
            )
        self._refresh_all()

    def _current_player(self) -> Player:
        return self.game.players[self.game.current_player_index]

    def _pending_destination_tickets(self) -> list[DestinationTicketCard]:
        if self.game.current_turn is None:
            return []
        return list(self.game.current_turn.pending_destination_tickets)

    def _can_draw_train_cards(self) -> bool:
        if self.game.phase != GamePhase.IN_PROGRESS or self.game.current_turn is None:
            return False
        return self.game.current_turn.can_draw_train_car_cards()

    def _turn_summary_message(self, summary: dict[str, object]) -> str:
        if bool(summary.get("game_finished")):
            winner = summary.get("winner")
            winner_name = winner.name if isinstance(winner, Player) else "Unknown player"
            return f"Game over. {winner_name} wins."

        next_player = summary.get("next_player")
        if not isinstance(next_player, Player):
            return "Turn ended."

        if bool(summary.get("final_round_started")):
            return f"Final round begins. {next_player.name}'s turn."

        return f"{next_player.name}'s turn."

    def _card_label(self, card: TrainCarCard) -> str:
        return "Locomotive" if card.colour == CardColour.LOCOMOTIVE else card.colour.name.title()

    def _ticket_label(self, ticket: DestinationTicketCard) -> str:
        return f"{ticket.from_city.name} to {ticket.to_city.name} ({ticket.points} pts)"

    def _distance_to_segment(
        self,
        px: float,
        py: float,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
    ) -> float:
        dx = x2 - x1
        dy = y2 - y1
        if dx == 0 and dy == 0:
            return ((px - x1) ** 2 + (py - y1) ** 2) ** 0.5

        t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
        nearest_x = x1 + t * dx
        nearest_y = y1 + t * dy
        return ((px - nearest_x) ** 2 + (py - nearest_y) ** 2) ** 0.5

    def run(self) -> None:
        self.root.mainloop()
