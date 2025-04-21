from piece_matcher.piece_matcher import PieceMatcher
from piece_matcher.piece_context import PieceContext
from piece_matcher.piece_match_result import PieceMatchResult
from edge_matcher.edge_match_matrix import EdgeMatchMatrix
from model.puzzle import Puzzle
from model.edge import Edge


class BruteForcePieceMatcher(PieceMatcher):
    def __init__(self, edge_match_matrix: EdgeMatchMatrix, puzzle: Puzzle):
        self.edge_match_matrix = edge_match_matrix
        self.puzzle = puzzle

    def match_piece(self, context: PieceContext, limit: int | None) -> list[PieceMatchResult]:
        list = []
        self.edge_match_matrix
        for piece in self.puzzle.pieces:
            best_rotation = 0
            best_probability = 0
            for rotation in range(4):
                probability = 1
                probability = self.get_match(probability, context.top_edge, piece.edges[0])
                probability = self.get_match(probability, context.right_edge, piece.edges[1])
                probability = self.get_match(probability, context.bottom_edge, piece.edges[2])
                probability = self.get_match(probability, context.left_edge, piece.edges[3])
                if probability > best_probability:
                    best_probability = probability
                    best_rotation = rotation
                piece.rotate_edges()
            list.append(PieceMatchResult(piece.id, best_rotation, best_probability))
        if limit not None:
            list = list[:limit]
        return list

    def get_match(self, probability: int, context_edge: Edge, piece_edge: Edge):
        if context_edge is None:
            return probability
        else:
            return (
                probability
                * self.edge_match_matrix.matrix[int(context_edge.id)][int(piece_edge.id)]
            )
