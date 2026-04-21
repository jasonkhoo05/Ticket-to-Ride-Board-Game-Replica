from game.models.board import Board
from game.models.city import City
from game.models.game import Game
from game.models.player import Player
from game.models.route import Route
from game.cards.destination_ticket_card import DestinationTicketCard
from game.enums import CardColourOrGray

#Use py -m game.tests.test_end_game to test
def test_connected_ticket():
    city_a = City("A")
    city_b = City("B")

    player1 = Player(name="Player 1")
    player2 = Player(name="Player 2")

    route_ab = Route(
        length=1,
        colour_requirement=CardColourOrGray.GRAY,
        city_a=city_a,
        city_b=city_b,
        claimed_by=player1,
    )

    board = Board(
        cities=[city_a, city_b],
        routes=[route_ab],
    )

    ticket = DestinationTicketCard(from_city=city_a, to_city=city_b, points=5)
    player1.destination_tickets.append(ticket)

    game = Game(
        players=[player1, player2],
        board=board,
        current_player_index=0,
    )

    print("Connected test:", board.are_cities_connected(player1, city_a, city_b) is True)
    print("End-game trigger before test:", game.check_end_game_trigger() is False)

    player1.remaining_train_pieces = 2
    print("End-game trigger after test:", game.check_end_game_trigger() is True)

    game.calculate_final_scores()
    print("Final score test:", player1.scoring_marker.score == 5)

    winner = game.determine_winner()
    print("Winner test:", winner == player1)


def test_uncompleted_ticket():
    city_a = City("A")
    city_b = City("B")

    player1 = Player(name="Player 1")
    player2 = Player(name="Player 2")

    board = Board(
        cities=[city_a, city_b],
        routes=[],
    )

    ticket = DestinationTicketCard(from_city=city_a, to_city=city_b, points=5)
    player1.destination_tickets.append(ticket)

    game = Game(
        players=[player1, player2],
        board=board,
        current_player_index=0,
    )

    game.calculate_final_scores()
    print("Uncompleted ticket test:", player1.scoring_marker.score == -5)


def test_final_round_flow():
    player1 = Player(name="Player 1")
    player2 = Player(name="Player 2")

    game = Game(players=[player1, player2], current_player_index=0)

    game.start_final_round(player1)

    print("Phase test:", game.phase.name == "FINAL_ROUND")
    print("Turns remaining after start test:", game.final_round_turns_remaining == 2)

    game.advance_turn()
    print("Turns remaining after 1 advance test:", game.final_round_turns_remaining == 1)

    game.advance_turn()
    print("Turns remaining after 2 advances test:", game.final_round_turns_remaining == 0)
    print("Final round complete test:", game.is_final_round_complete() is True)


def test_tied_winner():
    player1 = Player(name="Player 1")
    player2 = Player(name="Player 2")

    game = Game(players=[player1, player2])

    winner = game.determine_winner()
    print("Tie winner fallback test:", winner == player1)


def main():
    print("\n=== test_connected_ticket ===")
    test_connected_ticket()

    print("\n=== test_uncompleted_ticket ===")
    test_uncompleted_ticket()

    print("\n=== test_final_round_flow ===")
    test_final_round_flow()

    print("\n=== test_tied_winner ===")
    test_tied_winner()
    


if __name__ == "__main__":
    main()