from .point import Point, rotate_point, get_angle

class Edge:
    def __init__(self, points: list[Point], id: str) -> None:
        self.points = points
        self._id = id

    @property
    def id(self):
        return self._id 

    def normalize(self):
        angle = get_angle(self.points[0], self.points[-1])
        self.rotate_points(self.points[0], -angle)
        self.transform_from(self.points[0])
        self.abs()

    def transform_to(self, point: Point):
        self.points = [Point(p.x + point.x, p.y + point.y) for p in self.points]

    def transform_from(self, point: Point):
        self.points = [Point(p.x - point.x, p.y - point.y) for p in self.points]

    def invert_y(self):
        self.points = [Point(p.x, -p.y) for p in self.points]

    def rotate_points(self, center: Point, angle: float):
        self.points = [rotate_point(p, center, angle) for p in self.points]

    def get_points(self) -> list[Point]:
        return self.points

    def abs(self):
        self.points = [Point(p.x, abs(p.y)) for p in self.points]

    def __sub__(self, other: "Edge") -> "Edge":
        assert len(self.points) == len(other.points), \
        f"to subtract two points their length must be equal, {len(self.points)} == {len(other.points)}"
        return Edge([p1 - p2 for p1, p2 in zip(self.points, other.points)], f"{self._id} - {other._id}")
