"""Route model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from game.enums import Colour
from game.rules.route_claim_rule import RouteClaimRule, StandardRouteClaimRule
from game.economy.economy_rule import DefaultEconomyRule
from game.economy.route_economy_profile import RouteEconomyProfile

if TYPE_CHECKING:
    from game.cards.train_car_card import TrainCarCard
    from game.models.city import City
    from game.models.player import Player
    from game.models.route import Route


@dataclass(slots=True)
class Route:
    """Represent a route between two cities on the board.

    Attributes:
        length (int): The number of train pieces required to claim the route.
        colour_requirement (Colour): The train car card colour required to
            claim the route.
        city_a (City): One city connected by the route.
        city_b (City): The other city connected by the route.
        claimed_by (Player | None): The player who has claimed the route, if
            any.
        parallel_route (Route | None): The matching parallel route, if one
            exists.
        claim_rule (RouteClaimRule): The rule used to validate card payment
            for this route.
        economy_profile (RouteEconomyProfile): The route's claim cost and
            end-of-round income values.
    """

    length: int
    colour_requirement: Colour
    city_a: "City"
    city_b: "City"
    claimed_by: "Player | None" = None
    parallel_route: "Route | None" = None
    claim_rule: RouteClaimRule = field(default_factory=StandardRouteClaimRule)
    economy_profile: RouteEconomyProfile = field(default_factory=RouteEconomyProfile)

    def __post_init__(self) -> None:
        """Create a default money profile when one was not provided."""
        if (
            self.economy_profile.get_claim_cost() != 0
            or self.economy_profile.get_income_per_round() != 0
        ):
            return

        required_locomotives = int(
            getattr(self.claim_rule, "required_locomotives", 0),
        )
        self.economy_profile = DefaultEconomyRule().create_route_economy_profile(
            route_length=self.length,
            required_locomotives=required_locomotives,
        )

    def is_available(self) -> bool:
        """Check whether the route is available to be claimed.

        Returns:
            bool: True if no player has claimed the route, otherwise False.
        """
        return self.claimed_by is None

    def accepts_colour(self, chosen_colour: Colour) -> bool:
        """Check whether the route accepts a chosen train car card colour.

        Args:
            chosen_colour (Colour): The colour selected to claim the route.

        Returns:
            bool: True if the route accepts the chosen colour, otherwise False.
        """
        if self.colour_requirement == Colour.GRAY:
            return True
        return self.colour_requirement.name == chosen_colour.name

    def can_be_claimed_with(
        self,
        player: "Player",
        chosen_cards: list["TrainCarCard"],
        chosen_colour: Colour,
    ) -> bool:
        """Check whether the selected cards can claim this route.

        Args:
            player (Player): The player attempting to claim the route.
            chosen_cards (list[TrainCarCard]): The cards selected for payment.
            chosen_colour (Colour): The colour family used for the claim.

        Returns:
            bool: True if the route's claim rule accepts the selected cards,
            otherwise False.
        """
        return self.claim_rule.is_valid_payment(
            player,
            self,
            chosen_cards,
            chosen_colour,
        )

    def claim_by(self, player: "Player") -> None:
        """Claim the route for a player.

        Args:
            player (Player): The player claiming the route.

        Returns:
            None.
        """
        self.claimed_by = player
