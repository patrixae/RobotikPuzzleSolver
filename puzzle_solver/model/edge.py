from typing import Iterator, List, Tuple, Optional
import math
from enum import Enum, auto
import numpy as np
from numpy._typing import NDArray


from .point import Point


class EdgeType(Enum):
    NON_DET = auto()  # Not yet determined
    MALE = auto()
    FEMALE = auto()
    OUTER = auto()  # This is a straight edge on the puzzle border


class Edge:
    def __init__(self, points: list[Point], id_: str,
                 puzzle_piece=None
                 ):
        self.points: list[Point] = points
        self._id: str = id_
        self.type: EdgeType = self._edge_type()
        self.mask: Optional[NDArray[np.uint8]] = None
        self.puzzle_piece = puzzle_piece

    def _edge_type(self) -> EdgeType:
        """Determine type based on deviation from line"""
        tolerance = 0.3  # TODO: Fine tune this so this works with real data

        def distance_from_line(p: Point, start: Point, end: Point) -> float:
            # Returns signed perpendicular distance from point p to line ab
            numerator = (end.x - start.x) * (start.y - p.y) - (start.x - p.x) * (end.y - start.y)
            denom = math.hypot(end.x - start.x, end.y - start.y)
            return numerator / denom if denom else 0

        # mock piece matcher has no points for straight edges
        if not self.points:
            return EdgeType.OUTER
        start = self.points[0]
        end = self.points[-1]

        dists = [distance_from_line(p, start, end) for p in self.points[1:-1]]
        max_deviation = max(abs(d) for d in dists)
        avg_deviation = sum(dists) / len(dists)

        if max_deviation < tolerance:  # within tolerance -> straight
            return EdgeType.OUTER
        if avg_deviation > 0:  # pos
            return EdgeType.MALE
        return EdgeType.FEMALE

    @property
    def id(self) -> str:
        """The id of the edge. Is unique across the whole puzzle"""
        return self._id

    @id.setter
    def id(self, value: str) -> None:
        """Allow tests to re‑assign the edge’s id."""
        self._id = value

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

    def get_edge_coordinates(self) -> List[Tuple[float, float]]:
        """
        Returns a list of (x, y) coordinate tuples from the edge's points.
        """
        return [(point.x, point.y) for point in self.get_points()]

    def abs(self) -> None:
        """Moves every point above the x axis"""
        self.points = [Point(p.x, abs(p.y)) for p in self.points]

    def get_edge_vertices(self) -> List[Point]:  # toDo: Error Warnung rausnehmen oder umformulieren
        try:
            direction = int(self.id.split('_')[-1])
        except (IndexError, ValueError):
            raise ValueError(f"Ungültige Edge-ID: {self.id}")

        if direction == 0:
            return self.puzzle_piece.get_top_edge_vertices()
        elif direction == 1:
            return self.puzzle_piece.get_right_edge_vertices()
        elif direction == 2:
            return self.puzzle_piece.get_bottom_edge_vertices()
        elif direction == 3:
            return self.puzzle_piece.get_left_edge_vertices()
        else:
            raise ValueError(f"Ungültiger Kantenindex: {direction}")

    def get_edge_length(self) -> float:
        p1, p2 = self.get_edge_vertices()
        dx = p2.x - p1.x
        dy = p2.y - p1.y
        return (dx ** 2 + dy ** 2) ** 0.5

    def __iter__(self) -> Iterator[Point]:
        yield from self.points

    def __sub__(self, other: "Edge") -> "Edge":
        assert len(self.points) == len(
            other.points
        ), f"to subtract two points their length must be equal, \
            {len(self.points)} == {len(other.points)}"
        return Edge(
            [p1 - p2 for p1, p2 in zip(self.points, other.points)],
            f"{self.id} - {other.id}",
        )

    def __str__(self) -> str:
        return self.id

    def __repr__(self) -> str:
        return str(self)
