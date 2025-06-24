import math
from copy import copy
from dataclasses import dataclass
from dataclasses import field
from typing import Iterator, Literal, Optional, Any
import random

from numpy import ndarray, dtype

from puzzle_solver.model.edge_index import EdgeIndex, to_edge_index
from .edge import Edge, EdgeType
from .point import Point


@dataclass
class PuzzlePiece:  # type: ignore
    edges: list[Edge]
    id: str
    vertices: list[Point] = field(default_factory=list)
    image_data: Optional[ndarray[Any, dtype]] = None  # type: ignore
    _rotation: Literal[0, 1, 2, 3] = 0
    _middle_point: Point | None = None

    @property
    def rotation(self) -> int:
        return self._rotation

    @property
    def top_edge(self) -> Edge:
        return self.edges[0]

    @property
    def right_edge(self) -> Edge:
        return self.edges[1]

    @property
    def bottom_edge(self) -> Edge:
        return self.edges[2]

    @property
    def left_edge(self) -> Edge:
        return self.edges[3]

    @property
    def upper_left_corner(self) -> Point:
        temp = copy(self.top_edge.points[-1 if 1 <= self.rotation <= 2 else 0])
        temp.rotate_point(self.get_middle_point(), self.get_rotation_in_rad())
        return temp

    @property
    def upper_right_corner(self) -> Point:
        temp = copy(self.top_edge.points[0 if 1 <= self.rotation <= 2 else -1])
        temp.rotate_point(self.get_middle_point(), self.get_rotation_in_rad())
        return temp

    @property
    def lower_left_corner(self) -> Point:
        temp = copy(self.bottom_edge.points[-1 if 1 <= self.rotation <= 2 else 0])
        temp.rotate_point(self.get_middle_point(), self.get_rotation_in_rad())
        return temp

    @property
    def lower_right_corner(self) -> Point:
        temp = copy(self.bottom_edge.points[0 if 1 <= self.rotation <= 2 else -1])
        temp.rotate_point(self.get_middle_point(), self.get_rotation_in_rad())
        return temp

    @property
    def is_frame(self) -> bool:
        return any(edge.type == EdgeType.OUTER for edge in self)

    def get_rotation_in_rad(self) -> float:
        return math.radians(90 * self._rotation)

    def rotate_random_amount(self, rand: Optional[random.Random]) -> None:
        amount: int
        if rand:
            amount = rand.randint(0, 3)
        else:
            amount = random.randint(0, 3)
        self.rotate_n_times(amount)

    def rotate_n_times(self, num: int) -> None:
        for _ in range(num):
            self.rotate_edges()

    def rotate_edges(self) -> None:
        self._rotation = (self._rotation + 1) % 4  # type: ignore
        self.edges[:] = self.edges[-1:] + self.edges[:-1]

    def rotate_points(self, radians: float) -> None:
        quarter_turns = int(radians / math.radians(90))
        leftover_radians = radians - quarter_turns * math.radians(90)

        for _ in range(quarter_turns):
            self.rotate_edges()

        for edge in self.edges:
            for point in edge.points:
                point.rotate_point(self.get_middle_point(), leftover_radians)

    def normalize_edges(self) -> None:
        for edge in self.edges:
            edge.normalize()

    def get_points(self) -> list[Point]:
        return [point for edge in self.edges for point in edge.get_points()]

    def get_edges_by_index(self) -> list[tuple[EdgeIndex, Edge]]:
        return [(to_edge_index(i), edge) for i, edge in enumerate(self.edges)]

    def get_edge_ids(self) -> list[str]:
        return [it.id for it in self.edges]

    def get_middle_point(self) -> Point:
        if self._middle_point:
            return self._middle_point
        # from https://en.wikipedia.org/wiki/Line-line_intersection
        corner_1 = self.bottom_edge.points[0]
        corner_2 = self.top_edge.points[-1]
        corner_3 = self.bottom_edge.points[-1]
        corner_4 = self.top_edge.points[0]

        x1 = corner_1.x
        y1 = corner_1.y
        x2 = corner_2.x
        y2 = corner_2.y
        x3 = corner_3.x
        y3 = corner_3.y
        x4 = corner_4.x
        y4 = corner_4.y

        interim_1 = x1 * y2 - y1 * x2
        interim_2 = x3 * y4 - y3 * x4
        denominator = float((x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4))

        xp = float(interim_1 * (x3 - x4) - (x1 - x2) * interim_2) / denominator
        yp = float(interim_1 * (y3 - y4) - (y1 - y2) * interim_2) / denominator
        self._middle_point = Point(xp, yp)
        return self._middle_point

    def rotate_point_lists(self) -> None:
        """
        Used to change the points on the edges from clockwise to left to right or top to bottom.
        This needs to be called right after creating the Object if needed.
        """
        self.edges[2].points = list(reversed(self.edges[2].points))
        self.edges[3].points = list(reversed(self.edges[3].points))

    def __iter__(self) -> Iterator[Edge]:
        yield from self.edges

    def __str__(self) -> str:
        return self.id

    def __repr__(self) -> str:
        return str(self)

    def __hash__(self) -> int:
        return hash(self.id)

    def __eq__(self, other: Any) -> bool:
        return isinstance(other, PuzzlePiece) and other.id == self.id
    
    def __deepcopy__(self, memo) -> "PuzzlePiece":
        new_piece = PuzzlePiece(
            edges=[edge.__deepcopy__(memo) for edge in self.edges],
            id=self.id,
            vertices=[Point(point.x, point.y) for point in self.vertices],
            image_data=self.image_data.copy() if self.image_data is not None else None,
            _rotation=self._rotation,
            _middle_point=copy(self._middle_point) if self._middle_point else None
        )
        return new_piece
