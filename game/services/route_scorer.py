"""Route scoring service."""


class RouteScorer:
    """Calculate points awarded for claimed routes.

    Attributes:
        POINTS_BY_LENGTH (dict[int, int]): Points awarded for each route
            length.
    """
    POINTS_BY_LENGTH = {
        1: 1,
        2: 2,
        3: 4,
        4: 7,
        5: 10,
        6: 15,
    }

    def get_points_for_length(self, length: int) -> int:
        """Get the points awarded for a route length.

        Args:
            length (int): The length of the route.

        Returns:
            int: The points awarded for the route length.
        """
        return self.POINTS_BY_LENGTH.get(length, 0)
