"""Validation service for claiming routes."""

from __future__ import annotations

from typing import TYPE_CHECKING

from game.enums import CardColour

if TYPE_CHECKING:
    from game.cards.train_car_card import TrainCarCard
    from game.models.game import Game
    from game.models.player import Player
    from game.models.route import Route
    from game.models.turn import Turn


class RouteClaimValidator:
    def can_claim(
        self,
        player: "Player",
        route: "Route",
        chosen_cards: list["TrainCarCard"],
        chosen_colour: CardColour,
        game: "Game",
    ) -> bool:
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
        return route.is_available()

    def validate_enough_cards(
        self,
        player: "Player",
        route: "Route",
        chosen_cards: list["TrainCarCard"],
        chosen_colour: CardColour,
    ) -> bool:
        return player.has_enough_matching_cards(route, chosen_cards, chosen_colour)

    def validate_enough_train_pieces(self, player: "Player", route: "Route") -> bool:
        return player.get_remaining_train_pieces() >= route.length

    def validate_turn_not_used(self, turn: "Turn") -> bool:
        return turn.can_claim_route()

    def validate_double_route_rule(self, route: "Route", player: "Player", game: "Game") -> bool:
        parallel_route = route.parallel_route
        if parallel_route is None:
            return True

        # In 2- or 3-player games, once one side of a double-route is taken,
        # the other side is closed.
        if len(game.players) <= 3 and not parallel_route.is_available():
            return False

        # In larger games, a player still cannot claim both parallel routes.
        return parallel_route.claimed_by is not player
