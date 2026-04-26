"""Factory for building the demo game state used by the UI."""

from __future__ import annotations

from dataclasses import dataclass

from game.cards.destination_ticket_card import DestinationTicketCard
from game.cards.destination_ticket_deck import DestinationTicketDeck
from game.enums import CardColour, CardColourOrGray, GamePhase
from game.models.city import City
from game.models.game import Game
from game.models.player import Player
from game.models.route import Route
from game.ui.board_layout import BoardLayout


@dataclass(frozen=True, slots=True)
class DemoGameSetup:
    game: Game
    board_layout: BoardLayout


class DemoGameFactory:
    def create(self) -> DemoGameSetup:
        board_layout = BoardLayout(
            width=850,
            height=520,
            city_positions={
                "London": (130, 130),
                "Oxford": (320, 220),
                "Bristol": (130, 360),
                "Bath": (320, 420),
                "Cardiff": (520, 340),
                "Swansea": (720, 230),
            },
        )

        cities = {
            name: City(name)
            for name in board_layout.city_positions
        }
        routes = [
            Route(3, CardColourOrGray.BLUE, cities["London"], cities["Oxford"]),
            Route(2, CardColourOrGray.RED, cities["Oxford"], cities["Bath"]),
            Route(4, CardColourOrGray.GRAY, cities["Bristol"], cities["Cardiff"]),
            Route(3, CardColourOrGray.GREEN, cities["Cardiff"], cities["Swansea"]),
        ]

        player = Player(name="Jason", piece_colour=CardColour.BLUE)
        other_player = Player(name="Ian", piece_colour=CardColour.RED)

        tickets = DestinationTicketDeck(
            cards=[
                DestinationTicketCard(cities["London"], cities["Bath"], 5),
                DestinationTicketCard(cities["Bristol"], cities["Swansea"], 7),
                DestinationTicketCard(cities["Oxford"], cities["Cardiff"], 4),
                DestinationTicketCard(cities["London"], cities["Cardiff"], 8),
                DestinationTicketCard(cities["Bath"], cities["Swansea"], 6),
                DestinationTicketCard(cities["London"], cities["Swansea"], 9),
                DestinationTicketCard(cities["Bristol"], cities["Bath"], 3),
                DestinationTicketCard(cities["Oxford"], cities["Swansea"], 6),
                DestinationTicketCard(cities["London"], cities["Bristol"], 4),
                DestinationTicketCard(cities["Cardiff"], cities["Bath"], 3),
            ]
        )
        tickets.shuffle()

        game = Game(players=[player, other_player], destination_ticket_deck=tickets, phase=GamePhase.SETUP)
        game.board.cities = list(cities.values())
        game.board.routes = routes
        self._deal_initial_state(game)
        return DemoGameSetup(game=game, board_layout=board_layout)

    def _deal_initial_state(self, game: Game) -> None:
        game.train_car_deck.reveal_initial_face_up()

        for player in game.players:
            player.hand.extend(game.train_car_deck.deal_initial_cards(4))
        game.begin_initial_destination_ticket_selection()
