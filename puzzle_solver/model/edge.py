from dataclasses import dataclass
from .point import Point


@dataclass
class Edge:
    points: list[Point]
    _id: str = id  # are we sure we do not want an int here?

    @property
    def id(self):
        return self._id

    def normalize(self):
        angle = self.points[0].get_angle(self.points[-1])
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
        for p in self.points:
            p.rotate_point(center, angle)

    def get_points(self) -> list[Point]:
        return self.points

    def abs(self):
        self.points = [Point(p.x, abs(p.y)) for p in self.points]

    def __sub__(self, other: "Edge") -> "Edge":
        assert len(self.points) == len(
            other.points
        ), f"to subtract two points their length must be equal, {len(self.points)} == {len(other.points)}"
        return Edge(
            [p1 - p2 for p1, p2 in zip(self.points, other.points)],
            f"{self._id} - {other._id}",
        )
