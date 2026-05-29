"""Manual smoke tests for end-game and final scoring behaviour."""

from game.models.board import Board
from game.models.city import City
from game.models.game import Game
from game.models.player import Player
from game.models.route import Route
from game.cards.destination_ticket_card import DestinationTicketCard
from game.enums import Colour
from game.services.score_calculator import ScoreCalculator

#Use py -m game.tests.manual_test_end_game to test
def test_connected_ticket():
    """
    Check completed ticket scoring and end-game trigger behaviour.

    This test creates one claimed route connecting a destination ticket, checks
    city connectivity, verifies the end-game trigger threshold, calculates
    final scores, and confirms the winner.
    """
    city_a = City("A")
    city_b = City("B")

    player1 = Player(name="Player 1")
    player2 = Player(name="Player 2")

    route_ab = Route(
        length=1,
        colour_requirement=Colour.GRAY,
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
    print("Final score test:", player1.scoring_marker.score == 15)

    winner = game.determine_winner()
    print("Winner test:", winner == player1)


def test_uncompleted_ticket():
    """
    Check scoring for an uncompleted destination ticket.

    This test gives a player a destination ticket with no connecting routes and
    verifies that the ticket points are subtracted.
    """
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

    score_calculator = ScoreCalculator()
    print("Uncompleted ticket test:", score_calculator.calculate_destination_ticket_score(player1, board) == -5)


def test_final_round_flow():
    """
    Check final round turn countdown behaviour.

    This test starts the final round and advances turns until the final round is
    complete.
    """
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
    """
    Check winner fallback behaviour for tied scores.

    This test verifies that the current tie-break implementation returns the
    first tied player.
    """
    player1 = Player(name="Player 1")
    player2 = Player(name="Player 2")

    game = Game(players=[player1, player2])

    winner = game.determine_winner()
    print("Tie winner fallback test:", winner == player1)


def test_longest_path_bonus():
    """
    Check longest path bonus winner selection.

    This test gives one player a longer claimed path than the other and verifies
    that only that player receives longest-path winner status.
    """
    city_a = City("A")
    city_b = City("B")
    city_c = City("C")
    city_d = City("D")
    city_e = City("E")

    player1 = Player(name="Player 1")
    player2 = Player(name="Player 2")

    route_ab = Route(
        length=2,
        colour_requirement=Colour.GRAY,
        city_a=city_a,
        city_b=city_b,
        claimed_by=player1,
    )
    route_bc = Route(
        length=3,
        colour_requirement=Colour.GRAY,
        city_a=city_b,
        city_b=city_c,
        claimed_by=player1,
    )

    route_de = Route(
        length=1,
        colour_requirement=Colour.GRAY,
        city_a=city_d,
        city_b=city_e,
        claimed_by=player2,
    )

    board = Board(
        cities=[city_a, city_b, city_c, city_d, city_e],
        routes=[route_ab, route_bc, route_de],
    )

    score_calculator = ScoreCalculator()
    winners = score_calculator.calculate_longest_path_bonus([player1, player2], board)

    print("Longest path winner test:", winners == [player1])


def test_longest_path_bonus_applied():
    """
    Check that the longest path bonus is applied during final scoring.

    This test calculates final scores for a player with a completed destination
    ticket and the longest path bonus.
    """
    city_a = City("A")
    city_b = City("B")
    city_c = City("C")
    city_d = City("D")
    city_e = City("E")

    player1 = Player(name="Player 1")
    player2 = Player(name="Player 2")

    route_ab = Route(
        length=2,
        colour_requirement=Colour.GRAY,
        city_a=city_a,
        city_b=city_b,
        claimed_by=player1,
    )
    route_bc = Route(
        length=3,
        colour_requirement=Colour.GRAY,
        city_a=city_b,
        city_b=city_c,
        claimed_by=player1,
    )
    route_de = Route(
        length=1,
        colour_requirement=Colour.GRAY,
        city_a=city_d,
        city_b=city_e,
        claimed_by=player2,
    )

    board = Board(
        cities=[city_a, city_b, city_c, city_d, city_e],
        routes=[route_ab, route_bc, route_de],
    )

    ticket = DestinationTicketCard(from_city=city_a, to_city=city_c, points=5)
    player1.destination_tickets.append(ticket)

    game = Game(
        players=[player1, player2],
        board=board,
        current_player_index=0,
    )

    game.calculate_final_scores()
    print("Longest path bonus applied test:", player1.scoring_marker.score == 15)


def test_tied_longest_path_bonus():
    """
    Check tied longest path bonus behaviour.

    This test gives two players equally long paths and verifies that both are
    included for the longest path bonus.
    """
    city_a = City("A")
    city_b = City("B")
    city_c = City("C")
    city_d = City("D")
    city_e = City("E")
    city_f = City("F")

    player1 = Player(name="Player 1")
    player2 = Player(name="Player 2")

    route_ab = Route(
        length=2,
        colour_requirement=Colour.GRAY,
        city_a=city_a,
        city_b=city_b,
        claimed_by=player1,
    )
    route_bc = Route(
        length=3,
        colour_requirement=Colour.GRAY,
        city_a=city_b,
        city_b=city_c,
        claimed_by=player1,
    )

    route_de = Route(
        length=2,
        colour_requirement=Colour.GRAY,
        city_a=city_d,
        city_b=city_e,
        claimed_by=player2,
    )
    route_ef = Route(
        length=3,
        colour_requirement=Colour.GRAY,
        city_a=city_e,
        city_b=city_f,
        claimed_by=player2,
    )

    board = Board(
        cities=[city_a, city_b, city_c, city_d, city_e, city_f],
        routes=[route_ab, route_bc, route_de, route_ef],
    )

    game = Game(
        players=[player1, player2],
        board=board,
        current_player_index=0,
    )

    score_calculator = ScoreCalculator()
    bonus_winners = score_calculator.calculate_longest_path_bonus([player1, player2], board)

    both_in_bonus = (player1 in bonus_winners) and (player2 in bonus_winners)
    print("Tied longest path winners test:", both_in_bonus)

    game.calculate_final_scores()
    print("Player 1 tied bonus applied test:", player1.scoring_marker.score == 10)
    print("Player 2 tied bonus applied test:", player2.scoring_marker.score == 10)


def test_tie_break_by_completed_destination_tickets():
    """
    Check the completed-destination-ticket winner tie-break.

    This test gives both players the same score, then gives only one tied
    player a completed destination ticket so that player wins the tie-break.
    """
    city_a = City("A")
    city_b = City("B")
    city_c = City("C")
    city_d = City("D")

    player1 = Player(name="Player 1")
    player2 = Player(name="Player 2")

    player1.scoring_marker.score = 20
    player2.scoring_marker.score = 20

    route_ab = Route(
        length=2,
        colour_requirement=Colour.GRAY,
        city_a=city_a,
        city_b=city_b,
        claimed_by=player1,
    )

    board = Board(
        cities=[city_a, city_b, city_c, city_d],
        routes=[route_ab],
    )

    player1.destination_tickets.append(
        DestinationTicketCard(from_city=city_a, to_city=city_b, points=5)
    )

    player2.destination_tickets.append(
        DestinationTicketCard(from_city=city_c, to_city=city_d, points=5)
    )

    game = Game(
        players=[player1, player2],
        board=board,
        current_player_index=0,
    )

    winner = game.determine_winner()
    print("Completed destination ticket tie-break test:", winner == player1)


def test_tie_break_by_longest_path_bonus():
    """
    Check the longest-path winner tie-break after completed tickets are tied.

    This test keeps the tied players equal on score and completed tickets, then
    gives one player the longer claimed route path so that player wins.
    """
    city_a = City("A")
    city_b = City("B")
    city_c = City("C")
    city_d = City("D")
    city_e = City("E")
    city_f = City("F")

    player1 = Player(name="Player 1")
    player2 = Player(name="Player 2")

    player1.scoring_marker.score = 30
    player2.scoring_marker.score = 30

    route_ab = Route(
        length=2,
        colour_requirement=Colour.GRAY,
        city_a=city_a,
        city_b=city_b,
        claimed_by=player1,
    )

    route_cd = Route(
        length=2,
        colour_requirement=Colour.GRAY,
        city_a=city_c,
        city_b=city_d,
        claimed_by=player2,
    )

    route_de = Route(
        length=3,
        colour_requirement=Colour.GRAY,
        city_a=city_d,
        city_b=city_e,
        claimed_by=player2,
    )

    board = Board(
        cities=[city_a, city_b, city_c, city_d, city_e, city_f],
        routes=[route_ab, route_cd, route_de],
    )

    player1.destination_tickets.append(
        DestinationTicketCard(from_city=city_a, to_city=city_b, points=5)
    )

    player2.destination_tickets.append(
        DestinationTicketCard(from_city=city_c, to_city=city_e, points=5)
    )

    game = Game(
        players=[player1, player2],
        board=board,
        current_player_index=0,
    )

    winner = game.determine_winner()
    print("Longest path tie-break winner test:", winner == player2)


def main():
    """
    Run all manual end-game and final scoring smoke tests.

    Each helper test prints its own PASS or FAIL output for the behaviour it
    checks.
    """
    print("\n=== test_connected_ticket ===")
    test_connected_ticket()

    print("\n=== test_uncompleted_ticket ===")
    test_uncompleted_ticket()

    print("\n=== test_final_round_flow ===")
    test_final_round_flow()

    print("\n=== test_tied_winner ===")
    test_tied_winner()

    print("\n=== test_longest_path_bonus ===")
    test_longest_path_bonus()

    print("\n=== test_longest_path_bonus_applied ===")
    test_longest_path_bonus_applied()

    print("\n=== test_tied_longest_path_bonus ===")
    test_tied_longest_path_bonus()
    
    print("\n=== test_tie_break_by_completed_destination_tickets ===")
    test_tie_break_by_completed_destination_tickets()

    print("\n=== test_tie_break_by_longest_path_bonus ===")
    test_tie_break_by_longest_path_bonus()


if __name__ == "__main__":
    main()
