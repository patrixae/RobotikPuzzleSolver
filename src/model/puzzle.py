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
        init_edge_ids()
    
    def init_piece_ids(self):
        id = 0
        for piece in self.pieces:
            for edge in piece.edges:
                edge.id = id
                id+=1

    def normalize(self):
        for piece in self.pieces:
            piece.normalize_edges()

    def get_points(self) -> list[Point]:
        points: list[Point] = []
        for piece in self.pieces:
            points += piece.get_points()
        return points
