"""Route scoring service."""


class RouteScorer:
    POINTS_BY_LENGTH = {
        1: 1,
        2: 2,
        3: 4,
        4: 7,
        5: 10,
        6: 15,
    }

    def get_points_for_length(self, length: int) -> int:
        return self.POINTS_BY_LENGTH.get(length, 0)
