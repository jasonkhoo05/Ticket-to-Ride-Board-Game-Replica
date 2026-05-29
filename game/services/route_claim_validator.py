"""Validation service for claiming routes."""

from __future__ import annotations

from typing import TYPE_CHECKING

from game.enums import Colour

if TYPE_CHECKING:
    from game.cards.train_car_card import TrainCarCard
    from game.models.game import Game
    from game.models.player import Player
    from game.models.route import Route
    from game.models.turn import Turn


class RouteClaimValidator:
    """
    Validates whether a player can claim a route.

    This service groups the route-claiming rules used by the game model. It
    checks turn state, route availability, double-route restrictions, available
    train pieces, route affordability, and whether the selected cards satisfy
    the route colour, length, standard route, or ferry route requirements.
    """

    def can_claim(
        self,
        player: "Player",
        route: "Route",
        chosen_cards: list["TrainCarCard"],
        chosen_colour: Colour,
        game: "Game",
    ) -> bool:
        """
        Check whether the player can claim the given route.

        This method combines all route-claim validations required before a
        route can be claimed. It returns False if there is no current turn or if
        any individual validation fails.

        Args:
            player (Player): The player attempting to claim the route.
            route (Route): The route being claimed.
            chosen_cards (list[TrainCarCard]): The train cards selected by the
            player.
            chosen_colour (Colour): The colour family being used for the claim.
            game (Game): The current game state.

        Returns:
            bool: True if the route can be claimed, otherwise False.
        """
        turn = game.current_turn
        if turn is None:
            return False

        validations = (
            self.validate_turn_not_used(turn),
            self.validate_route_available(route),
            self.validate_double_route_rule(route, player, game),
            self.validate_enough_train_pieces(player, route),
            self.validate_can_afford_route(player, route, game),
            self.validate_enough_cards(player, route, chosen_cards, chosen_colour),
        )
        return all(validations)

    def validate_route_available(self, route: "Route") -> bool:
        """
        Check whether the route has not already been claimed.

        Args:
            route (Route): The route being checked.

        Returns:
            bool: True if the route is available, otherwise False.
        """
        return route.is_available()

    def validate_enough_cards(
        self,
        player: "Player",
        route: "Route",
        chosen_cards: list["TrainCarCard"],
        chosen_colour: Colour,
    ) -> bool:
        """
        Check whether the selected cards can pay for the route.

        This method delegates card-payment validation to the route's claim
        rule. Normal routes use StandardRouteClaimRule, while ferry routes use
        FerryRouteClaimRule. This keeps special ferry logic out of the
        validator and supports new route claim rules later.

        Args:
            player (Player): The player attempting the claim.
            route (Route): The route being claimed.
            chosen_cards (list[TrainCarCard]): The cards selected for the
            claim.
            chosen_colour (Colour): The colour family used for the claim.

        Returns:
            bool: True if the selected cards can pay for the route, otherwise
            False.
        """
        return route.can_be_claimed_with(player, chosen_cards, chosen_colour)

    def validate_enough_train_pieces(self, player: "Player", route: "Route") -> bool:
        """
        Check whether the player has enough train pieces for the route.

        Args:
            player (Player): The player attempting the claim.
            route (Route): The route being claimed.

        Returns:
            bool: True if the player has at least route.length train pieces,
            otherwise False.
        """
        return player.get_remaining_train_pieces() >= route.length

    def validate_turn_not_used(self, turn: "Turn") -> bool:
        """
        Check whether the current turn can still claim a route.

        Args:
            turn (Turn): The current turn state.

        Returns:
            bool: True if no incompatible turn action has been taken, otherwise
            False.
        """
        return turn.can_claim_route()

    def validate_double_route_rule(self, route: "Route", player: "Player", game: "Game") -> bool:
        """
        Check whether a double-route claim is allowed.

        In games with two or three players, claiming one side of a double route
        closes the other side. In larger games, both sides may be claimed, but a
        single player cannot claim both parallel routes.

        Args:
            route (Route): The route being claimed.
            player (Player): The player attempting the claim.
            game (Game): The current game state.

        Returns:
            bool: True if the double-route rule allows the claim, otherwise
            False.
        """
        parallel_route = route.parallel_route
        if parallel_route is None:
            return True

        # In 2- or 3-player games, once one side of a double-route is taken,
        # the other side is closed.
        if len(game.players) <= 3 and not parallel_route.is_available():
            return False

        # In larger games, a player still cannot claim both parallel routes.
        return parallel_route.claimed_by is not player

    def validate_can_afford_route(
        self,
        player: "Player",
        route: "Route",
        game: "Game",
    ) -> bool:
        """Check whether the player can afford the route claim cost.

        Args:
            player (Player): The player attempting the claim.
            route (Route): The route being claimed.
            game (Game): The current game state.

        Returns:
            bool: True if the player can pay the route cost, otherwise False.
        """
        return game.economy_manager.can_afford_route(player, route)
