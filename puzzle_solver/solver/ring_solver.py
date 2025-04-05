from typing import TypeAlias, Callable
from puzzle_solver.model.puzzle import Puzzle
from puzzle_solver.piece_matcher import PieceContext, PieceMatcher, PieceMatchResult

SolvedPuzzle: TypeAlias = list[list[int]]


class RingSolver:
    """
    Ring Solver:

    This class will solve the puzzle in a ring like manner.

    Starting from the lower left corner, it will propagate from the outside in.
    """

    def __init__(self, piece_matcher: PieceMatcher):
        self.piece_matcher = piece_matcher

    def solve(self, puzzle: Puzzle) -> SolvedPuzzle:
        raise NotImplementedError

    def next_piece(self, context: PieceContext) -> PieceMatchResult:
        possible_next_pieces = self.piece_matcher.match_piece(context)
        probability_extractor: Callable[[PieceMatchResult], float] = (
            lambda x: x.probability
        )
        best_match: PieceMatchResult = sorted(
            possible_next_pieces, key=probability_extractor
        )[0]
        return best_match
