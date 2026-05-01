"""Application entry point for launching the Ticket to Ride UI."""

from __future__ import annotations

import sys
from pathlib import Path

if __package__ in {None, ""}:
    project_root = Path(__file__).resolve().parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

from game.ui.main_window import MainWindow


def main() -> None:
    """
    Create and run the main Tkinter application window.

    This is the standard entry point used by both direct script execution and
    package execution through ``python -m game``.
    """
    app = MainWindow()
    app.run()


if __name__ == "__main__":
    main()
