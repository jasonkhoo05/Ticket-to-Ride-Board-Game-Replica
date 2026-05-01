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
    """Validate whether a player can claim a route."""

    def can_claim(
        self,
        player: "Player",
        route: "Route",
        chosen_cards: list["TrainCarCard"],
        chosen_colour: Colour,
        game: "Game",
    ) -> bool:
        """Check whether a player can claim a route.

        Args:
            player (Player): The player attempting to claim the route.
            route (Route): The route the player wants to claim.
            chosen_cards (list[TrainCarCard]): The train car cards selected by
                the player.
            chosen_colour (Colour): The colour selected to claim the route.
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
            self.validate_enough_cards(player, route, chosen_cards, chosen_colour),
        )
        return all(validations)

    def validate_route_available(self, route: "Route") -> bool:
        """Check whether a route is available.

        Args:
            route (Route): The route to validate.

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
        """Check whether a player has enough matching cards for a route.

        Args:
            player (Player): The player attempting to claim the route.
            route (Route): The route the player wants to claim.
            chosen_cards (list[TrainCarCard]): The train car cards selected by
                the player.
            chosen_colour (Colour): The colour selected to claim the route.

        Returns:
            bool: True if the player has enough matching cards, otherwise
            False.
        """
        return player.has_enough_matching_cards(route, chosen_cards, chosen_colour)

    def validate_enough_train_pieces(self, player: "Player", route: "Route") -> bool:
        """Check whether a player has enough train pieces for a route.

        Args:
            player (Player): The player attempting to claim the route.
            route (Route): The route the player wants to claim.

        Returns:
            bool: True if the player has enough train pieces, otherwise False.
        """
        return player.get_remaining_train_pieces() >= route.length

    def validate_turn_not_used(self, turn: "Turn") -> bool:
        """Check whether the turn can still be used to claim a route.

        Args:
            turn (Turn): The current turn.

        Returns:
            bool: True if the turn can claim a route, otherwise False.
        """
        return turn.can_claim_route()

    def validate_double_route_rule(self, route: "Route", player: "Player", game: "Game") -> bool:
        """Check whether a route satisfies the double-route rule.

        Args:
            route (Route): The route the player wants to claim.
            player (Player): The player attempting to claim the route.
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
