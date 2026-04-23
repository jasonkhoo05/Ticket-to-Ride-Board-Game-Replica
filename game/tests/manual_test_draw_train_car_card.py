from game.cards.train_car_deck import TrainCarDeck
from game.models.game import Game
from game.models.player import Player
from game.models.turn import Turn
from game.cards.locomotive_card import LocomotiveCard
from game.cards.train_car_card import TrainCarCard
from game.enums import CardColour


#Use py -m game.tests.manual_test_draw_train_car_card to test

def test_initial_deck_size():
    deck = TrainCarDeck()
    print("Initial draw pile size test:", deck.remaining_count() == 110)
    print("Initial face-up cards test:", len(deck.face_up_cards) == 0)
    print("Initial discard pile test:", len(deck.discard_pile) == 0)


def test_deal_initial_cards():
    deck = TrainCarDeck()
    dealt_cards = deck.deal_initial_cards(4)

    print("Deal 4 cards count test:", len(dealt_cards) == 4)
    print("Draw pile after dealing 4 test:", deck.remaining_count() == 106)


def test_reveal_initial_face_up():
    deck = TrainCarDeck()
    deck.reveal_initial_face_up()

    print("Reveal 5 face-up cards test:", len(deck.face_up_cards) == 5)
    print("Draw pile after reveal test:", deck.remaining_count() == 105)


def test_draw_blind():
    deck = TrainCarDeck()
    before = deck.remaining_count()
    drawn_card = deck.draw_blind()
    after = deck.remaining_count()

    print("Draw blind returns card test:", drawn_card is not None)
    print("Draw pile decreases by 1 test:", after == before - 1)


def test_draw_face_up():
    deck = TrainCarDeck()
    deck.reveal_initial_face_up()

    before_face_up = len(deck.face_up_cards)
    before_draw_pile = deck.remaining_count()

    drawn_card = deck.draw_face_up(0)

    after_face_up = len(deck.face_up_cards)
    after_draw_pile = deck.remaining_count()

    print("Draw face-up returns card test:", drawn_card is not None)
    print("Face-up count stays 5 test:", after_face_up == 5)
    print("Draw pile decreases by 1 when replacing face-up test:", after_draw_pile == before_draw_pile - 1)
    print("Face-up size unchanged test:", before_face_up == after_face_up)


def test_blind_draw():
    player1 = Player(name="Player 1")
    player2 = Player(name="Player 2")
    game = Game(players=[player1, player2], current_player_index=0)
    game.current_turn = Turn(current_player=player1)

    before_hand = len(player1.hand)
    before_draw_pile = game.train_car_deck.remaining_count()

    card = game.draw_train_car_card(player1)

    print("Blind draw returns card test:", card is not None)
    print("Blind draw adds to hand test:", len(player1.hand) == before_hand + 1)
    print("Blind draw reduces deck test:", game.train_car_deck.remaining_count() == before_draw_pile - 1)
    print("Draw count after blind draw test:", game.current_turn.drawn_train_cards_count == 1)


def test_face_up_draw():
    player1 = Player(name="Player 1")
    player2 = Player(name="Player 2")
    game = Game(players=[player1, player2], current_player_index=0)
    game.current_turn = Turn(current_player=player1)
    game.train_car_deck.reveal_initial_face_up()

    before_hand = len(player1.hand)
    before_face_up = len(game.train_car_deck.face_up_cards)

    card = game.draw_train_car_card(player1, face_up_index=0)

    print("Face-up draw returns card test:", card is not None)
    print("Face-up draw adds to hand test:", len(player1.hand) == before_hand + 1)
    print("Face-up count stays same test:", len(game.train_car_deck.face_up_cards) == before_face_up)
    print("Draw count after face-up draw test:", game.current_turn.drawn_train_cards_count == 1)


def test_face_up_locomotive_limits_second_draw():
    player1 = Player(name="Player 1")
    player2 = Player(name="Player 2")
    game = Game(players=[player1, player2], current_player_index=0)
    game.current_turn = Turn(current_player=player1)

    game.train_car_deck.face_up_cards = [LocomotiveCard()]
    while len(game.train_car_deck.face_up_cards) < 5:
        game.train_car_deck.face_up_cards.append(game.train_car_deck.draw_blind())

    first_card = game.draw_train_car_card(player1, face_up_index=0)
    second_card = game.draw_train_car_card(player1)

    print("First card is locomotive test:", isinstance(first_card, LocomotiveCard))
    print("Face-up locomotive flag test:", game.current_turn.face_up_locomotive_drawn is True)
    print("Second draw blocked after face-up locomotive test:", second_card is None)


def test_blind_locomotive_allows_second_draw():
    player1 = Player(name="Player 1")
    player2 = Player(name="Player 2")

    game = Game(players=[player1, player2], current_player_index=0)
    game.current_turn = Turn(current_player=player1)

    # Force the top of the draw pile to be a locomotive.
    game.train_car_deck.draw_pile.append(LocomotiveCard())

    first_card = game.draw_train_car_card(player1)
    second_card = game.draw_train_car_card(player1)

    print("Blind locomotive first card test:", isinstance(first_card, LocomotiveCard))
    print("Blind locomotive does not set face-up flag test:", game.current_turn.face_up_locomotive_drawn is False)
    print("Second draw allowed after blind locomotive test:", second_card is not None)
    print("Draw count becomes 2 test:", game.current_turn.drawn_train_cards_count == 2)


def test_replacement_locomotive_cannot_be_taken_as_second_draw():
    player1 = Player(name="Player 1")
    player2 = Player(name="Player 2")

    game = Game(players=[player1, player2], current_player_index=0)
    game.current_turn = Turn(current_player=player1)

    # Prepare face-up cards manually so the first card is a normal train card.
    game.train_car_deck.face_up_cards = [
        TrainCarCard(colour=CardColour.RED),
        TrainCarCard(colour=CardColour.BLUE),
        TrainCarCard(colour=CardColour.GREEN),
        TrainCarCard(colour=CardColour.YELLOW),
        TrainCarCard(colour=CardColour.BLACK),
    ]

    # Force the replacement card for the first face-up draw to be a locomotive.
    game.train_car_deck.draw_pile.append(LocomotiveCard())

    first_card = game.draw_train_car_card(player1, face_up_index=0)

    # After drawing the first normal face-up card, the replacement at index 0 should be a locomotive.
    replacement_is_locomotive = isinstance(game.train_car_deck.face_up_cards[0], LocomotiveCard)

    second_card = game.draw_train_car_card(player1, face_up_index=0)

    print("First face-up normal card test:", isinstance(first_card, TrainCarCard) and not isinstance(first_card, LocomotiveCard))
    print("Replacement becomes locomotive test:", replacement_is_locomotive)
    print("Second draw blocked for replacement locomotive test:", second_card is None)


def main():
    print("\n=== test_initial_deck_size ===")
    test_initial_deck_size()

    print("\n=== test_deal_initial_cards ===")
    test_deal_initial_cards()

    print("\n=== test_reveal_initial_face_up ===")
    test_reveal_initial_face_up()

    print("\n=== test_draw_blind ===")
    test_draw_blind()

    print("\n=== test_draw_face_up ===")
    test_draw_face_up()

    print("\n=== test_blind_draw ===")
    test_blind_draw()

    print("\n=== test_face_up_draw ===")
    test_face_up_draw()

    print("\n=== test_face_up_locomotive_limits_second_draw ===")
    test_face_up_locomotive_limits_second_draw()

    print("\n=== test_blind_locomotive_allows_second_draw ===")
    test_blind_locomotive_allows_second_draw()

    print("\n=== test_replacement_locomotive_cannot_be_taken_as_second_draw ===")
    test_replacement_locomotive_cannot_be_taken_as_second_draw()



if __name__ == "__main__":
    main()