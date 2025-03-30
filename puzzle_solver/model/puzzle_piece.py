import random
from .edge import Edge
from .point import Point

class PuzzlePiece:
    def __init__(self, edges: list[Edge], id: str):
        self.edges = edges
        self.id = id

    def shuffle(self):
        num = random.randint(0,3)
        for _ in range(num):
            self.rotate()

    def rotate(self):
        self.edges[:] = self.edges[1:] + self.edges[:1]

    def normalize_edges(self):
        for edge in self.edges:
            edge.normalize()

    def get_points(self) -> list[Point]:
        return [point for edge in self.edges for point in edge.get_points()]
