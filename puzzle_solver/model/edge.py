from typing import Iterator, List, Tuple, Optional
from functools import cached_property
from typing import Iterator, List, Tuple
import math
from enum import Enum, auto

import numpy as np
from numpy.typing import NDArray

import numpy as np
from numpy.typing import NDArray
from .point import Point


class EdgeType(Enum):
    NON_DET = auto()  # Not yet determined
    MALE = auto()
    FEMALE = auto()
    OUTER = auto()  # This is a straight edge on the puzzle border


class Edge:
    def __init__(self, points: list[Point], id_: str, vertices: List[Point] = []):
        self.points: list[Point] = points
        self._id: str = id_
        self.type: EdgeType = self._edge_type()
        self.mask: Optional[NDArray[np.uint8]] = None
        self.equidistant_edge: Optional[Edge] = None
        self.vertices = vertices

    def _edge_type(self) -> EdgeType:
        """Determine type based on deviation from line"""
        tolerance = 30  # TODO: Fine tune this so this works with real data

        def distance_from_line(p: Point, start: Point, end: Point) -> float:
            # Returns signed perpendicular distance from point p to line ab
            numerator = (end.x - start.x) * (start.y - p.y) - (start.x - p.x) * (end.y - start.y)
            denom = math.hypot(end.x - start.x, end.y - start.y)
            return numerator / denom if denom else 0

        # mock piece matcher has no points for straight edges
        if not self.points or len(self.points) == 2:
        if not self.points or len(self.points) == 2:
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

    @cached_property
    def ndarray_points(self) -> NDArray[np.float32]:
        return np.array([[p.x, p.y] for p in self.get_points()], dtype=np.float32)

    @cached_property
    def segment_lengths(self) -> List[float]:
        return np.linalg.norm(np.diff(self.ndarray_points, axis=0), axis=1)

    @cached_property
    def cumulative_lengths(self) -> NDArray[np.float32]:
        return np.insert(np.cumsum(self.segment_lengths), 0, 0)

    @cached_property
    def total_length(self) -> float:
        return self.cumulative_lengths[-1]

    @staticmethod
    def get_interpolating_point_count(edges: List["Edge"]) -> int:
        """Estimates a suitable interpolating point count for a given list of edges"""
        count: int = 1
        for edge in edges:
            if len(edge.get_points()) < 2:
                continue
            min_segment_length = np.min(edge.segment_lengths)
            if edge.total_length == 0 or min_segment_length == 0:
                continue
            count = max(count, math.ceil(edge.total_length / min_segment_length) + 1)
        return count

    def get_edge_with_point_count(self, count: int) -> "Edge":
        """Interpolating the edge to have a given amount of equidistant points"""
        target_distances = np.linspace(0, self.total_length, count)

        interpolated_points = []
        j = 0
        for d in target_distances:
            # find which segment the interpolated point lies within
            while j < len(self.segment_lengths) and self.cumulative_lengths[j + 1] < d:
                j += 1
            if j >= len(self.ndarray_points) - 1:
                interpolated_points.append(
                    Point(float(self.ndarray_points[-1][0]), float(self.ndarray_points[-1][1]))
                )
                continue

            # Linear interpolation on segment
            t = (
                (d - self.cumulative_lengths[j]) / self.segment_lengths[j]
                if self.segment_lengths[j]
                else 0
            )
            interp = (1 - t) * self.ndarray_points[j] + t * self.ndarray_points[j + 1]
            interpolated_points.append(Point(float(interp[0]), float(interp[1])))

        return Edge(
            interpolated_points,
            self.id,
        )

    @cached_property
    def ndarray_points(self) -> NDArray[np.float32]:
        return np.array([[p.x, p.y] for p in self.get_points()], dtype=np.float32)

    @cached_property
    def segment_lengths(self) -> List[float]:
        return np.linalg.norm(np.diff(self.ndarray_points, axis=0), axis=1)

    @cached_property
    def cumulative_lengths(self) -> NDArray[np.float32]:
        return np.insert(np.cumsum(self.segment_lengths), 0, 0)

    @cached_property
    def total_length(self) -> float:
        return self.cumulative_lengths[-1]

    @staticmethod
    def get_interpolating_point_count(edges: List["Edge"]) -> int:
        """Estimates a suitable interpolating point count for a given list of edges"""
        count: int = 1
        for edge in edges:
            if len(edge.get_points()) < 2:
                continue
            min_segment_length = np.min(edge.segment_lengths)
            if edge.total_length == 0 or min_segment_length == 0:
                continue
            count = max(count, math.ceil(edge.total_length / min_segment_length) + 1)
        return count

    def get_edge_with_point_count(self, count: int) -> "Edge":
        """Interpolating the edge to have a given amount of equidistant points"""
        target_distances = np.linspace(0, self.total_length, count)

        interpolated_points = []
        j = 0
        for d in target_distances:
            # find which segment the interpolated point lies within
            while j < len(self.segment_lengths) and self.cumulative_lengths[j + 1] < d:
                j += 1
            if j >= len(self.ndarray_points) - 1:
                interpolated_points.append(
                    Point(float(self.ndarray_points[-1][0]), float(self.ndarray_points[-1][1]))
                )
                continue

            # Linear interpolation on segment
            t = (
                (d - self.cumulative_lengths[j]) / self.segment_lengths[j]
                if self.segment_lengths[j]
                else 0
            )
            interp = (1 - t) * self.ndarray_points[j] + t * self.ndarray_points[j + 1]
            interpolated_points.append(Point(float(interp[0]), float(interp[1])))

        return Edge(
            interpolated_points,
            self.id,
        )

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
        return self.vertices

    def get_edge_length(self) -> float:
        p1, p2 = self.get_edge_vertices()
        dx = p2.x - p1.x
        dy = p2.y - p1.y
        return (dx**2 + dy**2) ** 0.5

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
