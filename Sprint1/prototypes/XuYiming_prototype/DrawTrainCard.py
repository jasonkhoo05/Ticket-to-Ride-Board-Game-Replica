import random

class TrainCardDeck:
    def __init__(self):
        self.cards = [
            "Blue", "Blue", "Blue", "Blue", "Blue",
            "Red", "Red", "Red", "Red", "Red",
            "Green", "Green", "Green", "Green", "Green",
            "Yellow", "Yellow", "Yellow", "Yellow", "Yellow"
        ]
        random.shuffle(self.cards)

    def draw_card(self):
        if len(self.cards) == 0:
            raise ValueError("No cards left in the deck.")
        return self.cards.pop()

class Player:
    def __init__(self):
        self.hand_cards = []

    def add_card(self, card):
        self.hand_cards.append(card)

deck = TrainCardDeck()
player = Player()

input("\nPress Enter to start\n")
print("Drawing 2 train car cards...\n")

card1 = deck.draw_card()
player.add_card(card1)
print("Your card 1 is:", card1)

card2 = deck.draw_card()
player.add_card(card2)
print("Your card 2 is:", card2)

print("\nPlayer hand cards:", player.hand_cards)
print("Cards remaining in deck:", len(deck.cards))

input("\nPress Enter to quit")