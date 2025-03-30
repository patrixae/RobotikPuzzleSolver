import random
from .puzzle_piece import PuzzlePiece
from .point import Point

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

    def get_points(self) -> list[Point]:
        return [point for piece in self.pieces for point in piece.get_points()]
