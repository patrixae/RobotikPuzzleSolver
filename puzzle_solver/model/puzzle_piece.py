from dataclasses import dataclass
from typing import Iterator
import random
from .edge import Edge
from .point import Point


@dataclass
class PuzzlePiece:
    edges: list[Edge]
    id: str

    def __iter__(self) -> Iterator[Edge]:
        for edge in self.edges:
            yield edge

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
