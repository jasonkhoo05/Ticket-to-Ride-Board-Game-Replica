"""Tkinter display panel for player money balances."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from game.economy.economy_manager import EconomyManager
    from game.models.player import Player


class MoneyDisplayPanel:
    """Display every player's remaining money in the sidebar."""

    def __init__(self, parent: ttk.Frame, economy_manager: "EconomyManager") -> None:
        """Create the money display panel.

        Args:
            parent (ttk.Frame): The parent widget that contains this panel.
            economy_manager (EconomyManager): The manager to display.
        """
        self.economy_manager = economy_manager
        self.balance_labels: dict[str, tk.StringVar] = {}
        self.status_labels: dict[str, tk.StringVar] = {}
        self.money_rows: dict[str, tk.Frame] = {}
        self.frame = ttk.LabelFrame(parent, text="Player Money", padding=12)

    def pack(self, **kwargs: object) -> None:
        """Pack the panel frame into its parent."""
        self.frame.pack(**kwargs)

    def render_money_accounts(self, players: list["Player"]) -> None:
        """Create money labels for every player.

        Args:
            players (list[Player]): The players whose money is shown.
        """
        for child in self.frame.winfo_children():
            child.destroy()

        self.balance_labels.clear()
        self.status_labels.clear()
        self.money_rows.clear()

        for row_index, player in enumerate(players):
            row = tk.Frame(self.frame, bg="white", padx=6, pady=4)
            row.grid(row=row_index, column=0, sticky="ew", pady=2)
            row.columnconfigure(0, weight=1)
            self.frame.columnconfigure(0, weight=1)

            balance_text = tk.StringVar()
            status_text = tk.StringVar()
            self.balance_labels[player.name] = balance_text
            self.status_labels[player.name] = status_text
            self.money_rows[player.name] = row

            name_label = tk.Label(
                row,
                text=player.name,
                bg="white",
                anchor="w",
                font=("Segoe UI", 9, "bold"),
            )
            name_label.grid(row=0, column=0, sticky="w")

            balance_label = tk.Label(
                row,
                textvariable=balance_text,
                bg="white",
                anchor="e",
                font=("Segoe UI", 10, "bold"),
            )
            balance_label.grid(row=0, column=1, sticky="e", padx=(12, 0))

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

    def update_display(self, active_player: "Player | None" = None) -> None:
        """Refresh all money label values.

        Args:
            active_player (Player | None): The current player to highlight.
        """
        for account in self.economy_manager.accounts.values():
            player = account.owner
            player_name = player.name

            if player_name in self.balance_labels:
                self.balance_labels[player_name].set(f"${account.balance}")

            if player_name in self.status_labels:
                status = "Bankrupt" if player.is_bankrupt() else "Active"
                self.status_labels[player_name].set(status)

            self._set_row_highlight(player, highlighted=active_player is player)

    def show_bankruptcy_message(self, player: "Player") -> None:
        """Show a message when a player becomes bankrupt.

        Args:
            player (Player): The player who became bankrupt.
        """
        messagebox.showinfo(
            "Player bankrupt",
            f"{player.name} has run out of money and loses the game.",
        )

    def _set_row_highlight(self, player: "Player", *, highlighted: bool) -> None:
        """Apply or remove the active-player highlight from a money row."""
        row = self.money_rows.get(player.name)
        if row is None:
            return

        background = "#d8f3dc" if highlighted else "white"
        if player.is_bankrupt():
            background = "#ffd6d6"

        row.configure(bg=background)
        for child in row.winfo_children():
            child.configure(bg=background)