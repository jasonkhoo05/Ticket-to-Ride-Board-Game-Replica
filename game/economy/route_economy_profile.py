"""Economy values attached to a route."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RouteEconomyProfile:
    """Store the money cost and income for one route.

    Attributes:
        claim_cost (int): The amount of money required to claim the route.
        income_per_round (int): The income earned from the route each round.
    """

    claim_cost: int = 0
    income_per_round: int = 0

    def get_claim_cost(self) -> int:
        """Return the route claiming cost.

        Returns:
            int: The money required to claim the route.
        """
        return self.claim_cost

    def get_income_per_round(self) -> int:
        """Return the route income per round.

        Returns:
            int: The money earned from this route at the end of each round.
        """
        return self.income_per_round