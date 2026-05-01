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
    destination tickets into calls on the game model.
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
        self.board_background_image = self._load_board_background_image()
        self.train_card_images = self._load_train_card_images()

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

        self.player_summary = ttk.LabelFrame(self.sidebar_content, text="Turn", padding=12)
        self.player_summary.pack(fill=tk.X, pady=(0, 12))
        ttk.Label(self.player_summary, textvariable=self.turn_player_text, font=("Segoe UI", 12, "bold")).pack(
            anchor=tk.W
        )
        ttk.Label(self.player_summary, textvariable=self.turn_meta_text, justify=tk.LEFT).pack(anchor=tk.W, pady=(2, 4))
        ttk.Label(self.player_summary, textvariable=self.status_text, wraplength=300, justify=tk.LEFT).pack(
            anchor=tk.W
        )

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
            f"Tickets {len(player.destination_tickets)}"
        )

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
        self.selected_route_meta_text.set(f"Length {route.length}    Colour {route_colour}")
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
        Draw the board canvas.

        The renderer clears the canvas, draws the background map, route
        segments, city markers, readable city labels, and board frame in that
        order.
        """
        if not hasattr(self, "canvas"):
            return

        self.canvas.delete("all")
        width = max(self.canvas.winfo_width(), 1)
        height = max(self.canvas.winfo_height(), 1)
        route_offsets = self._route_parallel_offsets()

        if self.board_background_image is not None:
            self.canvas.create_image(
                width / 2,
                height / 2,
                image=self.board_background_image,
                anchor=tk.CENTER,
            )

        for index, route in enumerate(self.game.board.routes):
            x1, y1 = self.board_layout.get_scaled_city_position(route.city_a, width, height)
            x2, y2 = self.board_layout.get_scaled_city_position(route.city_b, width, height)
            colour = self._route_colour(route)
            self._draw_route_segments(
                x1,
                y1,
                x2,
                y2,
                route.length,
                fill_colour=colour,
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
        """
        Select the route closest to a board click.

        Args:
            event (tk.Event): The mouse click event containing canvas
            coordinates.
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
                event.x,
                event.y,
                x1,
                y1,
                x2,
                y2,
                parallel_offset=route_offsets.get(id(route), 0.0),
            )
            if distance < closest_distance:
                closest_distance = distance
                closest_index = index

        if closest_distance <= 24:
            self.selected_route_index.set(closest_index)
            self._refresh_route_summary()
            self._refresh_buttons()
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
        parallel_offset: float = 0.0,
    ) -> None:
        """
        Draw one route as one or more rectangular train segments.

        Args:
            x1 (float): The starting city x coordinate.
            y1 (float): The starting city y coordinate.
            x2 (float): The ending city x coordinate.
            y2 (float): The ending city y coordinate.
            length (int): The number of train segments in the route.
            fill_colour (str): The fill colour used for the route.
            is_selected (bool): Whether the route should use the selected
            outline.
            parallel_offset (float): Perpendicular offset used for double
            routes.
        """
        dx = x2 - x1
        dy = y2 - y1
        distance = math.hypot(dx, dy)
        if distance == 0:
            return

        unit_x = dx / distance
        unit_y = dy / distance

        city_padding = ROUTE_CITY_PADDING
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
        start_x += perpendicular_x * parallel_offset
        start_y += perpendicular_y * parallel_offset
        end_x += perpendicular_x * parallel_offset
        end_y += perpendicular_y * parallel_offset
        segment_half_width = 5.0
        halo_half_width = segment_half_width + ROUTE_HALO_WIDTH
        selected_halo_half_width = segment_half_width + SELECTED_ROUTE_HALO_WIDTH
        outline = SELECTED_ROUTE_OUTLINE if is_selected else ROUTE_OUTLINE
        outline_width = 1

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
            halo_points = [
                segment_start_x + perpendicular_x * halo_half_width,
                segment_start_y + perpendicular_y * halo_half_width,
                segment_end_x + perpendicular_x * halo_half_width,
                segment_end_y + perpendicular_y * halo_half_width,
                segment_end_x - perpendicular_x * halo_half_width,
                segment_end_y - perpendicular_y * halo_half_width,
                segment_start_x - perpendicular_x * halo_half_width,
                segment_start_y - perpendicular_y * halo_half_width,
            ]
            if is_selected:
                selected_halo_points = [
                    segment_start_x + perpendicular_x * selected_halo_half_width,
                    segment_start_y + perpendicular_y * selected_halo_half_width,
                    segment_end_x + perpendicular_x * selected_halo_half_width,
                    segment_end_y + perpendicular_y * selected_halo_half_width,
                    segment_end_x - perpendicular_x * selected_halo_half_width,
                    segment_end_y - perpendicular_y * selected_halo_half_width,
                    segment_start_x - perpendicular_x * selected_halo_half_width,
                    segment_start_y - perpendicular_y * selected_halo_half_width,
                ]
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
            self.canvas.create_polygon(
                points,
                fill=fill_colour,
                outline=outline,
                width=outline_width,
            )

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
                "Select cards that resolve to one claim colour before claiming the route.",
            )
            return

        if self.game.claim_route(player, route, chosen_cards, chosen_colour):
            self.selected_hand_indices.clear()
            message = f"{player.name} claimed {route.city_a.name} to {route.city_b.name}."
            self.status_text.set(message)
            self._record_history(message)
            self._refresh_all()
            return

        messagebox.showwarning(
            "Route not claimed",
            "Select an available route and exactly enough matching cards for its length.",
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
        from the selected non-locomotive cards.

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
            if not selected_cards:
                return route_colour, f"Pick {route.length} {route_colour.name.title()} card(s) to claim this route."

            invalid_cards = [
                card for card in selected_cards if card.colour not in {route_colour, Colour.LOCOMOTIVE}
            ]
            if invalid_cards:
                return route_colour, f"Only {route_colour.name.title()} and locomotives work for this route."

            return route_colour, f"Ready to claim with {len(selected_cards)} selected card(s)."

        non_locomotives = {
            card.colour for card in selected_cards if card.colour != Colour.LOCOMOTIVE
        }
        if not selected_cards:
            return None, "Gray route: choose cards to determine the claim colour."
        if len(non_locomotives) == 1:
            derived_colour = next(iter(non_locomotives))
            return derived_colour, f"Gray route will use {derived_colour.name.title()}."
        if len(non_locomotives) > 1:
            return None, "Gray route cards must all match one colour, with locomotives as wilds."
        return None, "Add at least one non-locomotive card to resolve a gray route colour."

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

    def _route_colour(self, route) -> str:
        """
        Return the colour used to draw a route.

        Claimed routes use a shared claimed-route colour. Unclaimed routes use
        their route requirement colour.

        Args:
            route (Route): The route being drawn.

        Returns:
            str: The route colour as a hex colour string.
        """
        if route.claimed_by is not None:
            return CLAIMED_ROUTE_COLOUR

        return ROUTE_COLOURS[route.colour_requirement]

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
        """
        Calculate the distance from a point to a route segment.

        Args:
            px (float): The point x coordinate.
            py (float): The point y coordinate.
            x1 (float): The segment start x coordinate.
            y1 (float): The segment start y coordinate.
            x2 (float): The segment end x coordinate.
            y2 (float): The segment end y coordinate.
            parallel_offset (float): Perpendicular route offset to account for
            double-route drawing.

        Returns:
            float: The shortest distance from the point to the segment.
        """
        dx = x2 - x1
        dy = y2 - y1
        if dx == 0 and dy == 0:
            return ((px - x1) ** 2 + (py - y1) ** 2) ** 0.5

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
        return ((px - nearest_x) ** 2 + (py - nearest_y) ** 2) ** 0.5

    def _route_parallel_offsets(self) -> dict[int, float]:
        """
        Calculate drawing offsets for parallel routes.

        Returns:
            dict[int, float]: A mapping from route object identity to the
            perpendicular offset used when drawing and hit-testing that route.
        """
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

    def _load_board_background_image(self) -> tk.PhotoImage | None:
        """
        Load the board background image asset.

        Returns:
            tk.PhotoImage | None: The loaded background image, or None if the
            asset is missing.
        """
        if not BACKGROUND_MAP_PATH.exists():
            return None
        return tk.PhotoImage(file=str(BACKGROUND_MAP_PATH))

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
