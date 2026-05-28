"""Tkinter display panel for player timers."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game.models.player import Player
    from game.timer.timer_manager import TimerManager


class TimerDisplayPanel:
    """Display every player's remaining timer in the sidebar."""

    def __init__(self, parent: ttk.Frame, timer_manager: "TimerManager") -> None:
        """Create the timer display panel.

        Args:
            parent (ttk.Frame): The parent widget that contains this panel.
            timer_manager (TimerManager): The timer manager to display.
        """
        self.timer_manager = timer_manager
        self.timer_labels: dict[str, tk.StringVar] = {}
        self.timer_status_labels: dict[str, tk.StringVar] = {}
        self.timer_rows: dict[str, tk.Frame] = {}
        self.frame = ttk.LabelFrame(parent, text="Player Timers", padding=12)

    def pack(self, **kwargs: object) -> None:
        """Pack the panel frame into its parent."""
        self.frame.pack(**kwargs)

    def render_timers(self, players: list["Player"]) -> None:
        """Create timer labels for every player.

        Args:
            players (list[Player]): The players whose timers are shown.
        """
        for child in self.frame.winfo_children():
            child.destroy()

        self.timer_labels.clear()
        self.timer_status_labels.clear()
        self.timer_rows.clear()

        for row_index, player in enumerate(players):
            row = tk.Frame(self.frame, bg="white", padx=6, pady=4)
            row.grid(row=row_index, column=0, sticky="ew", pady=2)
            row.columnconfigure(0, weight=1)
            self.frame.columnconfigure(0, weight=1)

            time_text = tk.StringVar()
            status_text = tk.StringVar()
            self.timer_labels[player.name] = time_text
            self.timer_status_labels[player.name] = status_text
            self.timer_rows[player.name] = row

            name_label = tk.Label(
                row,
                text=player.name,
                bg="white",
                anchor="w",
                font=("Segoe UI", 9, "bold"),
            )
            name_label.grid(row=0, column=0, sticky="w")

            time_label = tk.Label(
                row,
                textvariable=time_text,
                bg="white",
                anchor="e",
                font=("Segoe UI", 10, "bold"),
            )
            time_label.grid(row=0, column=1, sticky="e", padx=(12, 0))

            status_label = tk.Label(
                row,
                textvariable=status_text,
                bg="white",
                fg="#5f5f5f",
                anchor="w",
                font=("Segoe UI", 8),
            )
            status_label.grid(row=1, column=0, columnspan=2, sticky="w")

        self.update_display()

    def update_display(self) -> None:
        """Refresh all timer label values."""
        active_player = self.timer_manager.active_player

        for timer in self.timer_manager.get_all_timers():
            player_name = timer.player.name
            if player_name in self.timer_labels:
                self.timer_labels[player_name].set(timer.get_formatted_time())
            if player_name in self.timer_status_labels:
                self.timer_status_labels[player_name].set(timer.status.name.title())

            if active_player is timer.player:
                self.highlight_current_player(timer.player)
            else:
                self._set_row_highlight(timer.player, highlighted=False)

    def highlight_current_player(self, player: "Player") -> None:
        """Highlight the timer row for the current player.

        Args:
            player (Player): The current player.
        """
        self._set_row_highlight(player, highlighted=True)

    def show_timeout_message(self, player: "Player") -> None:
        """Show a message when a player runs out of time.

        Args:
            player (Player): The player whose timer expired.
        """
        messagebox.showinfo(
            "Timer expired",
            f"{player.name} has run out of time and loses the game.",
        )

    def _set_row_highlight(self, player: "Player", *, highlighted: bool) -> None:
        """Apply or remove the active-player highlight from a timer row."""
        row = self.timer_rows.get(player.name)
        if row is None:
            return

        background = "#fff4c2" if highlighted else "white"
        row.configure(bg=background)
        for child in row.winfo_children():
            child.configure(bg=background)