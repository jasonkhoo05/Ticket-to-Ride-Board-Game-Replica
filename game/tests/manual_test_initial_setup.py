"""Manual smoke test for the initial game setup flow."""

from game.enums import GamePhase
from game.factories.demo_game_factory import DemoGameFactory


def print_result(label: str, condition: bool) -> None:
    """
    Print a labelled PASS or FAIL result.

    Args:
        label (str): The behaviour being checked.
        condition (bool): Whether the behaviour passed.
    """
    print(f"{label}: {'PASS' if condition else 'FAIL'}")


def main() -> None:
    """
    Run the manual initial setup smoke test.

    This test checks that the demo game starts in setup, deals starting train
    cards, reveals face-up train cards, creates pending destination ticket
    choices, enforces the setup minimum keep rule, and advances into normal
    gameplay after both players choose starting tickets.
    """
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
    too_few_tickets = list(game.current_turn.pending_destination_tickets[:1])
    try:
        game.confirm_initial_destination_ticket_choice(first_player, too_few_tickets)
        kept_too_few = True
    except ValueError:
        kept_too_few = False
    print_result("setup rejects keeping fewer than two tickets", kept_too_few is False)
    print_result("setup remains on first player after invalid ticket choice", game.current_player_index == 0)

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
