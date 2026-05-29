"""Route scoring service."""


class RouteScorer:
    """
    Calculates score values for claimed routes.

    This service stores the Ticket to Ride route scoring table and provides a
    helper method for converting a route length into the number of points
    awarded when that route is claimed.

    Attributes:
        POINTS_BY_LENGTH (dict[int, int]): Route length to score lookup table.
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
        """
        Return the points awarded for a route of the given length.

        Args:
            length (int): The number of train pieces required by the route.

        Returns:
            int: The points awarded for the route length, or 0 if the length is
            not in the scoring table.
        """
        return self.POINTS_BY_LENGTH.get(length, 0)
