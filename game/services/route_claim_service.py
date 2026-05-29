"""Service for applying successful route claims to the game state."""

from __future__ import annotations

from typing import TYPE_CHECKING

from game.enums import Colour, TurnActionType
from game.services.route_claim_validator import RouteClaimValidator
from game.services.route_scorer import RouteScorer

if TYPE_CHECKING:
    from game.cards.train_car_card import TrainCarCard
    from game.models.game import Game
    from game.models.player import Player
    from game.models.route import Route


class RouteClaimService:
    """Handle the state changes required when a player claims a route."""

    def claim_route(
        self,
        game: "Game",
        player: "Player",
        route: "Route",
        chosen_cards: list["TrainCarCard"],
        chosen_colour: Colour,
    ) -> bool:
        """Attempt to claim a route for a player.

        Args:
            game (Game): The game session being updated.
            player (Player): The player attempting to claim the route.
            route (Route): The route being claimed.
            chosen_cards (list[TrainCarCard]): The cards used to claim the route.
            chosen_colour (Colour): The colour chosen to claim the route.

        Returns:
            bool: True if the route was successfully claimed, otherwise False.
        """
        validator = RouteClaimValidator()
        if not validator.can_claim(player, route, chosen_cards, chosen_colour, game):
            return False

        game.economy_manager.pay_route_claim_cost(player, route)
        route.claim_by(player)
        player.remove_cards(chosen_cards)
        game.train_car_deck.discard(list(chosen_cards))
        player.use_train_pieces(route.length)
        player.add_claimed_route(route)
        self._award_route_points(player, route)
        self._mark_route_claim_action(game)

        if player.is_bankrupt():
            game.economy_manager.handle_bankruptcy(player, game)

        return True

    def _award_route_points(self, player: "Player", route: "Route") -> None:
        """Award route points to the player."""
        points = RouteScorer().get_points_for_length(route.length)
        player.scoring_marker.add_points(points)

    def _mark_route_claim_action(self, game: "Game") -> None:
        """Mark the current turn as having claimed a route."""
        if game.current_turn is not None:
            game.current_turn.mark_action_taken(TurnActionType.CLAIM_ROUTE)