from puzzle_solver.model import Puzzle, PuzzlePiece, Edge
from puzzle_solver.piece_matcher import PieceMatcher
from puzzle_solver.solver.backtracking.frame_solver import FrameSolver
from puzzle_solver.solver.backtracking.inner_solver import InnerSolver
from puzzle_solver.solver.puzzle_context import PuzzleContext
from eval.eval_backtracking import plot_tree


class Solver:
    def __init__(
        self,
        frame_piece_matcher: PieceMatcher,
        inner_piece_matcher: PieceMatcher,
        puzzle: Puzzle,
        straight_edge: Edge,
    ):
        self.frame_piece_matcher = frame_piece_matcher
        self.inner_piece_matcher = inner_piece_matcher
        self.puzzle = puzzle
        self.ctx = PuzzleContext(len(puzzle))
        self.straight_edge = straight_edge

    def solve(self) -> list[list[PuzzlePiece]]:
        frame = FrameSolver(self.frame_piece_matcher, self.puzzle, self.ctx, self.straight_edge)
        try: 
            frame.solve()
        except Exception as e:
            plot_tree(frame.root, "frame_solver_node_graph")
            raise e

        InnerSolver(self.inner_piece_matcher, self.puzzle, self.ctx, self.straight_edge).solve()
        return self.ctx.to_list()
