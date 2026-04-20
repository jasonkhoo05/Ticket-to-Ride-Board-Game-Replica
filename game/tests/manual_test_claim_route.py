from game.cards.locomotive_card import LocomotiveCard
from game.cards.train_car_card import TrainCarCard
from game.enums import CardColour, CardColourOrGray, TurnActionType
from game.models.city import City
from game.models.game import Game
from game.models.player import Player
from game.models.route import Route
from game.models.turn import Turn

# To run this test: python -m game.tests.manual_test_claim_route

def print_result(label: str, condition: bool) -> None:
    print(f"{label}: {'PASS' if condition else 'FAIL'}")


def main() -> None:
    player = Player(name="Jason")
    other_player = Player(name="Ian")

    route = Route(
        length=3,
        colour_requirement=CardColourOrGray.BLUE,
        city_a=City("London"),
        city_b=City("Oxford"),
    )

    blue1 = TrainCarCard(CardColour.BLUE)
    blue2 = TrainCarCard(CardColour.BLUE)
    loco = LocomotiveCard()

    player.hand.extend([blue1, blue2, loco])

    game = Game(players=[player, other_player])
    game.current_turn = Turn(current_player=player)

    result = game.claim_route(
        player=player,
        route=route,
        chosen_cards=[blue1, blue2, loco],
        chosen_colour=CardColour.BLUE,
    )

    print_result("claim_route returned True", result is True)
    print_result("route claimed by player", route.claimed_by == player)
    print_result("route added to player's claimed routes", route in player.claimed_routes)
    print_result("3 train pieces used", player.remaining_train_pieces == 42)
    print_result("score updated to 4", player.scoring_marker.score == 4)
    print_result(
        "turn marked as CLAIM_ROUTE",
        game.current_turn.action_taken == TurnActionType.CLAIM_ROUTE,
    )


if __name__ == "__main__":
    main()