from copy import deepcopy
from dataclasses import dataclass
from typing import Iterator, Optional

import random
from .puzzle_piece import PuzzlePiece
from .point import Point
from .edge import Edge


class PieceNotFoundError(Exception):
    def __init__(self, piece_id: str) -> None:
        super().__init__(f"piece with id {piece_id} not found")


@dataclass
class Puzzle:
    pieces: list[PuzzlePiece]

    def __iter__(self) -> Iterator[PuzzlePiece]:
        yield from self.pieces

    def __len__(self) -> int:
        return len(self.pieces)

    def shuffle(self, seed: Optional[int] = None) -> None:
        """Shuffle all pieces individually and order or pieces in puzzle"""
        rand = random.Random(seed)
        rand.shuffle(self.pieces)
        for piece in self.pieces:
            piece.rotate_random_amount(rand)

    def get_normalize(self) -> "Puzzle":
        """Normalize all Edges of all pieces, return a normalized instance of puzzle"""
        pieces = deepcopy(self.pieces)
        for piece in pieces:
            piece.normalize_edges()
        return Puzzle(pieces)

    def get_edges(self) -> list[Edge]:
        edges: list[Edge] = []
        for piece in self.pieces:
            edges += piece.edges
        return edges

    def get_points(self) -> list[Point]:
        """Get all points of all edges of all pieces"""
        return [point for piece in self.pieces for point in piece.get_points()]

    def get_piece(self, piece_id: str) -> PuzzlePiece:
        for piece in self.pieces:
            if piece.id == piece_id:
                return piece
        raise PieceNotFoundError(piece_id)

    def get_max_edge_height_and_length(self):
        max_edge_height = 0
        max_edge_length = 0
        for edge in self.get_edges():
            edge_length = edge.get_edge_length()
            if edge_length > max_edge_length:
                max_edge_length = edge_length
            edge_height = edge.get_edge_height()
            if edge_height > max_edge_height:
                max_edge_height = edge_height
        return max_edge_height, max_edge_length
