# pylint: disable=duplicate-code

from puzzle_solver.model import Puzzle, PuzzlePiece, Edge
from puzzle_solver.piece_matcher import PieceContext, PieceMatcher
from puzzle_solver.solver.backtracking import backtracking
from puzzle_solver.solver.backtracking.base_solver import BaseSolver
from puzzle_solver.solver.puzzle_context import PuzzleContext


class InnerSolver(BaseSolver):
    def __init__(
        self,
        piece_matcher: PieceMatcher,
        puzzle: Puzzle,
        ctx: PuzzleContext,
        straight_edge: Edge,
    ):
        super().__init__(puzzle, ctx, piece_matcher)
        self.straight_edge = straight_edge
        self.x, self.y = 0, 1
        self.depth_till_done = self.calculate_solving_depth()

    def calculate_solving_depth(self) -> int:
        """How many pieces must be placed"""
        g = self.ctx.to_list()
        return max(0, len(g[0]) - 2) * max(0, len(g) - 2)

    def next_context(self) -> PieceContext:
        """Use context to receive PieceContext for the PieceMatcher for the next piece"""
        # solve border CW inward: bottom L->R -> right B->T -> top R->L -> left T->B
        self.x += 1
        if self.ctx.piece_at(self.x, self.y):
            self.y += 1
            self.x = 1
        return self.ctx.get_context(self.x, self.y)

    def solved(self, _depth: int = 0) -> bool:
        """Are we done?"""
        return _depth >= self.depth_till_done

    def solve(self) -> list[list[PuzzlePiece]]:
        """First solving iteration, place first piece and call solver_iterative()"""
        first_piece = self.ctx.context[1][0]
        assert first_piece  # useless, mypy
        self.root = backtracking.Node(
            parent=None,
            depth=0,
            piece_id=first_piece.id,
            probability=0,
            orientation=first_piece.rotation,
            x=self.x,
            y=self.y,
        )

        self.solve_iterative(self.root)
        return self.ctx.to_list()
