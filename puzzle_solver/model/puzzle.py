import random
from .puzzle_piece import PuzzlePiece
from .point import Point
from .edge import Edge

class Puzzle:
    def __init__(self, pieces: list[PuzzlePiece]):
        self.pieces = pieces

    def shuffle(self):
        random.shuffle(self.pieces)
        for piece in self.pieces:
            piece.shuffle()

    def normalize(self):
        for piece in self.pieces:
            piece.normalize_edges()

    def get_edges(self) -> list[Edge]:
        edges: list[Edge] = []
        for piece in self.pieces:
            edges += piece.edges
        return edges

    def get_points(self) -> list[Point]:
        return [point for piece in self.pieces for point in piece.get_points()]
