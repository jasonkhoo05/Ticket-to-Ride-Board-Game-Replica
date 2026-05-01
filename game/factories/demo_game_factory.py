"""Factory for building the demo game state used by the UI."""

from __future__ import annotations

from dataclasses import dataclass

from game.cards.destination_ticket_card import DestinationTicketCard
from game.cards.destination_ticket_deck import DestinationTicketDeck
from game.enums import Colour, GamePhase
from game.models.city import City
from game.models.game import Game
from game.models.player import Player
from game.models.route import Route
from game.ui.board_layout import BoardLayout


@dataclass(frozen=True, slots=True)
class DemoGameSetup:
    """
    Stores the demo game and its board layout.

    This data class is returned by DemoGameFactory after the demo game state has
    been created. It keeps the gameplay model and UI layout information together
    so the UI can render the board and interact with the game state.
    """
    game: Game
    board_layout: BoardLayout


class DemoGameFactory:
    """
    Creates a preconfigured demo game for the Ticket to Ride UI.

    This factory builds a playable demo setup by creating the board layout,
    cities, routes, players, destination ticket deck, and initial card state.
    The generated game is intended to be used by the UI as a ready-to-run
    starting state rather than being built manually in the interface code.
    """
    def create(self) -> DemoGameSetup:
        """
        Create and return a complete demo game setup.

        The method defines the city positions for the UI, creates matching City
        objects, builds the route network, creates two demo players, prepares the
        destination ticket deck, assigns the board data to the game, and deals
        the initial cards and destination tickets.

        Returns:
            DemoGameSetup: The created game state together with its board layout.
        """
        board_layout = BoardLayout(
            width=1200,
            height=760,
            city_positions={
                "Regents park": (280, 100),
                "King's Cross": (520, 90),
                "Baker Street": (80, 235),
                "Hyde Park": (55, 450),
                "British Museum": (430, 250),
                "The Charterhouse": (760, 150),
                "St Paul's": (780, 270),
                "Brick Lane": (1010, 140),          
                "Tower of London": (1100, 370),
                "Globe Theatre": (790, 430),
                "Elephant & Castle": (800, 610),
                "Waterloo": (545, 470),
                "Big Ben": (420, 600),
                "Buckingham Palace": (220, 600),
                "Trafalgar Square": (400, 480),
                "Covent Garden": (470, 365),
                "Piccadilly Circus": (235, 355),
            },
        )

        cities = {name: City(name) for name in board_layout.city_positions}

        hyde_park_buckingham_yellow = Route(
            1,
            Colour.YELLOW,
            cities["Buckingham Palace"],
            cities["Hyde Park"],
        )
        hyde_park_buckingham_orange = Route(
            1,
            Colour.ORANGE,
            cities["Buckingham Palace"],
            cities["Hyde Park"],
        )

        hyde_park_buckingham_yellow.parallel_route = hyde_park_buckingham_orange
        hyde_park_buckingham_orange.parallel_route = hyde_park_buckingham_yellow

        
        piccadilly_circus_hyde_park_gray1 = Route(
            2, 
            Colour.GRAY,
            cities["Piccadilly Circus"],
            cities["Hyde Park"],
        )

        piccadilly_circus_hyde_park_gray2 = Route(
            2, 
            Colour.GRAY,
            cities["Piccadilly Circus"],
            cities["Hyde Park"],
        )

        piccadilly_circus_hyde_park_gray2.parallel_route = piccadilly_circus_hyde_park_gray1
        piccadilly_circus_hyde_park_gray1.parallel_route = piccadilly_circus_hyde_park_gray2


        piccadilly_circus_trafalgar_square_orange = Route(
            1,
            Colour.ORANGE,
            cities["Piccadilly Circus"],
            cities["Trafalgar Square"],
        )

        piccadilly_circus_trafalgar_square_blue = Route(
            1,
            Colour.BLUE,
            cities["Piccadilly Circus"],
            cities["Trafalgar Square"],
        )

        piccadilly_circus_trafalgar_square_orange.parallel_route = piccadilly_circus_trafalgar_square_blue
        piccadilly_circus_trafalgar_square_blue.parallel_route = piccadilly_circus_trafalgar_square_orange


        trafalgar_square_covent_garden_black = Route(
            1,
            Colour.BLACK,
            cities["Trafalgar Square"],
            cities["Covent Garden"],
        )

        trafalgar_square_covent_garden_pink = Route(
            1,
            Colour.PINK,
            cities["Trafalgar Square"],
            cities["Covent Garden"],
        )

        trafalgar_square_covent_garden_black.parallel_route = trafalgar_square_covent_garden_pink
        trafalgar_square_covent_garden_pink.parallel_route = trafalgar_square_covent_garden_black   


        piccadilly_circus_covent_garden_green = Route(
            1,
            Colour.GREEN,
            cities["Piccadilly Circus"],
            cities["Covent Garden"],
        )

        piccadilly_circus_covent_garden_yellow = Route(
            1,
            Colour.YELLOW,
            cities["Piccadilly Circus"],
            cities["Covent Garden"],
        )

        piccadilly_circus_covent_garden_green.parallel_route = piccadilly_circus_covent_garden_yellow
        piccadilly_circus_covent_garden_yellow.parallel_route = piccadilly_circus_covent_garden_green

        covent_garden_st_pauls_gray1 = Route(
            3,
            Colour.GRAY,
            cities["Covent Garden"],
            cities["St Paul's"],
        )

        covent_garden_st_pauls_gray2 = Route(
            3,
            Colour.GRAY,
            cities["Covent Garden"],
            cities["St Paul's"],
        )

        covent_garden_st_pauls_gray1.parallel_route = covent_garden_st_pauls_gray2
        covent_garden_st_pauls_gray2.parallel_route = covent_garden_st_pauls_gray1

        covent_garden_british_museum_gray1 = Route(
            1,
            Colour.GRAY,
            cities["Covent Garden"],
            cities["British Museum"],
        )

        covent_garden_british_museum_gray2 = Route(
            1,
            Colour.GRAY,
            cities["Covent Garden"],
            cities["British Museum"],
        )

        covent_garden_british_museum_gray1.parallel_route = covent_garden_british_museum_gray2
        covent_garden_british_museum_gray2.parallel_route = covent_garden_british_museum_gray1

        st_pauls_globe_theatre_gray1 = Route(
            1,
            Colour.GRAY,
            cities["St Paul's"],
            cities["Globe Theatre"],
        )

        st_pauls_globe_theatre_gray2 = Route(
            1,
            Colour.GRAY,
            cities["St Paul's"],
            cities["Globe Theatre"],
        )

        st_pauls_globe_theatre_gray1.parallel_route = st_pauls_globe_theatre_gray2
        st_pauls_globe_theatre_gray2.parallel_route = st_pauls_globe_theatre_gray1


        routes = [
            Route(2, Colour.BLUE, cities["Regents park"], cities["Baker Street"]),
            Route(3, Colour.GREEN, cities["Regents park"], cities["King's Cross"]),
            Route(3, Colour.YELLOW, cities["Regents park"], cities["British Museum"]),
            Route(4, Colour.BLACK, cities["Baker Street"], cities["Hyde Park"]),
            Route(4, Colour.GRAY, cities["Baker Street"], cities["Piccadilly Circus"]),
            Route(4, Colour.ORANGE, cities["Baker Street"], cities["British Museum"]),
            Route(2, Colour.BLACK, cities["King's Cross"], cities["British Museum"]),
            Route(3, Colour.PINK, cities["King's Cross"], cities["The Charterhouse"]),
            covent_garden_british_museum_gray1,
            covent_garden_british_museum_gray2,
            Route(4, Colour.BLUE, cities["British Museum"], cities["The Charterhouse"]),
            Route(2, Colour.GRAY, cities["British Museum"], cities["Piccadilly Circus"]),
            Route(1, Colour.BLACK, cities["The Charterhouse"], cities["St Paul's"]),
            Route(3, Colour.GREEN, cities["The Charterhouse"], cities["Brick Lane"]),
            Route(3, Colour.ORANGE, cities["Brick Lane"], cities["St Paul's"]),
            Route(3, Colour.BLUE, cities["Brick Lane"], cities["Tower of London"]),
            st_pauls_globe_theatre_gray1,
            st_pauls_globe_theatre_gray2,
            Route(3, Colour.YELLOW, cities["St Paul's"], cities["Tower of London"]),
            Route(3, Colour.GRAY, cities["Globe Theatre"], cities["Tower of London"]),
            Route(2, Colour.PINK, cities["Globe Theatre"], cities["Waterloo"]),
            Route(2, Colour.GREEN, cities["Globe Theatre"], cities["Elephant & Castle"]),
            Route(2, Colour.ORANGE, cities["Elephant & Castle"], cities["Waterloo"]),
            Route(3, Colour.YELLOW, cities["Elephant & Castle"], cities["Big Ben"]),
            Route(3, Colour.BLACK, cities["Elephant & Castle"], cities["Tower of London"]),
            Route(1, Colour.BLUE, cities["Waterloo"], cities["Big Ben"]),
            Route(2, Colour.GRAY, cities["Waterloo"], cities["Trafalgar Square"]),
            Route(1, Colour.GRAY, cities["Big Ben"], cities["Trafalgar Square"]),
            Route(2, Colour.GREEN, cities["Big Ben"], cities["Buckingham Palace"]),
            hyde_park_buckingham_yellow,
            hyde_park_buckingham_orange,
            Route(2, Colour.GRAY, cities["Buckingham Palace"], cities["Trafalgar Square"]),
            Route(2, Colour.PINK, cities["Buckingham Palace"], cities["Piccadilly Circus"]),
            piccadilly_circus_trafalgar_square_orange,
            piccadilly_circus_trafalgar_square_blue,
            piccadilly_circus_covent_garden_green,
            piccadilly_circus_covent_garden_yellow,
            trafalgar_square_covent_garden_black,
            trafalgar_square_covent_garden_pink,
            covent_garden_st_pauls_gray1,
            covent_garden_st_pauls_gray2,
            piccadilly_circus_hyde_park_gray1,
            piccadilly_circus_hyde_park_gray2,
        ]

        player = Player(name="Player 1", piece_colour=Colour.BLUE)
        other_player = Player(name="Player 2", piece_colour=Colour.BLACK)

        tickets = DestinationTicketDeck(
            cards=[
                DestinationTicketCard(cities["Regents park"], cities["Tower of London"], 6),
                DestinationTicketCard(cities["King's Cross"], cities["Elephant & Castle"], 5),
                DestinationTicketCard(cities["Baker Street"], cities["Brick Lane"], 4),
                DestinationTicketCard(cities["Hyde Park"], cities["St Paul's"], 4),
                DestinationTicketCard(cities["British Museum"], cities["Big Ben"], 3),
                DestinationTicketCard(cities["The Charterhouse"], cities["Waterloo"], 4),
                DestinationTicketCard(cities["St Paul's"], cities["Buckingham Palace"], 5),
                DestinationTicketCard(cities["Brick Lane"], cities["Piccadilly Circus"], 6),
                DestinationTicketCard(cities["Tower of London"], cities["Hyde Park"], 7),
                DestinationTicketCard(cities["Globe Theatre"], cities["Regents park"], 5),
                DestinationTicketCard(cities["Elephant & Castle"], cities["King's Cross"], 5),
                DestinationTicketCard(cities["Waterloo"], cities["Baker Street"], 4),
                DestinationTicketCard(cities["Big Ben"], cities["The Charterhouse"], 5),
                DestinationTicketCard(cities["Buckingham Palace"], cities["Brick Lane"], 6),
                DestinationTicketCard(cities["Trafalgar Square"], cities["Tower of London"], 4),
                DestinationTicketCard(cities["Covent Garden"], cities["Hyde Park"], 3),
                DestinationTicketCard(cities["Piccadilly Circus"], cities["St Paul's"], 4),
                DestinationTicketCard(cities["Regents park"], cities["Globe Theatre"], 5),
                DestinationTicketCard(cities["British Museum"], cities["Elephant & Castle"], 4),
                DestinationTicketCard(cities["King's Cross"], cities["Buckingham Palace"], 5),
            ]
        )
        tickets.shuffle()

        game = Game(players=[player, other_player], destination_ticket_deck=tickets, phase=GamePhase.SETUP)
        game.board.cities = list(cities.values())
        game.board.routes = routes
        self._deal_initial_state(game)
        return DemoGameSetup(game=game, board_layout=board_layout)

    def _deal_initial_state(self, game: Game) -> None:
        """
        Deal the initial cards and start destination ticket selection.

        This method reveals the initial face-up train car cards, deals four
        train car cards to each player, and then begins the initial destination
        ticket selection phase.

        Args:
            game (Game): The game whose initial player and card state will be set.

        Returns:
            None
        """
        game.train_car_deck.reveal_initial_face_up()

        for player in game.players:
            player.hand.extend(game.train_car_deck.deal_initial_cards(4))
        game.begin_initial_destination_ticket_selection()
