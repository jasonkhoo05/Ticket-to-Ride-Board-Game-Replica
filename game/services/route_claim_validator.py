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
        raise NotImplementedError("Route claim validation is not implemented yet.")

    def validate_route_available(self, route: "Route") -> bool:
        return route.is_available()

    def validate_enough_cards(
        self,
        player: "Player",
        route: "Route",
        chosen_cards: list["TrainCarCard"],
        chosen_colour: CardColour,
    ) -> bool:
        raise NotImplementedError("Card validation is not implemented yet.")

    def validate_enough_train_pieces(self, player: "Player", route: "Route") -> bool:
        return player.get_remaining_train_pieces() >= route.length

    def validate_turn_not_used(self, turn: "Turn") -> bool:
        return turn.can_claim_route()

    def validate_double_route_rule(self, route: "Route", player: "Player", game: "Game") -> bool:
        raise NotImplementedError("Double-route validation is not implemented yet.")
