# pylint: disable=R0401
from .edge_matcher.edge_match_matrix import EdgeMatchMatrix
from .model.puzzle import Puzzle
from .model.edge import Edge
from .piece_matcher.piece_matcher import PieceMatcher
from .piece_matcher.piece_context import PieceContext
from .piece_matcher.piece_match_result import PieceMatchResult


class BruteForcePieceMatcher(PieceMatcher):  # type: ignore
    def __init__(self, edge_match_matrix: EdgeMatchMatrix, puzzle: Puzzle):  # type: ignore
        self.edge_match_matrix: EdgeMatchMatrix = edge_match_matrix  # type: ignore
        self.puzzle: Puzzle = puzzle  # type: ignore

    def match_piece(self, context: PieceContext, limit: int | None
    ) -> list[PieceMatchResult]:  # type: ignore
        list = []  # pylint: disable=no-member
        for piece in self.puzzle.pieces:
            best_rotation = 0
            best_probability = 0.0
            for rotation in range(4):
                probability = 1.0
                probability = self.get_match(probability, context.top_edge, piece.edges[0])
                probability = self.get_match(probability, context.right_edge, piece.edges[1])
                probability = self.get_match(probability, context.bottom_edge, piece.edges[2])
                probability = self.get_match(probability, context.left_edge, piece.edges[3])
                if probability > best_probability:
                    best_probability = probability
                    best_rotation = rotation
                piece.rotate_edges()
            list.append(PieceMatchResult(piece.id, best_rotation, best_probability))
        list.sort(key=self.sort_function)  # type: ignore
        if limit is not None:
            list = list[:limit]
        return list

    def sort_function(e):  # type: ignore
        return e.probability

    def get_match(self, probability: float, context_edge: Edge, piece_edge: Edge
    ) -> float:  # type: ignore
        if context_edge is not None:
            probability = (
                probability
                * self.edge_match_matrix.matrix[int(context_edge.id)][int(piece_edge.id)]
            )
        return probability
