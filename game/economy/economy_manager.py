"""Service for coordinating the money system extension."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from game.economy.economy_rule import DefaultEconomyRule, EconomyRule
from game.economy.money_account import MoneyAccount

if TYPE_CHECKING:
    from game.models.board import Board
    from game.models.game import Game
    from game.models.player import Player
    from game.models.route import Route


def _player_key(player: "Player") -> str:
    """Return the dictionary key used to store a player's money account."""
    return player.name


@dataclass(slots=True)
class EconomyManager:
    """Coordinate player money, route costs, income, and bankruptcy.

    Attributes:
        accounts (dict[str, MoneyAccount]): Money accounts keyed by player name.
        economy_rule (EconomyRule): The rule object used for money calculations.
        current_round (int): The current round number. Round 1 is the first
            round of normal play.
        bankrupt_players (list[Player]): Players who have become bankrupt.
    """

    accounts: dict[str, MoneyAccount] = field(default_factory=dict)
    economy_rule: EconomyRule = field(default_factory=DefaultEconomyRule)
    current_round: int = 1
    bankrupt_players: list["Player"] = field(default_factory=list)

    @classmethod
    def create_for_players(
        cls,
        players: list["Player"],
        economy_rule: EconomyRule | None = None,
    ) -> "EconomyManager":
        """Create accounts for all players.

        Args:
            players (list[Player]): The players that need money accounts.
            economy_rule (EconomyRule | None): The economy rule to use. If None,
                DefaultEconomyRule is used.

        Returns:
            EconomyManager: The configured economy manager.
        """
        rule = economy_rule or DefaultEconomyRule()
        accounts = {
            _player_key(player): MoneyAccount(player, rule.get_starting_money())
            for player in players
        }

        for player in players:
            player.money_account = accounts[_player_key(player)]

        return cls(accounts=accounts, economy_rule=rule, current_round=1)

    def get_account_for(self, player: "Player") -> MoneyAccount:
        """Return the money account for a player.

        Args:
            player (Player): The player whose account should be returned.

        Returns:
            MoneyAccount: The player's money account.

        Raises:
            KeyError: If the player does not have an account.
        """
        return self.accounts[_player_key(player)]

    def can_afford_route(self, player: "Player", route: "Route") -> bool:
        """Check whether the player can afford a route claim.

        Args:
            player (Player): The player attempting to claim the route.
            route (Route): The route being claimed.

        Returns:
            bool: True if the player can pay the route claim cost.
        """
        account = self.get_account_for(player)
        return account.can_afford(route.economy_profile.get_claim_cost())

    def pay_route_claim_cost(self, player: "Player", route: "Route") -> None:
        """Deduct the money needed to claim a route.

        Args:
            player (Player): The player claiming the route.
            route (Route): The route being claimed.
        """
        account = self.get_account_for(player)
        account.withdraw(route.economy_profile.get_claim_cost())

    def apply_route_income(self, players: list["Player"], board: "Board") -> None:
        """Pay route income to all active players.

        Args:
            players (list[Player]): The players eligible to receive income.
            board (Board): The board containing claimed routes.
        """
        for player in players:
            account = self.get_account_for(player)
            income = self.calculate_player_route_income(player, board)
            account.deposit(income)

    def apply_round_maintenance(self, players: list["Player"]) -> None:
        """Deduct the maintenance cost from all active players.

        Args:
            players (list[Player]): The active players paying maintenance.
        """
        maintenance_cost = self.economy_rule.calculate_round_maintenance(
            self.current_round,
        )

        for player in players:
            account = self.get_account_for(player)

            if account.can_afford(maintenance_cost):
                account.withdraw(maintenance_cost)
            else:
                account.balance -= maintenance_cost
                account.is_bankrupt()

    def process_end_of_round(self, game: "Game") -> dict[str, object]:
        """Apply income, maintenance, and bankruptcy checks for a round.

        Args:
            game (Game): The game whose economy should be processed.

        Returns:
            dict[str, object]: A summary containing the completed round,
            maintenance cost, and bankrupt players.
        """
        active_players = game.get_active_players()
        completed_round = self.current_round
        maintenance_cost = self.economy_rule.calculate_round_maintenance(
            completed_round,
        )

        self.apply_route_income(active_players, game.board)
        self.apply_round_maintenance(active_players)

        bankrupt_players = []
        for player in active_players:
            if self.get_account_for(player).is_bankrupt():
                bankrupt_players.append(player)
                self.handle_bankruptcy(player, game)

        self.current_round += 1

        return {
            "completed_round": completed_round,
            "maintenance_cost": maintenance_cost,
            "bankrupt_players": bankrupt_players,
        }

    def calculate_player_route_income(self, player: "Player", board: "Board") -> int:
        """Calculate the total route income for one player.

        Args:
            player (Player): The player whose claimed routes are checked.
            board (Board): The board containing the route network.

        Returns:
            int: The player's route income for the round.
        """
        return sum(
            route.economy_profile.get_income_per_round()
            for route in board.get_routes_claimed_by(player)
        )

    def handle_bankruptcy(self, player: "Player", game: "Game") -> None:
        """Mark a player as bankrupt and let the game handle the loss.

        Args:
            player (Player): The bankrupt player.
            game (Game): The current game.
        """
        if player not in self.bankrupt_players:
            self.bankrupt_players.append(player)

        game.handle_bankruptcy(player)