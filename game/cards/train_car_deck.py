"""Train car deck model for managing train car cards during the game."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from game.cards.locomotive_card import LocomotiveCard
from game.cards.train_car_card import TrainCarCard
from game.enums import Colour


@dataclass(slots=True)
class TrainCarDeck:
    """
    Represents the train car card deck used in Ticket to Ride.

    This class manages the draw pile, face-up cards, and discard pile for train
    car cards. It supports dealing initial cards, drawing blind cards, drawing
    face-up cards, replacing face-up cards, discarding used cards, and reshuffling
    discarded cards back into the draw pile when needed.

    Attributes:
        draw_pile (list[TrainCarCard]): The hidden cards available for blind
            draws and market replacements.
        face_up_cards (list[TrainCarCard]): The visible train card market.
        discard_pile (list[TrainCarCard]): Spent cards waiting to be reshuffled.
    """

    draw_pile: list[TrainCarCard] = field(default_factory=list)
    face_up_cards: list[TrainCarCard] = field(default_factory=list)
    discard_pile: list[TrainCarCard] = field(default_factory=list)

    def __post_init__(self) -> None:
        """
        Initialise the train car deck after object creation.

        If no draw pile is provided, a new deck is created and shuffled. This
        allows the deck to be created with default game cards while still
        supporting custom test decks when needed.

        Returns:
            None
        """
        if not self.draw_pile:
            self.draw_pile = self._create_standard_deck()
            self.shuffle()

    def _create_standard_deck(self) -> list[TrainCarCard]:
        """
        Create the default train car deck for this implementation.

        The deck contains regular coloured train car cards and locomotive cards.
        Locomotive cards are created separately because they use different
        matching behaviour from normal train car cards.

        Returns:
            list[TrainCarCard]: The created train car card deck.
        """
        cards: list[TrainCarCard] = []

        regular_colours = [
            Colour.BLUE,
            Colour.GREEN,
            Colour.YELLOW,
            Colour.BLACK,
            Colour.ORANGE,
            Colour.PINK,
        ]

        for colour in regular_colours:
            for _ in range(6):
                cards.append(TrainCarCard(colour=colour))

        for _ in range(8):
            cards.append(LocomotiveCard())

        return cards

    def shuffle(self) -> None:
        """
        Randomly shuffle the draw pile.

        Returns:
            None
        """
        random.shuffle(self.draw_pile)

    def deal_initial_cards(self, count: int) -> list[TrainCarCard]:
        """
        Deal a number of train car cards from the draw pile.

        This is normally used during game setup to give each player their
        starting hand of train car cards.

        Args:
            count (int): The number of train car cards to deal.

        Returns:
            list[TrainCarCard]: The cards dealt from the draw pile.

        Raises:
            ValueError: If there are no cards left to draw.
        """
        dealt_cards: list[TrainCarCard] = []

        for _ in range(count):
            dealt_cards.append(self.draw_blind())

        return dealt_cards

    def reveal_initial_face_up(self) -> None:
        """
        Reveal the initial set of face-up train car cards.

        Up to five cards are drawn from the draw pile and placed into the
        face-up card area. After revealing the cards, the locomotive reset rule
        is checked.

        Returns:
            None
        """
        self.face_up_cards = []

        for _ in range(5):
            if self.remaining_count() == 0:
                break
            self.face_up_cards.append(self.draw_blind())

        self.reset_face_up_if_needed()

    def draw_blind(self) -> TrainCarCard:
        """
        Draw one train car card from the draw pile.

        If the draw pile is empty, the discard pile is reshuffled into a new
        draw pile first. If there are still no cards available, an error is
        raised.

        Returns:
            TrainCarCard: The card drawn from the draw pile.

        Raises:
            ValueError: If there are no train car cards left to draw.
        """
        if not self.draw_pile:
            self._reshuffle_discards_into_draw_pile()

        if not self.draw_pile:
            raise ValueError("No train car cards left to draw.")

        return self.draw_pile.pop()

    def draw_face_up(self, index: int) -> TrainCarCard:
        """
        Draw a face-up train car card by its index.

        The selected face-up card is removed, replaced with a new card from the
        draw pile if possible, and the locomotive reset rule is checked.

        Args:
            index (int): The index of the face-up card to draw.

        Returns:
            TrainCarCard: The selected face-up train car card.

        Raises:
            IndexError: If the selected index is outside the face-up card list.
        """
        if index < 0 or index >= len(self.face_up_cards):
            raise IndexError("Face-up card index out of range.")

        card = self.face_up_cards.pop(index)
        self.replace_face_up(index)
        self.reset_face_up_if_needed()
        return card

    def replace_face_up(self, index: int) -> None:
        """
        Replace a removed face-up card with a new card from the draw pile.

        If the draw pile is empty, no replacement card is added. The new card is
        inserted at the same position when possible, otherwise it is appended to
        the end of the face-up card list.

        Args:
            index (int): The position where the replacement card should be added.

        Returns:
            None
        """
        if self.remaining_count() == 0:
            return

        new_card = self.draw_blind()

        if index >= len(self.face_up_cards):
            self.face_up_cards.append(new_card)
        else:
            self.face_up_cards.insert(index, new_card)

    def discard(self, cards: list[TrainCarCard]) -> None:
        """
        Add used train car cards to the discard pile.

        This is normally called after a player spends train car cards to claim a
        route.

        Args:
            cards (list[TrainCarCard]): The cards to discard.

        Returns:
            None
        """
        self.discard_pile.extend(cards)

    def reset_face_up_if_needed(self) -> None:
        """
        Reset the face-up cards if three or more are locomotive cards.

        According to the Ticket to Ride train card drawing rule, if three or more
        of the five face-up cards are locomotives, all face-up cards should be
        discarded and replaced with a new set of face-up cards.

        Returns:
            None
        """
        locomotive_count = sum(
            1 for card in self.face_up_cards if isinstance(card, LocomotiveCard)
        )

        if locomotive_count >= 3:
            self.discard_pile.extend(self.face_up_cards)
            self.face_up_cards = []

            for _ in range(5):
                if self.remaining_count() == 0:
                    break
                self.face_up_cards.append(self.draw_blind())

    def remaining_count(self) -> int:
        """
        Return the number of cards remaining in the draw pile.

        Returns:
            int: The number of train car cards left in the draw pile.
        """
        return len(self.draw_pile)

    def _reshuffle_discards_into_draw_pile(self) -> None:
        """
        Reshuffle the discard pile into the draw pile.

        This is used when the draw pile is empty but discarded train car cards
        are available. The discard pile is cleared after its cards are moved into
        the draw pile.

        Returns:
            None
        """
        if not self.discard_pile:
            return

        self.draw_pile = list(self.discard_pile)
        self.discard_pile.clear()
        self.shuffle()
