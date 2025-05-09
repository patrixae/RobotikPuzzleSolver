from dataclasses import dataclass
from typing import Iterator, Literal
import random

from puzzle_solver.model.edge_index import EdgeIndex, to_edge_index
from .edge import Edge
from .point import Point


@dataclass
class PuzzlePiece:
    edges: list[Edge]
    vertices: list[Point]
    id: str
    image_path: str = ""
    _rotation: Literal[0, 1, 2, 3] = 0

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

    def rotate_random_amount(self) -> None:
        self.rotate_n_times(random.randint(0, 3))

    def rotate_n_times(self, num: int) -> None:
        for _ in range(num):
            self.rotate_edges()

    def rotate_edges(self) -> None:
        self._rotation = (self._rotation + 1) % 4  # type: ignore
        self.edges[:] = self.edges[-1:] + self.edges[:-1]

    def normalize_edges(self) -> None:
        for edge in self.edges:
            edge.normalize()

    def get_points(self) -> list[Point]:
        return [point for edge in self.edges for point in edge.get_points()]

    def get_edges_by_index(self) -> list[tuple[EdgeIndex, Edge]]:
        return [(to_edge_index(i), edge) for i, edge in enumerate(self.edges)]

    def get_edge_ids(self) -> list[str]:
        return [it.id for it in self.edges]

    def get_top_edge_vertices(self) -> list[Point]:
        return [self.vertices[0], self.vertices[1]]

    def get_right_edge_vertices(self) -> list[Point]:
        return [self.vertices[1], self.vertices[2]]

    def get_bottom_edge_vertices(self) -> list[Point]:
        return [self.vertices[2], self.vertices[3]]

    def get_left_edge_vertices(self) -> list[Point]:
        return [self.vertices[3], self.vertices[0]]

    def __iter__(self) -> Iterator[Edge]:
        yield from self.edges

    def __str__(self) -> str:
        return self.id

    def __repr__(self) -> str:
        return str(self)
