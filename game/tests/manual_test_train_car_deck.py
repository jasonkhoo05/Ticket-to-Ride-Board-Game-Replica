from game.cards.train_car_deck import TrainCarDeck



#Use py -m game.tests.manual_test_train_car_deck to test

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


if __name__ == "__main__":
    main()