"""Main Tkinter application window."""

from __future__ import annotations

import math
import tkinter as tk
import tkinter.font as tkfont
from pathlib import Path
from tkinter import messagebox, ttk

from game import config
from game.cards.destination_ticket_card import DestinationTicketCard
from game.cards.train_car_card import TrainCarCard
from game.enums import Colour, GamePhase, TurnActionType
from game.factories.demo_game_factory import DemoGameFactory
from game.models.player import Player
from game.ui.board_view import BoardView
from game.ui.timer_display_panel import TimerDisplayPanel
from game.ui.money_display_panel import MoneyDisplayPanel

BACKGROUND_MAP_PATH = Path(__file__).resolve().parent.parent / "assets" / "backgroundmap.png"
TRAIN_CARD_ASSET_DIR = Path(__file__).resolve().parent.parent / "assets" / "train_cards"
TRAIN_CARD_IMAGE_SLOT_WIDTH = 112
TRAIN_CARD_IMAGE_SLOT_HEIGHT = 64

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
TRAIN_CARD_COLOURS = {
    Colour.BLUE: ("#d9ebff", "#2f80ed", "#12355b"),
    Colour.RED: ("#ffe0e0", "#d64545", "#5e1d1d"),
    Colour.GREEN: ("#def5e5", "#3a9d5d", "#1f4f30"),
    Colour.YELLOW: ("#fff7a8", "#ffd400", "#5c4a00"),
    Colour.BLACK: ("#d8d8d8", "#2d2d2d", "#111111"),
    Colour.WHITE: ("#ffffff", "#b8b8b8", "#3b3126"),
    Colour.ORANGE: ("#ffe6d1", "#df7f2a", "#6b3c12"),
    Colour.PINK: ("#f1dcff", "#9b59b6", "#432252"),
    Colour.LOCOMOTIVE: ("#fff4d8", "#d4af37", "#5f4b10"),
}
TRAIN_CARD_IMAGE_FILES = {
    Colour.BLACK: "black.png",
    Colour.BLUE: "blue.png",
    Colour.YELLOW: "yellow.png",
    Colour.GREEN: "green.png",
    Colour.LOCOMOTIVE: "locomotive.png",
    Colour.ORANGE: "orange.png",
    Colour.PINK: "pink.png",
}


class MainWindow:
    """
    Runs the Tkinter user interface for the game.

    The window owns the demo game state, renders the board and sidebar, and
    turns user actions such as drawing cards, claiming routes, and keeping
    destination tickets into calls on the game model. It also keeps the timer,
    money, ferry-route, and end-of-round economy displays in sync with the
    model.
    """

    def __init__(self) -> None:
        """
        Create the main window and initialise UI state.

        This method builds the demo game, creates Tkinter state variables,
        configures the window, constructs all widgets, and records the initial
        setup message.
        """
        self.root = tk.Tk()
        self.root.title(config.APP_TITLE)
        self.root.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.root.minsize(1400, 840)

        demo_setup = DemoGameFactory().create()
        self.game = demo_setup.game
        self.board_layout = demo_setup.board_layout
        self.selected_route_index = tk.IntVar(value=0)
        self.status_text = tk.StringVar(value="Choose a route and matching cards to claim it.")
        self.card_vars: list[tk.BooleanVar] = []
        self.selected_hand_indices: set[int] = set()
        self.ticket_vars: list[tk.BooleanVar] = []
        self.train_market_text = tk.StringVar()
        self.turn_player_text = tk.StringVar()
        self.turn_meta_text = tk.StringVar()
        self.selected_route_text = tk.StringVar()
        self.selected_route_meta_text = tk.StringVar()
        self.selected_route_status_text = tk.StringVar()
        self.claim_colour_text = tk.StringVar()
        self.claim_cards_text = tk.StringVar()
        self.turn_history: list[str] = []
        self.selected_pending_ticket_indices: set[int] = set()
        self.pending_ticket_count = 0
        self.train_card_images = self._load_train_card_images()
        self.timer_display_panel: TimerDisplayPanel | None = None
        self.timer_update_job_id: object | None = None
        self.money_display_panel: MoneyDisplayPanel | None = None

        self._configure_styles()
        self._build_layout()
        self._refresh_all()
        if self.game.phase == GamePhase.SETUP:
            setup_message = (
                f"Setup: {self._current_player().name} must keep at least "
                f"{self.game.initial_destination_ticket_minimum_keep} destination tickets."
            )
            self.status_text.set(setup_message)
            self._record_history(setup_message)
        else:
            self._record_history(f"{self._current_player().name}'s turn begins.")
        self._refresh_history()
        self.start_timer_loop()

    def _configure_styles(self) -> None:
        """
        Configure reusable Tkinter fonts and style values.

        The UI currently stores a bold city label font used by the board
        renderer.
        """
        city_font = tkfont.nametofont("TkDefaultFont").copy()
        city_font.configure(size=9, weight="bold")
        self.city_font = city_font

    def _build_layout(self) -> None:
        """
        Build the main board and sidebar widget layout.

        This method creates the board canvas, action sidebar, scrollable card
        areas, destination ticket controls, and turn control buttons.
        """
        container = ttk.Frame(self.root, padding=16)
        container.pack(fill=tk.BOTH, expand=True)

        content = ttk.Frame(container)
        content.pack(fill=tk.BOTH, expand=True)
        content.columnconfigure(0, weight=100)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        self.board_panel = self._create_panel(content, "Board", 0, 0)
        self.sidebar_panel = self._create_panel(content, "Player Actions", 0, 1)

        self.board_view = BoardView(
            self.board_panel,
            self.game,
            self.board_layout,
            self.selected_route_index,
            self.city_font,
            self._on_route_selected,
        )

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

        self.player_summary = ttk.LabelFrame(self.sidebar_content, text="Turn", padding=12)
        self.player_summary.pack(fill=tk.X, pady=(0, 12))
        ttk.Label(self.player_summary, textvariable=self.turn_player_text, font=("Segoe UI", 12, "bold")).pack(
            anchor=tk.W
        )
        ttk.Label(self.player_summary, textvariable=self.turn_meta_text, justify=tk.LEFT).pack(anchor=tk.W, pady=(2, 4))
        ttk.Label(self.player_summary, textvariable=self.status_text, wraplength=300, justify=tk.LEFT).pack(
            anchor=tk.W
        )

        self.timer_display_panel = TimerDisplayPanel(
            self.sidebar_content,
            self.game.timer_manager,
        )
        self.timer_display_panel.pack(fill=tk.X, pady=(0, 12))
        self.timer_display_panel.render_timers(self.game.players)

        self.money_display_panel = MoneyDisplayPanel(
            self.sidebar_content,
            self.game.economy_manager,
        )
        self.money_display_panel.pack(fill=tk.X, pady=(0, 12))
        self.money_display_panel.render_money_accounts(self.game.players)

        self.history_section = ttk.LabelFrame(self.sidebar_content, text="History", padding=12)
        self.history_section.pack(fill=tk.X, pady=(0, 12))
        self.history_frame = ttk.Frame(self.history_section)
        self.history_frame.pack(fill=tk.X)
        self.history_listbox = tk.Listbox(
            self.history_frame,
            height=5,
            activestyle="none",
            relief=tk.FLAT,
            highlightthickness=0,
        )
        self.history_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.history_scrollbar = ttk.Scrollbar(
            self.history_frame,
            orient=tk.VERTICAL,
            command=self.history_listbox.yview,
        )
        self.history_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.history_listbox.configure(yscrollcommand=self.history_scrollbar.set)

        self.train_cards_section = ttk.LabelFrame(self.sidebar_content, text="Transportation Cards", padding=12)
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

        self.route_section = ttk.LabelFrame(self.sidebar_content, text="Selected Route", padding=12)
        self.route_section.pack(fill=tk.X, pady=(0, 12))
        ttk.Label(self.route_section, textvariable=self.selected_route_text, font=("Segoe UI", 11, "bold")).pack(
            anchor=tk.W
        )
        ttk.Label(self.route_section, textvariable=self.selected_route_meta_text, justify=tk.LEFT).pack(
            anchor=tk.W, pady=(2, 4)
        )
        ttk.Label(self.route_section, textvariable=self.selected_route_status_text, wraplength=300, justify=tk.LEFT).pack(
            anchor=tk.W
        )

        self.claim_section = ttk.LabelFrame(self.sidebar_content, text="Claim Loadout", padding=12)
        self.claim_section.pack(fill=tk.BOTH, expand=True, pady=(0, 12))
        ttk.Label(self.claim_section, textvariable=self.claim_colour_text, justify=tk.LEFT).pack(anchor=tk.W)
        ttk.Label(self.claim_section, textvariable=self.claim_cards_text, justify=tk.LEFT, wraplength=300).pack(
            anchor=tk.W, pady=(2, 8)
        )
        self.card_options_frame = ttk.Frame(self.claim_section)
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
        self.claim_button = ttk.Button(self.claim_section, text="Claim selected route", command=self._claim_route)
        self.claim_button.pack(fill=tk.X)

        self.ticket_section = ttk.LabelFrame(self.sidebar_content, text="Destination Tickets", padding=12)
        self.ticket_section.pack(fill=tk.BOTH, expand=True, pady=(0, 12))
        self.draw_tickets_button = ttk.Button(
            self.ticket_section,
            text="Draw destination tickets",
            command=self._draw_destination_tickets,
        )
        self.draw_tickets_button.pack(fill=tk.X)
        self.ticket_hint_text = tk.StringVar()
        ttk.Label(self.ticket_section, textvariable=self.ticket_hint_text, justify=tk.LEFT, wraplength=300).pack(
            anchor=tk.W, pady=(8, 4)
        )
        self.pending_tickets_frame = ttk.Frame(self.ticket_section)
        self.pending_tickets_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 8))
        self.pending_tickets_frame.columnconfigure(0, weight=1)
        self.pending_tickets_frame.rowconfigure(0, weight=1)
        self.ticket_canvas = tk.Canvas(self.pending_tickets_frame, height=150, highlightthickness=0, borderwidth=0)
        self.ticket_canvas.grid(row=0, column=0, sticky="nsew")
        self.ticket_scrollbar = ttk.Scrollbar(
            self.pending_tickets_frame,
            orient=tk.HORIZONTAL,
            command=self.ticket_canvas.xview,
        )
        self.ticket_scrollbar.grid(row=1, column=0, sticky="ew")
        self.ticket_canvas.configure(xscrollcommand=self.ticket_scrollbar.set)
        self.ticket_cards_frame = ttk.Frame(self.ticket_canvas)
        self.ticket_window_id = self.ticket_canvas.create_window(
            (0, 0),
            window=self.ticket_cards_frame,
            anchor="nw",
        )
        self.ticket_cards_frame.bind("<Configure>", self._on_ticket_cards_configure)
        self.ticket_canvas.bind("<Configure>", self._on_ticket_canvas_configure)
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
        """
        Create a labelled frame in the main content grid.

        Args:
            parent (ttk.Frame): The parent grid container.
            title (str): The label shown on the frame.
            row (int): The grid row for the panel.
            column (int): The grid column for the panel.

        Returns:
            ttk.LabelFrame: The created panel frame.
        """
        panel = ttk.LabelFrame(parent, text=title, padding=12)
        panel.grid(row=row, column=column, sticky="nsew", padx=(0, 12) if column == 0 else 0)
        return panel

    def _on_sidebar_content_configure(self, _event: tk.Event) -> None:
        """
        Update the sidebar scroll area when its content size changes.

        Args:
            _event (tk.Event): The Tkinter configure event.
        """
        self.sidebar_canvas.configure(scrollregion=self.sidebar_canvas.bbox("all"))

    def _on_sidebar_canvas_configure(self, event: tk.Event) -> None:
        """
        Keep the sidebar content width matched to the canvas.

        Args:
            event (tk.Event): The configure event containing the canvas width.
        """
        self.sidebar_canvas.itemconfigure(self.sidebar_window_id, width=event.width)

    def _bind_sidebar_mousewheel(self, _event: tk.Event) -> None:
        """
        Bind mousewheel scrolling while the pointer is over the sidebar.

        Args:
            _event (tk.Event): The Tkinter enter event.
        """
        self.root.bind_all("<MouseWheel>", self._on_sidebar_mousewheel)

    def _unbind_sidebar_mousewheel(self, _event: tk.Event) -> None:
        """
        Remove sidebar mousewheel bindings when the pointer leaves.

        Args:
            _event (tk.Event): The Tkinter leave event.
        """
        self.root.unbind_all("<MouseWheel>")

    def _on_sidebar_mousewheel(self, event: tk.Event) -> None:
        """
        Scroll the sidebar canvas in response to mousewheel input.

        Args:
            event (tk.Event): The mousewheel event containing the scroll delta.
        """
        if self.sidebar_canvas.winfo_height() >= self.sidebar_content.winfo_reqheight():
            return
        self.sidebar_canvas.yview_scroll(int(-event.delta / 120), "units")

    def _refresh_all(self) -> None:
        """
        Refresh every dynamic UI section.

        This updates player details, card markets, route summaries, ticket
        controls, buttons, history, and the board canvas.
        """
        self._refresh_player_summary()
        self._refresh_timer_display()
        self._refresh_money_display()
        self._refresh_train_market()
        self._refresh_route_summary()
        self._refresh_card_options()
        self._refresh_ticket_options()
        self._refresh_history()
        self._refresh_buttons()
        self._draw_board()

    def _refresh_player_summary(self) -> None:
        """
        Refresh the current player's turn summary.

        The summary shows player name, piece colour, score, remaining train
        pieces, and kept destination ticket count.
        """
        player = self._current_player()
        self.turn_player_text.set(
            f"{player.name}  |  {player.piece_colour.name.title() if player.piece_colour else 'Unassigned'}"
        )
        self.turn_meta_text.set(
            f"Score {player.scoring_marker.score}    Buses {player.remaining_train_pieces}    "
            f"Tickets {len(player.destination_tickets)}    Money ${player.get_money_balance()}\n"
            f"Round {self.game.economy_manager.current_round}"
        )

    def _refresh_timer_display(self) -> None:
        """Refresh the visible player timer panel."""
        if self.timer_display_panel is not None:
            self.timer_display_panel.update_display()

    def _refresh_money_display(self) -> None:
        """Refresh the visible player money panel."""
        if self.money_display_panel is not None:
            self.money_display_panel.update_display(self._current_player())
        
    def start_timer_loop(self) -> None:
        """Start the repeating UI timer update loop."""
        if self.timer_update_job_id is not None:
            return

        self.timer_update_job_id = self.root.after(1000, self.update_timer_display)

    def update_timer_display(self) -> None:
        """Tick the active timer and refresh the visible timer labels."""
        self.timer_update_job_id = None

        if self.game.phase in {GamePhase.IN_PROGRESS, GamePhase.FINAL_ROUND}:
            self.game.timer_manager.tick()
            losing_player = self.game.timer_manager.get_losing_player()
            if losing_player is not None:
                self.handle_timer_timeout(losing_player)
                return

        self._refresh_timer_display()

        if self.game.phase != GamePhase.FINISHED:
            self.timer_update_job_id = self.root.after(1000, self.update_timer_display)

    def handle_timer_timeout(self, player: Player) -> None:
        """Handle a timer expiry in the UI.

        Args:
            player (Player): The player who ran out of time.
        """
        self.game.handle_timer_timeout(player)
        winner = self.game.winner
        winner_message = f" {winner.name} wins." if isinstance(winner, Player) else ""
        message = f"{player.name} ran out of time and loses the game.{winner_message}"
        self.status_text.set(message)
        self._record_history(message)

        if self.timer_display_panel is not None:
            self.timer_display_panel.update_display()
            self.timer_display_panel.show_timeout_message(player)

        self._refresh_buttons()
        self._refresh_history()
        self._draw_board()

    def _refresh_train_market(self) -> None:
        """
        Refresh the face-up train card market.

        This updates deck counts, clears old market widgets, and recreates each
        face-up train card as an interactive card when drawing is allowed.
        """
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

    def _refresh_route_summary(self) -> None:
        """
        Refresh the selected route details.

        This updates the sidebar route name, length, colour, claim status, and
        current claim hint based on the selected cards.
        """
        route = self._selected_route()
        if route is None:
            self.selected_route_text.set("No route selected")
            self.selected_route_meta_text.set("Click a route on the map to inspect it.")
            self.selected_route_status_text.set("")
            return

        route_colour = route.colour_requirement.name.title()
        self.selected_route_text.set(f"{route.city_a.name} -> {route.city_b.name}")
        claim_cost = route.economy_profile.get_claim_cost()
        income = route.economy_profile.get_income_per_round()
        self.selected_route_meta_text.set(
            f"Length {route.length}    Colour {route_colour}\n"
            f"Cost ${claim_cost}    Income ${income}/round"
        )
        if route.claimed_by is not None:
            self.selected_route_status_text.set(f"Claimed by {route.claimed_by.name}")
            return

        _, colour_note = self._derive_claim_colour()
        self.selected_route_status_text.set(colour_note)

    def _refresh_card_options(self) -> None:
        """
        Refresh selectable hand cards for route claims.

        This rebuilds the current player's hand card widgets, updates the
        selected-card summary, and recalculates the claim colour hint.
        """
        for child in self.hand_cards_frame.winfo_children():
            child.destroy()

        self.card_vars = []
        for index, card in enumerate(self._current_player().hand):
            var = tk.BooleanVar(value=index in self.selected_hand_indices)
            self.card_vars.append(var)
            self._create_hand_card(self.hand_cards_frame, index, card, var)

        chosen_cards = self._selected_hand_cards()
        card_labels = ", ".join(self._card_label(card) for card in chosen_cards)
        self.claim_cards_text.set(
            f"Cards selected: {len(chosen_cards)}"
            + (f"\n{card_labels}" if card_labels else "\nClick cards below to build a claim.")
        )
        derived_colour, colour_note = self._derive_claim_colour()
        if derived_colour is None:
            self.claim_colour_text.set("Claim colour: unresolved")
        else:
            self.claim_colour_text.set(f"Claim colour: {derived_colour.name.title()}")
        self.selected_route_status_text.set(colour_note)
        self._update_hand_scrollregion()

    def _refresh_ticket_options(self) -> None:
        """
        Refresh destination ticket choice and display widgets.

        Pending ticket choices are shown as selectable cards. If there are no
        pending choices, the current player's kept destination tickets are
        displayed instead.
        """
        for child in self.ticket_cards_frame.winfo_children():
            child.destroy()

        pending = self._pending_destination_tickets()
        if pending:
            minimum_keep = 2 if self.game.phase == GamePhase.SETUP else 1
            if len(pending) != self.pending_ticket_count:
                default_count = len(pending) if self.game.phase != GamePhase.SETUP else min(minimum_keep, len(pending))
                self.selected_pending_ticket_indices = set(range(default_count))
            else:
                self.selected_pending_ticket_indices = {
                    index for index in self.selected_pending_ticket_indices if index < len(pending)
                }
            self.pending_ticket_count = len(pending)
            self.ticket_hint_text.set(f"Select at least {minimum_keep} ticket(s) to keep.")
            for index, ticket in enumerate(pending):
                self._create_ticket_card(
                    self.ticket_cards_frame,
                    index,
                    ticket,
                    selected=index in self.selected_pending_ticket_indices,
                    selectable=True,
                )
        else:
            self.selected_pending_ticket_indices.clear()
            self.pending_ticket_count = 0
            tickets = self._current_player().destination_tickets
            if tickets:
                self.ticket_hint_text.set("Kept tickets")
                for index, ticket in enumerate(tickets):
                    self._create_ticket_card(
                        self.ticket_cards_frame,
                        index,
                        ticket,
                        selected=False,
                        selectable=False,
                    )
            else:
                self.ticket_hint_text.set("No destination tickets kept yet.")

        self._update_ticket_scrollregion()

    def _refresh_buttons(self) -> None:
        """
        Refresh enabled states for action buttons.

        Button states are derived from game phase, current turn state, pending
        destination tickets, selected route, and selected train cards.
        """
        turn = self.game.current_turn
        pending = bool(self._pending_destination_tickets())
        can_take_action = turn is not None and turn.action_taken == TurnActionType.NONE
        can_confirm = pending
        in_setup = self.game.phase == GamePhase.SETUP
        route = self._selected_route()
        derived_colour, _ = self._derive_claim_colour()
        selected_cards = self._selected_hand_cards()

        can_claim = (
            can_take_action
            and not in_setup
            and route is not None
            and derived_colour is not None
            and bool(selected_cards)
        )
        self.claim_button.configure(state=tk.NORMAL if can_claim else tk.DISABLED)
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

    def _refresh_history(self) -> None:
        """
        Refresh the turn history listbox.

        The list displays the latest history entries and scrolls to the newest
        entry when history exists.
        """
        self.history_listbox.delete(0, tk.END)
        for entry in self.turn_history[-20:]:
            self.history_listbox.insert(tk.END, entry)
        if self.turn_history:
            self.history_listbox.yview_moveto(1.0)

    def _create_hand_card(
        self,
        parent: ttk.Frame,
        index: int,
        card: TrainCarCard,
        selected_var: tk.BooleanVar,
    ) -> None:
        """
        Create a selectable train card widget for the player's hand.

        Args:
            parent (ttk.Frame): The frame that contains hand card widgets.
            index (int): The card index in the player's hand.
            card (TrainCarCard): The train card being rendered.
            selected_var (tk.BooleanVar): Whether the card is selected.
        """
        fill, border, text_colour = TRAIN_CARD_COLOURS[card.colour]
        is_selected = selected_var.get()
        card_image = self._train_card_image_for(card.colour)
        row = index // 3
        column = index % 3

        card_frame = tk.Frame(
            parent,
            bg=fill,
            bd=0,
            relief=tk.FLAT,
            highlightbackground=SELECTED_ROUTE_OUTLINE if is_selected else border,
            highlightcolor=SELECTED_ROUTE_OUTLINE if is_selected else border,
            highlightthickness=2 if is_selected else 1,
            cursor="hand2",
            padx=8,
            pady=8,
        )
        card_frame.grid(row=row, column=column, sticky="nsew", padx=4, pady=4)
        parent.columnconfigure(column, weight=1)

        if card_image is None:
            card_body = tk.Label(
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
        else:
            card_body = self._create_train_card_image_slot(card_frame, card_image, fill)
        card_body.pack(fill=tk.BOTH, expand=True, pady=(6, 4))
        state_label = tk.Label(
            card_frame,
            text="Selected" if is_selected else "Click to use",
            bg=fill,
            fg=text_colour,
            font=("Segoe UI", 8),
        )
        state_label.pack(fill=tk.X)

        clickable_widgets = (card_frame, card_body, *card_body.winfo_children(), state_label)
        for widget in clickable_widgets:
            widget.bind("<Button-1>", lambda _event, idx=index: self._toggle_hand_card(idx))

    def _create_market_card(
        self,
        parent: ttk.Frame,
        index: int,
        card: TrainCarCard,
        *,
        enabled: bool,
    ) -> None:
        """
        Create a face-up train card market widget.

        Args:
            parent (ttk.Frame): The frame that contains market card widgets.
            index (int): The face-up market index.
            card (TrainCarCard): The train card being rendered.
            enabled (bool): Whether clicking the card should draw it.
        """
        fill, border, text_colour = TRAIN_CARD_COLOURS[card.colour]
        card_image = self._train_card_image_for(card.colour)
        display_fill = fill if enabled else "#e5e1d8"
        display_border = border if enabled else "#9a9388"
        display_text = text_colour if enabled else "#6f675c"
        row = index // 2
        column = index % 2

        card_frame = tk.Frame(
            parent,
            bg=display_fill,
            bd=0,
            relief=tk.FLAT,
            highlightbackground=display_border,
            highlightcolor=display_border,
            highlightthickness=1,
            cursor="hand2" if enabled else "arrow",
            padx=8,
            pady=8,
        )
        card_frame.grid(row=row, column=column, sticky="nsew", padx=4, pady=4)
        parent.columnconfigure(column, weight=1)

        if card_image is None:
            card_body = tk.Label(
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
        else:
            card_body = self._create_train_card_image_slot(card_frame, card_image, display_fill)
        card_body.pack(fill=tk.BOTH, expand=True, pady=(6, 4))
        action_label = tk.Label(
            card_frame,
            text="Click to draw" if enabled else "Unavailable",
            bg=display_fill,
            fg=display_text,
            font=("Segoe UI", 8),
        )
        action_label.pack(fill=tk.X)

        if enabled:
            clickable_widgets = (card_frame, card_body, *card_body.winfo_children(), action_label)
            for widget in clickable_widgets:
                widget.bind("<Button-1>", lambda _event, idx=index: self._draw_face_up_train_card(idx))

    def _create_ticket_card(
        self,
        parent: ttk.Frame,
        index: int,
        ticket: DestinationTicketCard,
        *,
        selected: bool,
        selectable: bool,
    ) -> None:
        """
        Create a destination ticket card widget.

        Args:
            parent (ttk.Frame): The frame that contains ticket card widgets.
            index (int): The ticket index in the displayed ticket list.
            ticket (DestinationTicketCard): The destination ticket being shown.
            selected (bool): Whether the ticket is currently selected.
            selectable (bool): Whether clicking the ticket toggles selection.
        """
        fill = "#f8f1df" if selectable else "#efe7d7"
        border = SELECTED_ROUTE_OUTLINE if selected else "#8e7c63"
        thickness = 2 if selected else 1
        card_frame = tk.Frame(
            parent,
            bg=fill,
            bd=0,
            relief=tk.FLAT,
            highlightbackground=border,
            highlightcolor=border,
            highlightthickness=thickness,
            cursor="hand2" if selectable else "arrow",
            padx=10,
            pady=10,
            width=150,
            height=120,
        )
        card_frame.grid(row=0, column=index, sticky="ns", padx=5, pady=4)
        card_frame.grid_propagate(False)
        parent.columnconfigure(index, weight=0)

        header_label = tk.Label(
            card_frame,
            text=f"{ticket.points} pts",
            bg=fill,
            fg="#5e4a32",
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        )
        header_label.pack(fill=tk.X)
        route_label = tk.Label(
            card_frame,
            text=f"{ticket.from_city.name}\nto\n{ticket.to_city.name}",
            bg=fill,
            fg="#2b2118",
            font=("Segoe UI", 10, "bold"),
            justify=tk.CENTER,
            wraplength=120,
            height=4,
        )
        route_label.pack(fill=tk.BOTH, expand=True, pady=(4, 2))
        state_label = tk.Label(
            card_frame,
            text="Selected" if selected else ("Click to keep" if selectable else "Kept"),
            bg=fill,
            fg="#6b5a42",
            font=("Segoe UI", 8),
        )
        state_label.pack(fill=tk.X)

        if selectable:
            for widget in (card_frame, header_label, route_label, state_label):
                widget.bind("<Button-1>", lambda _event, idx=index: self._toggle_pending_ticket(idx))

    def _toggle_hand_card(self, index: int) -> None:
        """
        Toggle whether a hand card is selected for claiming a route.

        Args:
            index (int): The index of the card in the current player's hand.
        """
        if index >= len(self.card_vars):
            return
        if index in self.selected_hand_indices:
            self.selected_hand_indices.remove(index)
        else:
            self.selected_hand_indices.add(index)
        self._refresh_card_options()
        self._refresh_buttons()

    def _toggle_pending_ticket(self, index: int) -> None:
        """
        Toggle whether a pending destination ticket will be kept.

        Args:
            index (int): The index of the pending destination ticket.
        """
        if index in self.selected_pending_ticket_indices:
            self.selected_pending_ticket_indices.remove(index)
        else:
            self.selected_pending_ticket_indices.add(index)
        self._refresh_ticket_options()
        self._refresh_buttons()

    def _on_hand_cards_configure(self, _event: tk.Event) -> None:
        """
        Update hand card scrolling when the hand content changes.

        Args:
            _event (tk.Event): The configure event from the hand card frame.
        """
        self._update_hand_scrollregion()

    def _on_hand_canvas_configure(self, event: tk.Event) -> None:
        """
        Keep the hand card content width matched to the hand canvas.

        Args:
            event (tk.Event): The configure event containing the canvas width.
        """
        self.hand_canvas.itemconfigure(self.hand_window_id, width=event.width)

    def _update_hand_scrollregion(self) -> None:
        """
        Refresh the scrollable area for the hand card canvas.
        """
        self.hand_canvas.configure(scrollregion=self.hand_canvas.bbox("all"))

    def _on_ticket_cards_configure(self, _event: tk.Event) -> None:
        """
        Update ticket scrolling when ticket content changes.

        Args:
            _event (tk.Event): The configure event from the ticket card frame.
        """
        self._update_ticket_scrollregion()

    def _on_ticket_canvas_configure(self, event: tk.Event) -> None:
        """
        Keep the ticket content wide enough for horizontal scrolling.

        Args:
            event (tk.Event): The configure event containing the canvas width.
        """
        content_width = self.ticket_cards_frame.winfo_reqwidth()
        self.ticket_canvas.itemconfigure(self.ticket_window_id, width=max(event.width, content_width))

    def _update_ticket_scrollregion(self) -> None:
        """
        Refresh the scrollable area for the ticket canvas.
        """
        self.ticket_canvas.configure(scrollregion=self.ticket_canvas.bbox("all"))

    def _draw_board(self) -> None:
        """
        Redraw the board through the extracted BoardView class.

        The renderer clears the canvas, draws the background map, route
        segments, city markers, readable city labels, and board frame in that
        order.
        """
        self.board_view.draw()

    def _on_route_selected(self) -> None:
        """Refresh dependent UI sections after the board selects a route."""
        self._refresh_route_summary()
        self._refresh_buttons()
        self._draw_board()

    def _claim_route(self) -> None:
        """
        Claim the selected route using the selected hand cards.

        If the claim is valid, this updates game state, clears card selection,
        records history, and refreshes the UI. Invalid claims show a warning.
        """
        player = self._current_player()
        route = self._selected_route()
        if route is None:
            messagebox.showwarning("Route not claimed", "Select a route on the map first.")
            return

        chosen_cards = self._selected_hand_cards()
        chosen_colour, _ = self._derive_claim_colour()
        if chosen_colour is None:
            messagebox.showwarning(
                "Route not claimed",
                (
                    "Select valid cards for the route. Ferry routes require the "
                    "correct colour cards plus the required Locomotive cards, or "
                    "any 3 cards for each missing required Locomotive."
                ),
            )
            return

        route_cost = route.economy_profile.get_claim_cost()
        if self.game.claim_route(player, route, chosen_cards, chosen_colour):
            self.selected_hand_indices.clear()
            message = (
                f"{player.name} claimed {route.city_a.name} to {route.city_b.name} "
                f"for ${route_cost}. Balance: ${player.get_money_balance()}."
            )
            self.status_text.set(message)
            self._record_history(message)

            if player.is_bankrupt():
                bankrupt_message = self._bankruptcy_message(player)
                self.status_text.set(bankrupt_message)
                self._record_history(bankrupt_message)
                if self.money_display_panel is not None:
                    self.money_display_panel.show_bankruptcy_message(player)

            self._refresh_all()
            return

        messagebox.showwarning(
            "Route not claimed",
            self._claim_failure_message(route),
        )

    def _draw_destination_tickets(self) -> None:
        """
        Draw destination tickets for the current player.

        This starts or reuses a pending destination ticket selection and
        refreshes the UI so the player can choose which tickets to keep.
        """
        drawn = self.game.draw_destination_tickets(self._current_player())
        if not drawn:
            messagebox.showinfo("No tickets drawn", "Destination tickets cannot be drawn right now.")
            return

        message = f"{self._current_player().name} drew {len(drawn)} destination ticket(s). Choose which to keep."
        self.status_text.set(message)
        self._record_history(message)
        self._refresh_all()

    def _confirm_destination_tickets(self) -> None:
        """
        Confirm which pending destination tickets the player keeps.

        This handles both setup ticket choices and normal in-game destination
        ticket draws.
        """
        player = self._current_player()
        drawn = self._pending_destination_tickets()
        kept = [ticket for index, ticket in enumerate(drawn) if index in self.selected_pending_ticket_indices]

        try:
            if self.game.phase == GamePhase.SETUP:
                current_player_name = player.name
                self.game.confirm_initial_destination_ticket_choice(player, kept)
                if self.game.phase == GamePhase.SETUP:
                    message = (
                        f"{current_player_name} finished setup. "
                        f"{self._current_player().name} must choose starting tickets."
                    )
                    self.status_text.set(message)
                    self._record_history(f"{current_player_name} kept starting tickets.")
                else:
                    message = f"Setup complete. {self._current_player().name}'s turn."
                    self.status_text.set(message)
                    self._record_history("Setup complete.")
            else:
                self.game.confirm_destination_ticket_choice(player, drawn, kept)
                message = f"{player.name} kept {len(kept)} destination ticket(s)."
                self.status_text.set(message)
                self._record_history(message)
        except ValueError as error:
            messagebox.showwarning("Tickets not kept", str(error))
            return

        self.selected_pending_ticket_indices.clear()
        self._refresh_all()

    def _end_turn(self) -> None:
        """
        End the current player's turn.

        This delegates turn advancement to the game model, records the resulting
        summary, clears card selection, and refreshes the UI.
        """
        try:
            summary = self.game.end_turn()
        except ValueError as error:
            messagebox.showwarning("Turn not ended", str(error))
            return

        self.selected_hand_indices.clear()
        message = self._turn_summary_message(summary)
        self.status_text.set(message)
        self._record_history(message)
        self._refresh_all()

    def _draw_blind_train_card(self) -> None:
        """
        Draw one train card from the blind draw pile.
        """
        self._draw_train_car_card()

    def _draw_face_up_train_card(self, face_up_index: int) -> None:
        """
        Draw one train card from the face-up market.

        Args:
            face_up_index (int): The index of the selected face-up card.
        """
        self._draw_train_car_card(face_up_index)

    def _draw_train_car_card(self, face_up_index: int | None = None) -> None:
        """
        Draw a train card for the current player.

        Args:
            face_up_index (int | None): The face-up card index to draw, or None
            for a blind draw.
        """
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
            message = (
                f"{previous_player_name} drew {drawn_label}. {self._turn_summary_message(summary)}"
            )
            self.status_text.set(message)
            self._record_history(message)
        else:
            remaining_draws = max(0, 2 - self.game.current_turn.drawn_train_cards_count)
            message = (
                f"{previous_player_name} drew {drawn_label}. "
                f"{remaining_draws} train card draw(s) remaining this turn."
            )
            self.status_text.set(message)
            self._record_history(message)
        self._refresh_all()

    def _current_player(self) -> Player:
        """
        Return the player whose turn is currently active.

        Returns:
            Player: The current player.
        """
        return self.game.players[self.game.current_player_index]

    def _pending_destination_tickets(self) -> list[DestinationTicketCard]:
        """
        Return pending destination tickets for the current turn.

        Returns:
            list[DestinationTicketCard]: Pending tickets, or an empty list if
            there is no current turn.
        """
        if self.game.current_turn is None:
            return []
        return list(self.game.current_turn.pending_destination_tickets)

    def _can_draw_train_cards(self) -> bool:
        """
        Check whether the current turn can draw train cards.

        Returns:
            bool: True if train card drawing is currently allowed, otherwise
            False.
        """
        if self.game.phase != GamePhase.IN_PROGRESS or self.game.current_turn is None:
            return False
        return self.game.current_turn.can_draw_train_car_cards()

    def _turn_summary_message(self, summary: dict[str, object]) -> str:
        """
        Convert a turn summary dictionary into status text.

        Args:
            summary (dict[str, object]): The summary returned by the game model.

        Returns:
            str: A short user-facing turn status message.
        """
        economy_text = self._economy_summary_message(summary.get("economy_summary"))
        if bool(summary.get("game_finished")):
            timed_out_player = summary.get("timed_out_player")
            bankrupt_player = summary.get("bankrupt_player")
            winner = summary.get("winner")
            winner_name = winner.name if isinstance(winner, Player) else "Unknown player"

            if isinstance(timed_out_player, Player):
                return f"Game over. {timed_out_player.name} ran out of time. {winner_name} wins."

            if isinstance(bankrupt_player, Player):
                return f"Game over. {bankrupt_player.name} is bankrupt. {winner_name} wins."

            if economy_text:
                return f"{economy_text} Game over. {winner_name} wins."

            return f"Game over. {winner_name} wins."

        prefix = f"{economy_text} " if economy_text else ""

        next_player = summary.get("next_player")
        if not isinstance(next_player, Player):
            return "Turn ended."

        if bool(summary.get("final_round_started")):
            return f"{prefix}Final round begins. {next_player.name}'s turn."

        return f"{prefix}{next_player.name}'s turn."

    def _economy_summary_message(self, economy_summary: object) -> str:
        """Build readable text for an end-of-round economy summary."""
        if not isinstance(economy_summary, dict):
            return ""

        completed_round = economy_summary.get("completed_round")
        maintenance_cost = economy_summary.get("maintenance_cost")
        bankrupt_players = economy_summary.get("bankrupt_players", [])

        message = (
            f"Round {completed_round} economy applied. "
            f"Maintenance cost: ${maintenance_cost}."
        )

        if isinstance(bankrupt_players, list) and bankrupt_players:
            bankrupt_names = ", ".join(
                player.name for player in bankrupt_players if isinstance(player, Player)
            )
            if bankrupt_names:
                message += f" Bankrupt: {bankrupt_names}."

        return message

    def _bankruptcy_message(self, player: Player) -> str:
        """Return a readable bankruptcy status message."""
        winner = self.game.winner
        if isinstance(winner, Player):
            return f"{player.name} is bankrupt and loses the game. {winner.name} wins."
        return f"{player.name} is bankrupt and loses the game."
    
    def _selected_route(self):
        """
        Return the currently selected route.

        Returns:
            Route | None: The selected route, or None if no valid route is
            selected.
        """
        if not self.game.board.routes:
            return None
        index = self.selected_route_index.get()
        if index < 0 or index >= len(self.game.board.routes):
            return None
        return self.game.board.routes[index]

    def _selected_hand_cards(self) -> list[TrainCarCard]:
        """
        Return the selected cards from the current player's hand.

        Returns:
            list[TrainCarCard]: The hand cards selected for a route claim.
        """
        player = self._current_player()
        selected_cards: list[TrainCarCard] = []
        for index in sorted(self.selected_hand_indices):
            if 0 <= index < len(player.hand):
                selected_cards.append(player.hand[index])
        return selected_cards

    def _derive_claim_colour(self) -> tuple[Colour | None, str]:
        """
        Determine the route claim colour from the selected route and cards.

        Fixed-colour routes use their route colour. Gray routes derive a colour
        from the selected non-locomotive cards. Ferry routes also show their
        required Locomotive payment rule in the route description.

        Returns:
            tuple[Colour | None, str]: The resolved claim colour, if any, and a
            user-facing hint describing the claim state.
        """
        route = self._selected_route()
        if route is None:
            return None, "Choose a route on the map."

        if route.claimed_by is not None:
            return None, f"{route.city_a.name} to {route.city_b.name} is already taken."

        selected_cards = self._selected_hand_cards()
        if route.colour_requirement != Colour.GRAY:
            route_colour = Colour[route.colour_requirement.name]

            if self._is_ferry_route(route):
                return route_colour, self._ferry_claim_status(
                    route,
                    route_colour,
                    selected_cards,
                )

            if not selected_cards:
                return (
                    route_colour,
                    f"Pick {route.length} {route_colour.name.title()} card(s) "
                    "to claim this route.",
                )

            invalid_cards = [
                card
                for card in selected_cards
                if card.colour not in {route_colour, Colour.LOCOMOTIVE}
            ]
            if invalid_cards:
                return (
                    route_colour,
                    f"Only {route_colour.name.title()} and locomotives work "
                    "for this route.",
                )

            return route_colour, f"Ready to claim with {len(selected_cards)} selected card(s)."

        non_locomotives = {
            card.colour
            for card in selected_cards
            if card.colour != Colour.LOCOMOTIVE
        }

        if not selected_cards:
            if self._is_ferry_route(route):
                return None, "Ferry route: choose cards to determine the claim colour."
            return None, "Gray route: choose cards to determine the claim colour."

        if len(non_locomotives) == 1:
            derived_colour = next(iter(non_locomotives))

            if self._is_ferry_route(route):
                return derived_colour, self._ferry_claim_status(
                    route,
                    derived_colour,
                    selected_cards,
                )

            return derived_colour, f"Gray route will use {derived_colour.name.title()}."

        if len(non_locomotives) > 1:
            if self._is_ferry_route(route):
                return (
                    None,
                    "Ferry route substitute cards are allowed only after a "
                    "claim colour is resolved.",
                )
            return (
                None,
                "Gray route cards must all match one colour, with locomotives as wilds.",
            )

        return None, "Add at least one non-locomotive card to resolve a gray route colour."

    def _is_ferry_route(self, route) -> bool:
        """Check whether a route has required Locomotive symbols."""
        return self._required_locomotive_count(route) > 0

    def _required_locomotive_count(self, route) -> int:
        """Return how many Locomotive cards are required by a route."""
        claim_rule = getattr(route, "claim_rule", None)

        try:
            required_locomotives = int(
                getattr(claim_rule, "required_locomotives", 0)
            )
        except (TypeError, ValueError):
            return 0

        return max(0, min(route.length, required_locomotives))

    def _substitute_cards_per_locomotive(self, route) -> int:
        """Return how many cards can replace one missing required Locomotive."""
        claim_rule = getattr(route, "claim_rule", None)

        try:
            substitute_cards = int(
                getattr(claim_rule, "substitute_cards_per_locomotive", 3)
            )
        except (TypeError, ValueError):
            return 3

        return max(1, substitute_cards)

    def _ferry_claim_status(
        self,
        route,
        route_colour: Colour,
        selected_cards: list[TrainCarCard],
    ) -> str:
        """Return the sidebar status text for a ferry route claim."""
        ferry_hint = self._ferry_route_claim_hint(route, route_colour)

        if not selected_cards:
            return ferry_hint

        if route.can_be_claimed_with(
            self._current_player(),
            selected_cards,
            route_colour,
        ):
            return f"Ready to claim. {ferry_hint}"

        return f"{ferry_hint} Selected cards do not satisfy this yet."

    def _ferry_route_claim_hint(self, route, route_colour: Colour) -> str:
        """Build the payment description shown for a ferry route."""
        required_locomotives = self._required_locomotive_count(route)
        colour_spaces = max(0, route.length - required_locomotives)
        substitute_cards = self._substitute_cards_per_locomotive(route)

        colour_requirement = self._card_count_phrase(
            colour_spaces,
            route_colour.name.title(),
        )
        locomotive_requirement = self._card_count_phrase(
            required_locomotives,
            "Locomotive",
        )

        direct_requirement = self._join_claim_requirements(
            [colour_requirement, locomotive_requirement]
        )

        substitute_requirement = self._join_claim_requirements(
            [
                colour_requirement,
                f"any {substitute_cards} other cards",
            ]
        )

        if required_locomotives == 1:
            return f"This is a Ferry route. Play {direct_requirement}, or {substitute_requirement}."

        return (
            f"This is a Ferry route. Play {direct_requirement}. For each missing Locomotive, "
            f"use any {substitute_cards} other cards instead."
        )

    def _card_count_phrase(self, count: int, card_name: str) -> str:
        """Return a readable phrase for a number of required cards."""
        if count <= 0:
            return ""

        if count == 1:
            article = "an" if card_name[0].lower() in "aeiou" else "a"
            return f"{article} {card_name} card"

        return f"{count} {card_name} cards"

    def _join_claim_requirements(self, requirements: list[str]) -> str:
        """Join non-empty card requirement phrases for display."""
        return " plus ".join(
            requirement
            for requirement in requirements
            if requirement
        )

    def _claim_failure_message(self, route) -> str:
        """Return a specific warning message for a failed route claim."""
        player = self._current_player()
        route_cost = route.economy_profile.get_claim_cost()

        if not self.game.economy_manager.can_afford_route(player, route):
            return (
                f"{player.name} does not have enough money. "
                f"This route costs ${route_cost}, but the player only has "
                f"${player.get_money_balance()}."
            )

        if self._is_ferry_route(route):
            if route.colour_requirement == Colour.GRAY:
                return (
                    "Select valid cards for the ferry route. Required "
                    "Locomotives may be replaced by any 3 other cards each."
                )

            route_colour = Colour[route.colour_requirement.name]
            return self._ferry_route_claim_hint(route, route_colour)

        return "Select an available route and exactly enough matching cards for its length."

    def _record_history(self, message: str) -> None:
        """
        Add a message to the turn history.

        Args:
            message (str): The history entry to record.
        """
        self.turn_history.append(message)

    def _card_label(self, card: TrainCarCard) -> str:
        """
        Return a display label for a train card.

        Args:
            card (TrainCarCard): The card being labelled.

        Returns:
            str: The user-facing card label.
        """
        return "Locomotive" if card.colour == Colour.LOCOMOTIVE else card.colour.name.title()

    def _ticket_label(self, ticket: DestinationTicketCard) -> str:
        """
        Return a display label for a destination ticket.

        Args:
            ticket (DestinationTicketCard): The ticket being labelled.

        Returns:
            str: The user-facing ticket label.
        """
        return f"{ticket.from_city.name} to {ticket.to_city.name} ({ticket.points} pts)"

    def _load_train_card_images(self) -> dict[Colour, tk.PhotoImage]:
        """
        Load train card image assets.

        Images are downscaled to fit the fixed train card image slot. Missing
        assets are skipped so the UI can fall back to text cards.

        Returns:
            dict[Colour, tk.PhotoImage]: Loaded train card images by colour.
        """
        images: dict[Colour, tk.PhotoImage] = {}
        for colour, filename in TRAIN_CARD_IMAGE_FILES.items():
            image_path = TRAIN_CARD_ASSET_DIR / filename
            if not image_path.exists():
                continue

            image = tk.PhotoImage(file=str(image_path))
            scale = max(
                1,
                math.ceil(image.width() / TRAIN_CARD_IMAGE_SLOT_WIDTH),
                math.ceil(image.height() / TRAIN_CARD_IMAGE_SLOT_HEIGHT),
            )
            images[colour] = image.subsample(scale, scale)

        return images

    def _train_card_image_for(self, colour: Colour) -> tk.PhotoImage | None:
        """
        Return the loaded image for a train card colour.

        Args:
            colour (Colour): The train card colour.

        Returns:
            tk.PhotoImage | None: The loaded image, or None if no image exists.
        """
        return self.train_card_images.get(colour)

    def _create_train_card_image_slot(
        self,
        parent: tk.Widget,
        image: tk.PhotoImage,
        background: str,
    ) -> tk.Frame:
        """
        Create a fixed-size image slot for train card artwork.

        Args:
            parent (tk.Widget): The parent widget for the slot.
            image (tk.PhotoImage): The image displayed in the slot.
            background (str): The background colour around the image.

        Returns:
            tk.Frame: A fixed-size frame containing the centred image.
        """
        slot = tk.Frame(
            parent,
            bg=background,
            width=TRAIN_CARD_IMAGE_SLOT_WIDTH,
            height=TRAIN_CARD_IMAGE_SLOT_HEIGHT,
        )
        slot.pack_propagate(False)

        image_label = tk.Label(slot, image=image, bg=background, anchor="center")
        image_label.pack(expand=True)
        return slot

    def run(self) -> None:
        """
        Start the Tkinter event loop.
        """
        self.root.mainloop()
