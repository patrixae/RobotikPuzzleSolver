from dataclasses import dataclass
from typing import Optional, TypeAlias

from piece_context import PieceContext

class PieceMatcher:
    def __init__(self, edgeMatchMatrix: EdgeMatchMatrix, puzzle: Puzzle):
        self.edgeMatchMatrix = edgeMatchMatrix
        self.puzzle = puzzle

    def match_piece(self, context: PieceContext) -> list[(Probability, Rotation)]:
        list = []
        for piece in self.puzzle.pieces:
            best_rotation = 0
            best_probability = 0
            for rotation in range (4):
                probability = 1    
                probability = get_match(probability, context.top_edge, piece.edges[0])
                probability = get_match(probability, context.right_edge, piece.edges[1])
                probability = get_match(probability, context.bottom_edge, piece.edges[2])
                probability = get_match(probability, context.left_edge, piece.edges[3])
                if probability > best_probability :
                    best_probability = probability
                    best_rotation = rotation
                piece.rotate()
            list.append((best_probability, best_rotation))

        return list

    def get_match(probability: int, context_edge: Edge, piece_edge: Edge):
        if context_edge is None:
            return probability
        else:
            return probability = probability * self.edgeMatchMatrix[context_edge.id][piece_edge.id]