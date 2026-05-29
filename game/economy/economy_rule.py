"""Economy rules used by the money system extension."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from game.economy.route_economy_profile import RouteEconomyProfile


class EconomyRule(ABC):
    """Define the interface for money system calculations."""

    @abstractmethod
    def get_starting_money(self) -> int:
        """Return the starting money for each player."""

    @abstractmethod
    def calculate_round_maintenance(self, round_number: int) -> int:
        """Return the maintenance cost for a round.

        Args:
            round_number (int): The round number being processed.

        Returns:
            int: The maintenance cost for each active player.
        """

    @abstractmethod
    def create_route_economy_profile(
        self,
        route_length: int,
        required_locomotives: int,
    ) -> RouteEconomyProfile:
        """Create the money profile for a route.

        Args:
            route_length (int): The length of the route.
            required_locomotives (int): Required Locomotive symbols on the route.

        Returns:
            RouteEconomyProfile: The cost and income values for the route.
        """


@dataclass(frozen=True, slots=True)
class DefaultEconomyRule(EconomyRule):
    """Default money rules for the Sprint 3 money system extension.

    Attributes:
        starting_money (int): The balance assigned to each player at setup.
        route_cost_per_length (int): Claim cost added for each route segment.
        route_income_per_length (int): End-of-round income per claimed segment.
        ferry_cost_per_locomotive (int): Extra claim cost per required
            Locomotive symbol on a ferry route.
        ferry_income_per_locomotive (int): Extra end-of-round income per
            required Locomotive symbol on a ferry route.
    """

    starting_money: int = 100
    route_cost_per_length: int = 8
    route_income_per_length: int = 3
    ferry_cost_per_locomotive: int = 5
    ferry_income_per_locomotive: int = 2

    def get_starting_money(self) -> int:
        """Return the starting money for each player.

        Returns:
            int: The configured starting money.
        """
        return self.starting_money

    def calculate_round_maintenance(self, round_number: int) -> int:
        """Return the maintenance cost for the given round.

        Args:
            round_number (int): The round number being processed.

        Returns:
            int: The maintenance cost for each active player.
        """
        if round_number <= 3:
            return 5
        if round_number <= 6:
            return 10
        if round_number <= 9:
            return 15
        return 20

    def create_route_economy_profile(
        self,
        route_length: int,
        required_locomotives: int,
    ) -> RouteEconomyProfile:
        """Create a route economy profile from route details.

        Args:
            route_length (int): The length of the route.
            required_locomotives (int): Required Locomotive symbols on the route.

        Returns:
            RouteEconomyProfile: The route claiming cost and income per round.
        """
        safe_length = max(0, route_length)
        safe_locomotives = max(0, required_locomotives)

        claim_cost = (safe_length * self.route_cost_per_length) + (
            safe_locomotives * self.ferry_cost_per_locomotive
        )
        income_per_round = (safe_length * self.route_income_per_length) + (
            safe_locomotives * self.ferry_income_per_locomotive
        )

        return RouteEconomyProfile(
            claim_cost=claim_cost,
            income_per_round=income_per_round,
        )
