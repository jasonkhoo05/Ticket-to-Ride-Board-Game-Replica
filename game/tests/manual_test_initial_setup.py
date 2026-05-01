from game.enums import GamePhase
from game.factories.demo_game_factory import DemoGameFactory


def print_result(label: str, condition: bool) -> None:
    print(f"{label}: {'PASS' if condition else 'FAIL'}")


def main() -> None:
    setup = DemoGameFactory().create()
    game = setup.game

    print_result("game starts in setup", game.phase == GamePhase.SETUP)
    print_result("two players created", len(game.players) == 2)
    print_result("current turn assigned", game.current_turn is not None)
    print_result("face-up train cards revealed", len(game.train_car_deck.face_up_cards) == 5)
    print_result("setup player has pending starting tickets", len(game.current_turn.pending_destination_tickets) == 3)

    for index, player in enumerate(game.players, start=1):
        print_result(f"player {index} has 4 initial train cards", len(player.hand) == 4)
        print_result(f"player {index} starts with no confirmed destination tickets yet", len(player.destination_tickets) == 0)
        print_result(f"player {index} has a piece colour", player.piece_colour is not None)
        print_result(f"player {index} starts with 17 bus pieces", player.remaining_train_pieces == 17)

    first_player = game.players[0]
    first_selection = list(game.current_turn.pending_destination_tickets[:2])
    game.confirm_initial_destination_ticket_choice(first_player, first_selection)
    print_result("setup advances to second player", game.current_player_index == 1)
    print_result("first player kept two starting tickets", len(first_player.destination_tickets) == 2)

    second_player = game.players[1]
    second_selection = list(game.current_turn.pending_destination_tickets[:2])
    game.confirm_initial_destination_ticket_choice(second_player, second_selection)
    print_result("setup finishes in progress phase", game.phase == GamePhase.IN_PROGRESS)
    print_result("turn returns to first player after setup", game.current_player_index == 0)
    print_result("second player kept two starting tickets", len(second_player.destination_tickets) == 2)


if __name__ == "__main__":
    main()
