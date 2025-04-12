from dataclasses import dataclass
from typing import Iterator
import random

from puzzle_solver.model.edge_index import EdgeIndex, to_edge_index
from .edge import Edge
from .point import Point


@dataclass
class PuzzlePiece:
    edges: list[Edge]
    id: str

    def __iter__(self) -> Iterator[Edge]:
        yield from self.edges

    def rotate_random_amount(self) -> None:
        num = random.randint(0, 3)
        for _ in range(num):
            self.rotate_edges()

    def rotate_edges(self) -> None:
        self.edges[:] = self.edges[1:] + self.edges[:1]

    def normalize_edges(self) -> None:
        for edge in self.edges:
            edge.normalize()

    def get_points(self) -> list[Point]:
        return [point for edge in self.edges for point in edge.get_points()]

    def get_edges_by_index(self) -> list[tuple[EdgeIndex, Edge]]:
        return [(to_edge_index(i), edge) for i, edge in enumerate(self.edges)]
