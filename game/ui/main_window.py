"""Main Tkinter application window."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from game import config
from game.cards.destination_ticket_card import DestinationTicketCard
from game.cards.destination_ticket_deck import DestinationTicketDeck
from game.cards.locomotive_card import LocomotiveCard
from game.cards.train_car_card import TrainCarCard
from game.enums import CardColour, CardColourOrGray, GamePhase, TurnActionType
from game.models.city import City
from game.models.game import Game
from game.models.player import Player
from game.models.route import Route
from game.models.turn import Turn


CITY_POSITIONS = {
    "London": (130, 130),
    "Oxford": (320, 220),
    "Bristol": (130, 360),
    "Bath": (320, 420),
    "Cardiff": (520, 340),
    "Swansea": (720, 230),
}

ROUTE_COLOURS = {
    CardColourOrGray.BLUE: "#2f80ed",
    CardColourOrGray.RED: "#d64545",
    CardColourOrGray.GREEN: "#3a9d5d",
    CardColourOrGray.YELLOW: "#c79617",
    CardColourOrGray.BLACK: "#2d2d2d",
    CardColourOrGray.WHITE: "#d8d8d8",
    CardColourOrGray.ORANGE: "#df7f2a",
    CardColourOrGray.PINK: "#c85ca8",
    CardColourOrGray.GRAY: "#858585",
}


class MainWindow:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title(config.APP_TITLE)
        self.root.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.root.minsize(1080, 720)

        self.game = self._create_demo_game()
        self.selected_route_index = tk.IntVar(value=0)
        self.selected_colour = tk.StringVar(value=CardColour.BLUE.name)
        self.status_text = tk.StringVar(value="Choose a route and matching cards to claim it.")
        self.card_vars: list[tk.BooleanVar] = []
        self.ticket_vars: list[tk.BooleanVar] = []

        self._build_layout()
        self._refresh_all()

    def _create_demo_game(self) -> Game:
        cities = {name: City(name) for name in CITY_POSITIONS}
        routes = [
            Route(3, CardColourOrGray.BLUE, cities["London"], cities["Oxford"]),
            Route(2, CardColourOrGray.RED, cities["Oxford"], cities["Bath"]),
            Route(4, CardColourOrGray.GRAY, cities["Bristol"], cities["Cardiff"]),
            Route(3, CardColourOrGray.GREEN, cities["Cardiff"], cities["Swansea"]),
        ]

        player = Player(name="Jason")
        player.hand.extend(
            [
                TrainCarCard(CardColour.BLUE),
                TrainCarCard(CardColour.BLUE),
                LocomotiveCard(),
                TrainCarCard(CardColour.RED),
                TrainCarCard(CardColour.RED),
                TrainCarCard(CardColour.GREEN),
                TrainCarCard(CardColour.GREEN),
                TrainCarCard(CardColour.GREEN),
                TrainCarCard(CardColour.YELLOW),
            ]
        )
        other_player = Player(name="Ian")

        tickets = DestinationTicketDeck(
            cards=[
                DestinationTicketCard(cities["London"], cities["Bath"], 5),
                DestinationTicketCard(cities["Bristol"], cities["Swansea"], 7),
                DestinationTicketCard(cities["Oxford"], cities["Cardiff"], 4),
                DestinationTicketCard(cities["London"], cities["Cardiff"], 8),
                DestinationTicketCard(cities["Bath"], cities["Swansea"], 6),
            ]
        )

        game = Game(
            players=[player, other_player],
            destination_ticket_deck=tickets,
            phase=GamePhase.IN_PROGRESS,
        )
        game.board.cities = list(cities.values())
        game.board.routes = routes
        game.current_turn = Turn(current_player=player)
        return game

    def _build_layout(self) -> None:
        container = ttk.Frame(self.root, padding=16)
        container.pack(fill=tk.BOTH, expand=True)

        header = ttk.Frame(container, padding=(0, 0, 0, 12))
        header.pack(fill=tk.X)

        ttk.Label(header, text=config.APP_TITLE, font=("Segoe UI", 20, "bold")).pack(anchor=tk.W)
        ttk.Label(header, textvariable=self.status_text).pack(anchor=tk.W)

        content = ttk.Frame(container)
        content.pack(fill=tk.BOTH, expand=True)
        content.columnconfigure(0, weight=3)
        content.columnconfigure(1, weight=2)
        content.rowconfigure(0, weight=1)

        self.board_panel = self._create_panel(content, "Board", 0, 0)
        self.sidebar_panel = self._create_panel(content, "Player Actions", 0, 1)

        self.canvas = tk.Canvas(self.board_panel, bg="#f6f4ee", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda _event: self._draw_board())
        self.canvas.bind("<Button-1>", self._handle_canvas_click)

        self.player_summary = ttk.LabelFrame(self.sidebar_panel, text="Current Player", padding=12)
        self.player_summary.pack(fill=tk.X, pady=(0, 12))
        self.player_text = tk.StringVar()
        ttk.Label(self.player_summary, textvariable=self.player_text).pack(anchor=tk.W)

        self.route_section = ttk.LabelFrame(self.sidebar_panel, text="Claim Route", padding=12)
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
        self.card_options_frame.pack(fill=tk.X, pady=(4, 8))
        self.claim_button = ttk.Button(self.route_section, text="Claim selected route", command=self._claim_route)
        self.claim_button.pack(fill=tk.X)

        self.ticket_section = ttk.LabelFrame(self.sidebar_panel, text="Destination Tickets", padding=12)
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
            self.sidebar_panel,
            text="End turn",
            command=self._end_turn,
        )
        self.end_turn_button.pack(fill=tk.X)

    def _create_panel(self, parent: ttk.Frame, title: str, row: int, column: int) -> ttk.LabelFrame:
        panel = ttk.LabelFrame(parent, text=title, padding=12)
        panel.grid(row=row, column=column, sticky="nsew", padx=(0, 12) if column == 0 else 0)
        return panel

    def _refresh_all(self) -> None:
        self._refresh_player_summary()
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
            f"Score: {player.scoring_marker.score}\n"
            f"Trains: {player.remaining_train_pieces}\n"
            f"Claimed routes: {claimed_count}\n"
            f"Destination tickets: {ticket_count}\n"
            f"Turn action: {action}"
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
        for child in self.card_options_frame.winfo_children():
            child.destroy()

        self.card_vars = []
        for index, card in enumerate(self._current_player().hand):
            var = tk.BooleanVar(value=False)
            self.card_vars.append(var)
            ttk.Checkbutton(
                self.card_options_frame,
                text=f"{index + 1}. {self._card_label(card)}",
                variable=var,
            ).pack(anchor=tk.W)

    def _refresh_ticket_options(self) -> None:
        for child in self.pending_tickets_frame.winfo_children():
            child.destroy()

        self.ticket_vars = []
        pending = self._pending_destination_tickets()
        if pending:
            ttk.Label(self.pending_tickets_frame, text="Select at least one ticket to keep.").pack(anchor=tk.W)
            for ticket in pending:
                var = tk.BooleanVar(value=True)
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

        self.claim_button.configure(state=tk.NORMAL if can_take_action else tk.DISABLED)
        self.draw_tickets_button.configure(
            state=tk.NORMAL if self.game.can_draw_destination_tickets(self._current_player()) else tk.DISABLED
        )
        self.confirm_tickets_button.configure(state=tk.NORMAL if can_confirm else tk.DISABLED)
        self.end_turn_button.configure(state=tk.DISABLED if pending else tk.NORMAL)

    def _draw_board(self) -> None:
        if not hasattr(self, "canvas"):
            return

        self.canvas.delete("all")
        width = max(self.canvas.winfo_width(), 1)
        height = max(self.canvas.winfo_height(), 1)
        scale_x = width / 850
        scale_y = height / 520

        def point(city: City) -> tuple[float, float]:
            x, y = CITY_POSITIONS[city.name]
            return x * scale_x, y * scale_y

        for index, route in enumerate(self.game.board.routes):
            x1, y1 = point(route.city_a)
            x2, y2 = point(route.city_b)
            colour = "#4f7f4f" if route.claimed_by else ROUTE_COLOURS[route.colour_requirement]
            width_px = 10 if index == self.selected_route_index.get() else 7
            self.canvas.create_line(x1, y1, x2, y2, width=width_px, fill=colour, capstyle=tk.ROUND)
            mid_x = (x1 + x2) / 2
            mid_y = (y1 + y2) / 2
            self.canvas.create_text(mid_x, mid_y - 14, text=str(route.length), fill="#1f1f1f")

        for city in self.game.board.cities:
            x, y = point(city)
            self.canvas.create_oval(x - 12, y - 12, x + 12, y + 12, fill="#fffaf0", outline="#282828", width=2)
            self.canvas.create_text(x, y + 26, text=city.name, fill="#1f1f1f")

    def _handle_canvas_click(self, event: tk.Event) -> None:
        width = max(self.canvas.winfo_width(), 1)
        height = max(self.canvas.winfo_height(), 1)
        scale_x = width / 850
        scale_y = height / 520
        closest_index = 0
        closest_distance = float("inf")

        for index, route in enumerate(self.game.board.routes):
            x1, y1 = CITY_POSITIONS[route.city_a.name]
            x2, y2 = CITY_POSITIONS[route.city_b.name]
            distance = self._distance_to_segment(
                event.x,
                event.y,
                x1 * scale_x,
                y1 * scale_y,
                x2 * scale_x,
                y2 * scale_y,
            )
            if distance < closest_distance:
                closest_distance = distance
                closest_index = index

        if closest_distance <= 24:
            self.selected_route_index.set(closest_index)
            self._draw_board()

    def _claim_route(self) -> None:
        player = self._current_player()
        route = self.game.board.routes[self.selected_route_index.get()]
        chosen_cards = [
            card for card, var in zip(player.hand, self.card_vars, strict=False) if var.get()
        ]
        chosen_colour = CardColour[self.selected_colour.get()]

        if self.game.claim_route(player, route, chosen_cards, chosen_colour):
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
            self.game.confirm_destination_ticket_choice(player, drawn, kept)
        except ValueError as error:
            messagebox.showwarning("Tickets not kept", str(error))
            return

        self.status_text.set(f"{player.name} kept {len(kept)} destination ticket(s).")
        self._refresh_all()

    def _end_turn(self) -> None:
        if self._pending_destination_tickets():
            messagebox.showwarning("Finish ticket choice", "Choose which destination tickets to keep first.")
            return

        self.game.current_player_index = (self.game.current_player_index + 1) % len(self.game.players)
        self.game.current_turn = Turn(current_player=self._current_player())
        self.status_text.set(f"{self._current_player().name}'s turn.")
        self._refresh_all()

    def _current_player(self) -> Player:
        return self.game.players[self.game.current_player_index]

    def _pending_destination_tickets(self) -> list[DestinationTicketCard]:
        if self.game.current_turn is None:
            return []
        return list(self.game.current_turn.pending_destination_tickets)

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
