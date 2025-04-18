from copy import deepcopy
from typing import TypeAlias, Optional
from puzzle_solver.model import Puzzle, PuzzlePiece, Edge
from puzzle_solver.model.edge import EdgeType
from puzzle_solver.piece_matcher import PieceContext, PieceMatcher, PieceMatchResult
from puzzle_solver.solver.exceptions import NoSolutionError

class Solver:
    def __init__(self, frame_piece_matcher: PieceMatcher, inner_piece_matcher: PieceMatcher, puzzle: Puzzle, straight_edge: Edge):
        frame_solver = FrameSolver(frame_piece_matcher, puzzle, straight_edge)



class FrameSolver:
    def __init__(self, piece_matcher: PieceMatcher, puzzle: Puzzle, straight_edge: Edge):
        self.piece_matcher = piece_matcher
        self.puzzle = puzzle
        self.corner_pieces: list[str] = self.get_corner_pieces()

    def get_corner_pieces(self) -> list[str]:
        corners: list[str] = []
        for piece in self.puzzle:
            if sum(edge.type == EdgeType.OUTER for edge in piece) == 2:
                corners.append(piece.id)
        return corners


    def solver(self):
        pass