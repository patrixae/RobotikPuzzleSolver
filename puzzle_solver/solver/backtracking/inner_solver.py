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
        g = self.ctx.to_list()
        return max(0, len(g[0]) - 2) * max(0, len(g) - 2)

    def next_context(self) -> PieceContext:
        # solve border CW inward: bottom L->R -> right B->T -> top R->L -> left T->B
        self.x += 1
        if self.ctx.piece_at(self.x, self.y):
            self.y += 1
            self.x = 1
        return self.ctx.get_context(self.x, self.y)

    def solved(self, _depth: int = 0) -> bool:
        return _depth >= self.depth_till_done

    def solve(self) -> list[list[PuzzlePiece]]:
        first_piece = self.ctx.context[1][0]
        assert first_piece  # useless, mypy
        first_piece_attr = backtracking.PieceAttributes(
            first_piece.id,
            0,
            0,
            self.x,
            self.y,
        )
        self.root = backtracking.Node(None, 0, first_piece_attr)

        self.solve_recursive(self.root, 1)
        return self.ctx.to_list()
