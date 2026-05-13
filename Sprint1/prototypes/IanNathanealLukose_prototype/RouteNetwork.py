class City:
    def __init__(self, name):
        self.name = name
        self.connections = []
    
    def add_connection(self, other_city):
        self.connections.append(other_city)
    
    def display_connections(self):
        connected = [city.name for city in self.connections]
        print(f"{self.name} connects to: {', '.join(connected)}")

class RouteNetwork:
    def __init__(self):
        self.cities = {}
    
    def add_city(self, city_name):
        self.cities[city_name] = City(city_name)
    
    def connect_cities(self, city1, city2):
        if city1 in self.cities and city2 in self.cities:
            self.cities[city1].add_connection(self.cities[city2])
            self.cities[city2].add_connection(self.cities[city1])
            print(f"Connected {city1} to {city2}")
    
    def display_network(self):
        print("\n--- Route Network ---")
        for city_name in self.cities:
            self.cities[city_name].display_connections()
        print()

# Main
network = RouteNetwork()

input("Press Enter to start building the network\n")

# Add cities
cities = ["Paris", "Berlin", "Warsaw", "Moscow", "Lyon"]
for city in cities:
    network.add_city(city)
    print(f"Added city: {city}")

print("\nConnecting cities...\n")
network.connect_cities("Paris", "Berlin")
network.connect_cities("Berlin", "Warsaw")
network.connect_cities("Warsaw", "Moscow")
network.connect_cities("Paris", "Lyon")

network.display_network()

input("Press Enter to quit")