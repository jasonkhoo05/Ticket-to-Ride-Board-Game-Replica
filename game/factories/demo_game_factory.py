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
from game.rules.route_claim_rule import (
    FerryRouteClaimRule,
    RouteClaimRule,
    StandardRouteClaimRule,
)
from game.ui.board_layout import BoardLayout
from game.timer.timer_manager import TimerManager
from game.economy.economy_manager import EconomyManager
from game.economy.economy_rule import DefaultEconomyRule
from game.economy.route_economy_profile import RouteEconomyProfile


CityMap = dict[str, City]
RouteSpec = tuple[int, Colour, str, str] | tuple[int, Colour, str, str, int]
RouteGroupSpec = tuple[RouteSpec, ...]
TicketSpec = tuple[str, str, int]

TIMER_LIMIT_SECONDS = 15 * 60
DEFAULT_ECONOMY_RULE = DefaultEconomyRule()

CITY_POSITIONS: dict[str, tuple[int, int]] = {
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
}


ROUTE_GROUP_SPECS: tuple[RouteGroupSpec, ...] = (
    ((2, Colour.BLUE, "Regents park", "Baker Street"),),
    ((3, Colour.GREEN, "Regents park", "King's Cross"),),
    ((3, Colour.YELLOW, "Regents park", "British Museum"),),
    ((4, Colour.BLACK, "Baker Street", "Hyde Park"),),
    ((4, Colour.GRAY, "Baker Street", "Piccadilly Circus"),),
    ((4, Colour.ORANGE, "Baker Street", "British Museum"),),
    ((2, Colour.BLACK, "King's Cross", "British Museum"),),
    ((3, Colour.PINK, "King's Cross", "The Charterhouse"),),
    (
        (1, Colour.GRAY, "Covent Garden", "British Museum"),
        (1, Colour.GRAY, "Covent Garden", "British Museum"),
    ),
    ((4, Colour.BLUE, "British Museum", "The Charterhouse"),),
    ((2, Colour.GRAY, "British Museum", "Piccadilly Circus"),),
    ((1, Colour.BLACK, "The Charterhouse", "St Paul's"),),
    ((3, Colour.GREEN, "The Charterhouse", "Brick Lane"),),
    ((3, Colour.ORANGE, "Brick Lane", "St Paul's"),),
    ((3, Colour.BLUE, "Brick Lane", "Tower of London"),),
    (
        (1, Colour.GRAY, "St Paul's", "Globe Theatre"),
        (1, Colour.GRAY, "St Paul's", "Globe Theatre"),
    ),
    ((3, Colour.YELLOW, "St Paul's", "Tower of London"),),
    ((3, Colour.GRAY, "Globe Theatre", "Tower of London"),),
    ((2, Colour.PINK, "Globe Theatre", "Waterloo"),),
    ((2, Colour.GREEN, "Globe Theatre", "Elephant & Castle"),),
    ((2, Colour.ORANGE, "Elephant & Castle", "Waterloo"),),
    ((3, Colour.YELLOW, "Elephant & Castle", "Big Ben"),),
    ((3, Colour.BLACK, "Elephant & Castle", "Tower of London"),),
    ((1, Colour.BLUE, "Waterloo", "Big Ben"),),
    ((2, Colour.GRAY, "Waterloo", "Trafalgar Square"),),
    ((1, Colour.GRAY, "Big Ben", "Trafalgar Square"),),
    ((2, Colour.GREEN, "Big Ben", "Buckingham Palace"),),
    (
        (1, Colour.YELLOW, "Buckingham Palace", "Hyde Park"),
        (1, Colour.ORANGE, "Buckingham Palace", "Hyde Park"),
    ),
    ((2, Colour.GRAY, "Buckingham Palace", "Trafalgar Square"),),
    ((2, Colour.PINK, "Buckingham Palace", "Piccadilly Circus"),),
    (
        (1, Colour.ORANGE, "Piccadilly Circus", "Trafalgar Square"),
        (1, Colour.BLUE, "Piccadilly Circus", "Trafalgar Square"),
    ),
    (
        (1, Colour.GREEN, "Piccadilly Circus", "Covent Garden"),
        (1, Colour.YELLOW, "Piccadilly Circus", "Covent Garden"),
    ),
    (
        (1, Colour.BLACK, "Trafalgar Square", "Covent Garden"),
        (1, Colour.PINK, "Trafalgar Square", "Covent Garden"),
    ),
    (
        (3, Colour.BLUE, "Covent Garden", "Globe Theatre", 1),
            
    ),
    (
        (3, Colour.GRAY, "Covent Garden", "St Paul's"),
        (3, Colour.GRAY, "Covent Garden", "St Paul's"),
    ),
    (
        (2, Colour.GRAY, "Piccadilly Circus", "Hyde Park"),
        (2, Colour.GRAY, "Piccadilly Circus", "Hyde Park"),
    ),
)


DESTINATION_TICKET_SPECS: tuple[TicketSpec, ...] = (
    ("Regents park", "Tower of London", 6),
    ("King's Cross", "Elephant & Castle", 5),
    ("Baker Street", "Brick Lane", 4),
    ("Hyde Park", "St Paul's", 4),
    ("British Museum", "Big Ben", 3),
    ("The Charterhouse", "Waterloo", 4),
    ("St Paul's", "Buckingham Palace", 5),
    ("Brick Lane", "Piccadilly Circus", 6),
    ("Tower of London", "Hyde Park", 7),
    ("Globe Theatre", "Regents park", 5),
    ("Elephant & Castle", "King's Cross", 5),
    ("Waterloo", "Baker Street", 4),
    ("Big Ben", "The Charterhouse", 5),
    ("Buckingham Palace", "Brick Lane", 6),
    ("Trafalgar Square", "Tower of London", 4),
    ("Covent Garden", "Hyde Park", 3),
    ("Piccadilly Circus", "St Paul's", 4),
    ("Regents park", "Globe Theatre", 5),
    ("British Museum", "Elephant & Castle", 4),
    ("King's Cross", "Buckingham Palace", 5),
)


@dataclass(frozen=True, slots=True)
class DemoGameSetup:
    """
    Stores the demo game and its board layout.

    This data class is returned by DemoGameFactory after the demo game state has
    been created. It keeps the gameplay model and UI layout information together
    so the UI can render the board and interact with the game state.

    Attributes:
        game (Game): The configured game model.
        board_layout (BoardLayout): The board coordinates used by the UI.
    """

    game: Game
    board_layout: BoardLayout


class DemoGameFactory:
    """
    Creates a preconfigured demo game for the Ticket to Ride UI.

    This factory builds a playable demo setup by creating the board layout,
    cities, normal and ferry routes, players, destination ticket deck, timer
    manager, economy manager, and initial card state. The generated game is
    intended to be used by the UI as a ready-to-run starting state rather than
    being built manually in the interface code.
    """

    def create(self) -> DemoGameSetup:
        """
        Create and return a complete demo game setup.

        Returns:
            DemoGameSetup: The created game state together with its board layout.
        """
        board_layout = self._create_board_layout()
        cities = self._create_cities(board_layout)
        routes = self._create_routes(cities)
        game = self._create_game(cities, routes)

        self._deal_initial_state(game)
        return DemoGameSetup(game=game, board_layout=board_layout)

    def _create_board_layout(self) -> BoardLayout:
        """
        Create the board layout used by the UI.

        Returns:
            BoardLayout: The board layout containing city coordinates.
        """
        return BoardLayout(
            width=1200,
            height=760,
            city_positions=dict(CITY_POSITIONS),
        )

    def _create_cities(self, board_layout: BoardLayout) -> CityMap:
        """
        Create City objects from the board layout names.

        Args:
            board_layout (BoardLayout): The layout containing city names.

        Returns:
            CityMap: A dictionary mapping city names to City objects.
        """
        return {name: City(name) for name in board_layout.city_positions}

    def _create_routes(self, cities: CityMap) -> list[Route]:
        """
        Create all routes used by the demo game.

        Args:
            cities (CityMap): The cities that route endpoints refer to.

        Returns:
            list[Route]: The full route network for the board.
        """
        routes: list[Route] = []

        for route_group in ROUTE_GROUP_SPECS:
            if len(route_group) == 1:
                routes.append(self._create_route(cities, route_group[0]))
            else:
                routes.extend(self._create_parallel_routes(cities, route_group))

        return routes

    def _create_route(self, cities: CityMap, route_spec: RouteSpec) -> Route:
        """
        Create a single route from a route specification.

        Args:
            cities (CityMap): The available city objects.
            route_spec (RouteSpec): The route length, colour, city names, and
                optional number of required Locomotive symbols.

        Returns:
            Route: The created route.
        """
        length, colour, city_a_name, city_b_name = route_spec[:4]

        return Route(
            length=length,
            colour_requirement=colour,
            city_a=cities[city_a_name],
            city_b=cities[city_b_name],
            claim_rule=self._create_claim_rule(route_spec),
            economy_profile=self._create_route_economy_profile(route_spec),
        )
    
    def _create_claim_rule(self, route_spec: RouteSpec) -> RouteClaimRule:
        """
        Create the correct claim rule for a route specification.

        Args:
            route_spec (RouteSpec): The route specification. A fifth value
                means the route is a ferry and stores the number of required
                Locomotive symbols.

        Returns:
            RouteClaimRule: A standard or ferry route claim rule.
        """
        length = route_spec[0]
        required_locomotives = self._get_required_locomotives(route_spec)

        if required_locomotives < 0:
            raise ValueError("A route cannot require a negative number of Locomotives.")

        if required_locomotives > length:
            raise ValueError("A route cannot require more Locomotives than its length.")

        if required_locomotives == 0:
            return StandardRouteClaimRule()

        return FerryRouteClaimRule(required_locomotives=required_locomotives)

    def _create_route_economy_profile(
        self,
        route_spec: RouteSpec,
    ) -> RouteEconomyProfile:
        """Create the route economy profile for a route specification.

        Args:
            route_spec (RouteSpec): The route length, colour, city names, and
                optional required Locomotive symbols.

        Returns:
            RouteEconomyProfile: The money profile for the route.
        """
        return DEFAULT_ECONOMY_RULE.create_route_economy_profile(
            route_length=route_spec[0],
            required_locomotives=self._get_required_locomotives(route_spec),
        )

    def _get_required_locomotives(self, route_spec: RouteSpec) -> int:
        """Return the number of required Locomotives for a route specification.

        Args:
            route_spec (RouteSpec): The route data tuple, optionally containing
                a fifth ferry Locomotive requirement value.

        Returns:
            int: The required Locomotive count, or 0 for a standard route.
        """
        if len(route_spec) < 5:
            return 0
        return route_spec[4]

    def _create_parallel_routes(
        self,
        cities: CityMap,
        route_group: RouteGroupSpec,
    ) -> list[Route]:
        """
        Create linked parallel routes from a group of two route specifications.

        Args:
            cities (CityMap): The available city objects.
            route_group (RouteGroupSpec): Two route specifications that form a
                parallel route pair.

        Returns:
            list[Route]: The two created routes with their parallel references
                assigned.
        """
        first_route = self._create_route(cities, route_group[0])
        second_route = self._create_route(cities, route_group[1])

        first_route.parallel_route = second_route
        second_route.parallel_route = first_route
        return [first_route, second_route]

    def _create_players(self) -> list[Player]:
        """
        Create the demo players.

        Returns:
            list[Player]: The players used in the demo game.
        """
        return [
            Player(name="Player 1", piece_colour=Colour.BLUE),
            Player(name="Player 2", piece_colour=Colour.BLACK),
        ]

    def _create_destination_ticket_deck(
        self,
        cities: CityMap,
    ) -> DestinationTicketDeck:
        """
        Create and shuffle the destination ticket deck.

        Args:
            cities (CityMap): The cities referenced by the destination tickets.

        Returns:
            DestinationTicketDeck: The shuffled destination ticket deck.
        """
        cards = [
            DestinationTicketCard(cities[start], cities[end], points)
            for start, end, points in DESTINATION_TICKET_SPECS
        ]
        deck = DestinationTicketDeck(cards=cards)
        deck.shuffle()
        return deck

    def _create_game(self, cities: CityMap, routes: list[Route]) -> Game:
        """
        Create the game object and assign its board data.

        Args:
            cities (CityMap): The cities on the board.
            routes (list[Route]): The routes on the board.

        Returns:
            Game: The created game with players, tickets, cities, routes,
            player timers, and money accounts.
        """
        players = self._create_players()
        game = Game(
            players=players,
            destination_ticket_deck=self._create_destination_ticket_deck(cities),
            phase=GamePhase.SETUP,
            timer_manager=self._create_timer_manager(players),
            economy_manager=self._create_economy_manager(players),
        )
        game.board.cities = list(cities.values())
        game.board.routes = routes
        return game

    def _create_timer_manager(self, players: list[Player]) -> TimerManager:
        """Create the timer manager for the demo game.

        Args:
            players (list[Player]): The players that need timers.

        Returns:
            TimerManager: The manager with one timer for each player.
        """
        return TimerManager.create_for_players(
            players,
            timer_limit_seconds=TIMER_LIMIT_SECONDS,
        )

    def _create_economy_manager(self, players: list[Player]) -> EconomyManager:
        """Create the economy manager for the demo game.

        Args:
            players (list[Player]): The players that need money accounts.

        Returns:
            EconomyManager: The manager with one account for each player.
        """
        return EconomyManager.create_for_players(
            players,
            economy_rule=DEFAULT_ECONOMY_RULE,
        )

    def _deal_initial_state(self, game: Game) -> None:
        """
        Deal the initial cards and start destination ticket selection.

        This method reveals the initial face-up train car cards, deals four
        train car cards to each player, and then begins the initial destination
        ticket selection phase.

        Args:
            game (Game): The game whose initial player and card state will be set.

        Returns:
            None.
        """
        game.train_car_deck.reveal_initial_face_up()

        for player in game.players:
            player.hand.extend(game.train_car_deck.deal_initial_cards(4))

        game.begin_initial_destination_ticket_selection()
