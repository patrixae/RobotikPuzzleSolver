import os
from pathlib import Path
import pickle
from typing import Optional
from eval.util import plot_tree
from puzzle_solver.model import Puzzle, PuzzlePiece, Edge
from puzzle_solver.piece_matcher import PieceMatcher
from puzzle_solver.solver.backtracking.frame_solver import FrameSolver
from puzzle_solver.solver.backtracking.inner_solver import InnerSolver
from puzzle_solver.solver.puzzle_context import PuzzleContext


class Solver:
    def __init__(
        self,
        frame_piece_matcher: PieceMatcher,
        inner_piece_matcher: PieceMatcher,
        puzzle: Puzzle,
        straight_edge: Edge,
    ) -> None:
        self.frame_piece_matcher = frame_piece_matcher
        self.inner_piece_matcher = inner_piece_matcher
        self.puzzle = puzzle
        self.straight_edge = straight_edge
        self.frame_cache_path = Path(__file__).parent / Path("../../../data/frame_cache.pkl")
        self.use_frame_cache = os.getenv("FRAME_CACHE") and self.frame_cache_path.exists()
        if self.use_frame_cache:
            self.ctx = self.load_frame_ctx()
        else:
            self.ctx = PuzzleContext(len(puzzle))

    def store_ctx(self) -> None:
        self.frame_cache_path.parent.mkdir(exist_ok=True)
        with open(self.frame_cache_path, "wb") as f:
            pickle.dump(self.ctx, f)

    def load_frame_ctx(self) -> PuzzleContext:
        with open(self.frame_cache_path, "rb") as f:
            return pickle.load(f)

    def solve_frame(self) -> None:
        if self.use_frame_cache:
            return
        f = FrameSolver(self.frame_piece_matcher, self.puzzle, self.ctx, self.straight_edge)
        try:
            f.solve()
            self.store_ctx()
        finally:
            plot_tree(f.root, filename="frame_tree")

    def solve_inner(self) -> None:
        i = InnerSolver(self.inner_piece_matcher, self.puzzle, self.ctx, self.straight_edge)
        try:
            i.solve()
        finally:
            plot_tree(i.root, filename="inner_tree")

    def solve(self) -> list[list[PuzzlePiece]]:
        i: Optional[InnerSolver] = None
        try:
            self.solve_frame()
            self.solve_inner()
        finally:
            self.ctx.store_image()

        if os.getenv("SOLVER_DEBUG", None):
            self.ctx.store_image()
        return self.ctx.to_list()
