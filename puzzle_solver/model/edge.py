from dataclasses import dataclass
from typing import Iterator

from .point import Point


@dataclass
class Edge:
    points: list[Point]
    _id: str  # are we sure we do not want an int here?

    @property
    def id(self) -> str:
        """The id of the edge. Is unique across the whole puzzle"""
        return self._id

    def normalize(self) -> None:
        angle = self.points[0].get_angle(self.points[-1])
        self.rotate_points(self.points[0], -angle)
        self.transform_from(self.points[0])
        self.abs()

    def transform_to(self, point: Point) -> None:
        """Translate the Edge by adding the Point Vector"""
        self.points = [Point(p.x + point.x, p.y + point.y) for p in self.points]

    def transform_from(self, point: Point) -> None:
        """Translate the Edge by removing the Point Vector"""
        self.points = [Point(p.x - point.x, p.y - point.y) for p in self.points]

    def invert_y(self) -> None:
        """Flip the Edge around the x axis"""
        self.points = [Point(p.x, -p.y) for p in self.points]

    def rotate_points(self, center: Point, angle: float) -> None:
        """Rotate the Edge around a center point"""
        for p in self.points:
            p.rotate_point(center, angle)

    def get_points(self) -> list[Point]:
        return self.points

    def abs(self) -> None:
        """Moves every point above the x axis"""
        self.points = [Point(p.x, abs(p.y)) for p in self.points]

    def __iter__(self) -> Iterator[Point]:
        for point in self.points:
            yield point

    def __sub__(self, other: "Edge") -> "Edge":
        assert len(self.points) == len(
            other.points
        ), f"to subtract two points their length must be equal, \
            {len(self.points)} == {len(other.points)}"
        return Edge(
            [p1 - p2 for p1, p2 in zip(self.points, other.points)],
            f"{self._id} - {other._id}",
        )
