"""Player money account model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from game.enums import MoneyStatus

if TYPE_CHECKING:
    from game.models.player import Player


@dataclass(slots=True)
class MoneyAccount:
    """Store and update the money balance for one player.

    Attributes:
        owner (Player): The player that owns this account.
        balance (int): The current amount of money the player has.
        status (MoneyStatus): Whether the account is active or bankrupt.
    """

    owner: "Player"
    balance: int
    status: MoneyStatus = MoneyStatus.ACTIVE

    def can_afford(self, amount: int) -> bool:
        """Check whether the account can pay an amount.

        Args:
            amount (int): The amount of money to check.

        Returns:
            bool: True if the amount can be paid, otherwise False.
        """
        return amount >= 0 and self.balance >= amount

    def deposit(self, amount: int) -> None:
        """Add money to the account.

        Args:
            amount (int): The amount of money to add.

        Raises:
            ValueError: If the amount is negative.
        """
        if amount < 0:
            raise ValueError("Cannot deposit a negative amount of money.")

        if self.status == MoneyStatus.BANKRUPT:
            return

        self.balance += amount

    def withdraw(self, amount: int) -> None:
        """Remove money from the account.

        Args:
            amount (int): The amount of money to remove.

        Raises:
            ValueError: If the amount is negative or unaffordable.
        """
        if amount < 0:
            raise ValueError("Cannot withdraw a negative amount of money.")

        if not self.can_afford(amount):
            raise ValueError("The player does not have enough money.")

        self.balance -= amount
        if self.balance <= 0:
            self.status = MoneyStatus.BANKRUPT

    def is_bankrupt(self) -> bool:
        """Check whether the account is bankrupt.

        Returns:
            bool: True if the balance is zero or below, otherwise False.
        """
        if self.balance <= 0:
            self.status = MoneyStatus.BANKRUPT
        return self.status == MoneyStatus.BANKRUPT