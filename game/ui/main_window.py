"""Main Tkinter application window."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from game import config


class MainWindow:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title(config.APP_TITLE)
        self.root.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.root.minsize(1000, 700)

        self._build_layout()

    def _build_layout(self) -> None:
        container = ttk.Frame(self.root, padding=16)
        container.pack(fill=tk.BOTH, expand=True)

        header = ttk.Frame(container, padding=(0, 0, 0, 12))
        header.pack(fill=tk.X)

        ttk.Label(header, text=config.APP_TITLE, font=("Segoe UI", 20, "bold")).pack(anchor=tk.W)
        ttk.Label(
            header,
            text="Base Tkinter scaffold for the Ticket to Ride project.",
        ).pack(anchor=tk.W)

        content = ttk.Frame(container)
        content.pack(fill=tk.BOTH, expand=True)
        content.columnconfigure(0, weight=3)
        content.columnconfigure(1, weight=2)
        content.rowconfigure(0, weight=1)

        self.board_panel = self._create_panel(content, "Board", 0, 0)
        self.sidebar_panel = self._create_panel(content, "Sidebar", 0, 1)

        ttk.Label(
            self.board_panel,
            text="Board canvas / route map goes here.",
        ).pack(anchor=tk.CENTER, expand=True)

        for title, body in (
            ("Players", "Player info, score, and train pieces."),
            ("Cards", "Train cards and destination tickets."),
            ("Turn", "Current turn status and available actions."),
        ):
            section = ttk.LabelFrame(self.sidebar_panel, text=title, padding=12)
            section.pack(fill=tk.X, pady=(0, 12))
            ttk.Label(section, text=body).pack(anchor=tk.W)

    def _create_panel(self, parent: ttk.Frame, title: str, row: int, column: int) -> ttk.LabelFrame:
        panel = ttk.LabelFrame(parent, text=title, padding=12)
        panel.grid(row=row, column=column, sticky="nsew", padx=(0, 12) if column == 0 else 0)
        return panel

    def run(self) -> None:
        self.root.mainloop()
