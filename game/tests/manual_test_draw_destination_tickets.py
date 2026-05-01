"""Manual smoke test for drawing and keeping destination tickets."""

from game.cards.destination_ticket_card import DestinationTicketCard
from game.cards.destination_ticket_deck import DestinationTicketDeck
from game.enums import GamePhase, TurnActionType
from game.models.city import City
from game.models.game import Game
from game.models.player import Player
from game.models.turn import Turn

# To run this test: python -m game.tests.manual_test_draw_destination_tickets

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
    Run the manual destination ticket draw smoke test.

    This test checks drawing up to three destination tickets, keeping a valid
    subset, returning unkept tickets to the deck, clearing the pending
    selection, and drawing fewer than three cards when the deck is low.
    """
    player = Player(name="Jason")
    other_player = Player(name="Ian")

    ticket_1 = DestinationTicketCard(City("London"), City("Oxford"), 5)
    ticket_2 = DestinationTicketCard(City("Bristol"), City("Bath"), 4)
    ticket_3 = DestinationTicketCard(City("Cardiff"), City("Swansea"), 6)
    ticket_4 = DestinationTicketCard(City("York"), City("Leeds"), 3)

    deck = DestinationTicketDeck(cards=[ticket_1, ticket_2, ticket_3, ticket_4])
    game = Game(players=[player, other_player], destination_ticket_deck=deck, phase=GamePhase.IN_PROGRESS)
    game.current_turn = Turn(current_player=player)

    drawn = game.draw_destination_tickets(player)
    print_result("3 tickets drawn", len(drawn) == 3)
    print_result(
        "turn marked as DRAW_DESTINATION_TICKETS",
        game.current_turn.action_taken == TurnActionType.DRAW_DESTINATION_TICKETS,
    )
    print_result("1 ticket remains in deck after draw", game.destination_ticket_deck.remaining_count() == 1)

    game.confirm_destination_ticket_choice(player, drawn, kept=[ticket_1, ticket_3])
    print_result("player kept 2 destination tickets", player.destination_tickets == [ticket_1, ticket_3])
    print_result("returned ticket placed at bottom of deck", game.destination_ticket_deck.cards[-1] == ticket_2)
    print_result("pending selection cleared", not game.current_turn.has_pending_destination_ticket_selection())

    game.current_turn = Turn(current_player=other_player)
    short_draw = game.draw_destination_tickets(other_player)
    print_result("player draws remaining available tickets", len(short_draw) == 2)


if __name__ == "__main__":
    main()
