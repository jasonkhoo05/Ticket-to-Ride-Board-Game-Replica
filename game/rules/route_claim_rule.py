"""Route claim rule models used to validate route card payments."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING

from game.enums import Colour

if TYPE_CHECKING:
    from game.cards.train_car_card import TrainCarCard
    from game.models.player import Player
    from game.models.route import Route


class RouteClaimRule(ABC):
    """Define the interface for validating route card payments.

    Attributes:
        required_locomotives (int): Required Locomotive symbols for route types
            that need them. Standard routes use 0.
    """

    required_locomotives: int = 0

    @abstractmethod
    def is_valid_payment(
        self,
        player: "Player",
        route: "Route",
        chosen_cards: list["TrainCarCard"],
        chosen_colour: Colour,
    ) -> bool:
        """Check whether the selected cards can pay for the route.

        Args:
            player (Player): The player attempting to claim the route.
            route (Route): The route being claimed.
            chosen_cards (list[TrainCarCard]): The cards selected for payment.
            chosen_colour (Colour): The colour family used for the claim.

        Returns:
            bool: True if the selected cards are a valid payment, otherwise
            False.
        """

    def _has_valid_common_payment_setup(
        self,
        player: "Player",
        route: "Route",
        chosen_cards: list["TrainCarCard"],
        chosen_colour: Colour,
    ) -> bool:
        """Check common payment rules shared by all route types."""
        return (
            chosen_colour != Colour.LOCOMOTIVE
            and route.accepts_colour(chosen_colour)
            and self._player_owns_cards(player, chosen_cards)
        )

    def _player_owns_cards(
        self,
        player: "Player",
        chosen_cards: list["TrainCarCard"],
    ) -> bool:
        """Check whether all chosen cards are currently in the player's hand."""
        hand_copy = list(player.hand)

        for card in chosen_cards:
            if card not in hand_copy:
                return False
            hand_copy.remove(card)

        return True

    def _count_locomotive_cards(self, cards: list["TrainCarCard"]) -> int:
        """Count Locomotive cards without relying on isinstance checks."""
        return sum(card.colour == Colour.LOCOMOTIVE for card in cards)

    def _count_matching_colour_cards(
        self,
        cards: list["TrainCarCard"],
        chosen_colour: Colour,
    ) -> int:
        """Count normal cards that exactly match the chosen colour."""
        return sum(card.colour == chosen_colour for card in cards)


@dataclass(frozen=True, slots=True)
class StandardRouteClaimRule(RouteClaimRule):
    """Validate normal route claims.

    Attributes:
        required_locomotives (int): Always 0 for standard routes.
    """

    required_locomotives: int = 0

    def is_valid_payment(
        self,
        player: "Player",
        route: "Route",
        chosen_cards: list["TrainCarCard"],
        chosen_colour: Colour,
    ) -> bool:
        """Check whether selected cards satisfy normal route rules."""
        if len(chosen_cards) != route.length:
            return False

        if not self._has_valid_common_payment_setup(
            player,
            route,
            chosen_cards,
            chosen_colour,
        ):
            return False

        return all(card.matches(chosen_colour) for card in chosen_cards)


@dataclass(frozen=True, slots=True)
class FerryRouteClaimRule(RouteClaimRule):
    """Validate ferry route claims with required Locomotive symbols.

    Ferry routes require a fixed number of Locomotive cards unless the player
    substitutes each missing Locomotive with a configured number of other valid
    cards.

    Attributes:
        required_locomotives (int): The number of Locomotive symbols printed on
            the ferry route.
        substitute_cards_per_locomotive (int): The number of non-Locomotive
            cards that can replace one missing required Locomotive.
    """

    required_locomotives: int
    substitute_cards_per_locomotive: int = 3

    def is_valid_payment(
        self,
        player: "Player",
        route: "Route",
        chosen_cards: list["TrainCarCard"],
        chosen_colour: Colour,
    ) -> bool:
        """Check whether selected cards satisfy ferry route rules."""
        if self.required_locomotives < 1:
            return False

        if self.required_locomotives > route.length:
            return False

        if not self._has_valid_common_payment_setup(
            player,
            route,
            chosen_cards,
            chosen_colour,
        ):
            return False

        missing_locomotives = self.calculate_missing_required_locomotives(
            chosen_cards,
        )
        expected_card_count = self._calculate_expected_card_count(
            route,
            missing_locomotives,
        )

        if len(chosen_cards) != expected_card_count:
            return False

        if not self._has_enough_regular_route_cards(
            route,
            chosen_cards,
            chosen_colour,
        ):
            return False

        return self.has_enough_substitute_cards(
            chosen_cards,
            missing_locomotives,
        )

    def count_locomotive_cards(self, chosen_cards: list["TrainCarCard"]) -> int:
        """Count Locomotive cards selected for the ferry claim."""
        return self._count_locomotive_cards(chosen_cards)

    def count_matching_colour_cards(
        self,
        chosen_cards: list["TrainCarCard"],
        chosen_colour: Colour,
    ) -> int:
        """Count selected cards that match the chosen route colour."""
        return self._count_matching_colour_cards(chosen_cards, chosen_colour)

    def calculate_missing_required_locomotives(
        self,
        chosen_cards: list["TrainCarCard"],
    ) -> int:
        """Calculate how many required Locomotive symbols are not paid directly."""
        locomotive_count = self.count_locomotive_cards(chosen_cards)
        return max(0, self.required_locomotives - locomotive_count)

    def has_enough_substitute_cards(
        self,
        chosen_cards: list["TrainCarCard"],
        missing_locomotives: int,
    ) -> bool:
        """Check whether there are enough cards to substitute missing Locomotives."""
        required_substitute_cards = (
            missing_locomotives * self.substitute_cards_per_locomotive
        )
        required_base_cards = self.required_locomotives - missing_locomotives
        available_substitute_cards = max(0, len(chosen_cards) - required_base_cards)

        return available_substitute_cards >= required_substitute_cards

    def _calculate_expected_card_count(
        self,
        route: "Route",
        missing_locomotives: int,
    ) -> int:
        """Calculate the exact number of cards needed for this ferry payment."""
        extra_cards_per_missing_locomotive = (
            self.substitute_cards_per_locomotive - 1
        )
        return route.length + (missing_locomotives * extra_cards_per_missing_locomotive)

    def _has_enough_regular_route_cards(
        self,
        route: "Route",
        chosen_cards: list["TrainCarCard"],
        chosen_colour: Colour,
    ) -> bool:
        """Check cards for the non-Locomotive spaces of the ferry route."""
        locomotive_count = self.count_locomotive_cards(chosen_cards)
        matching_colour_count = self.count_matching_colour_cards(
            chosen_cards,
            chosen_colour,
        )
        extra_locomotives = max(0, locomotive_count - self.required_locomotives)
        regular_spaces = route.length - self.required_locomotives

        return matching_colour_count + extra_locomotives >= regular_spaces
