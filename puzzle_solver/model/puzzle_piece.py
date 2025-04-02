from dataclasses import dataclass
import random
from .edge import Edge
from .point import Point


@dataclass
class PuzzlePiece:
    edges: list[Edge]
    id: str

    def shuffle(self) -> None:
        """Rotate the edges of this piece by a random amount"""
        num = random.randint(0, 3)
        for _ in range(num):
            self.rotate()

    def rotate(self) -> None:
        """Rotate the edge by one"""
        self.edges[:] = self.edges[1:] + self.edges[:1]

    def normalize_edges(self) -> None:
        for edge in self.edges:
            edge.normalize()

    def get_points(self) -> list[Point]:
        return [point for edge in self.edges for point in edge.get_points()]
