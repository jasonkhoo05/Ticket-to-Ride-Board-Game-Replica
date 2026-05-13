class Route:
    def __init__(self, route_id, city1, city2, length):
        self.route_id = route_id
        self.city1 = city1
        self.city2 = city2
        self.length = length

class TrainCarPiece:
    def __init__(self, piece_colour):
        self.piece_colour = piece_colour
        self.is_placed = False
        self.current_route = None

    def place_on_route(self, route):
        if self.is_placed:
            raise ValueError("This train car piece is already placed.")
        self.is_placed = True
        self.current_route = route

    def display_info(self):
        if self.current_route is None:
            print("TrainCarPiece Colour:", self.piece_colour)
            print("Status: Not placed")
        else:
            print("TrainCarPiece ID:", self.piece_colour)
            print("Status: Placed")
            print("Route:", self.current_route.city1, "-", self.current_route.city2)

colour = input("Enter the colour of the train car piece: ")
route1 = Route("R1", "Paris", "Berlin", 3)
piece1 = TrainCarPiece(colour)

piece1.display_info()
print("\nPlacing your piece on Route 1...\n")
piece1.place_on_route(route1)

piece1.display_info()
input("Press Enter to quit")