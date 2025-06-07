# pylint: disable=duplicate-code

from copy import deepcopy
from functools import cached_property
import os
from typing import List, Optional, Tuple
from puzzle_solver.model import Puzzle, PuzzlePiece, Edge
from puzzle_solver.model.edge import EdgeType
from puzzle_solver.piece_matcher import PieceContext, PieceMatcher
from puzzle_solver.piece_matcher.piece_match_result import PieceMatchResult
from puzzle_solver.solver.auxiliary.dimensions import calculate_dimensions
from puzzle_solver.solver.backtracking import backtracking
from puzzle_solver.solver.backtracking.base_solver import BaseSolver
from puzzle_solver.solver.backtracking.backtracking import NoSolutionError
from puzzle_solver.solver.puzzle_context import PuzzleContext


class FrameSolver(BaseSolver):
    _DIRECTIONS = [
        (1, 0, "bottom_edge"),  # place to the right
        (0, 1, "right_edge"),  # place below
        (-1, 0, "top_edge"),  # place to the left
        (0, -1, "left_edge"),  # place above
    ]

    def __init__(
        self,
        piece_matcher: PieceMatcher,
        puzzle: Puzzle,
        ctx: PuzzleContext,
        straight_edge: Edge,
    ) -> None:
        super().__init__(puzzle, ctx, piece_matcher)
        self.__side = 0
        self.straight_edge = straight_edge
        self.dimension: Tuple[int, int] = calculate_dimensions(self.puzzle)
        self.y_max: Optional[int] = None

    def reset(self) -> None:
        super().reset()
        self.__side = -1  # since the first piece is a corner...
        self.y_max = None

    @cached_property
    def corner_pieces(self) -> list[PuzzlePiece]:
        return [piece for piece in self.puzzle if self.is_corner_piece(piece)]

    def is_corner_piece(self, piece: PuzzlePiece) -> bool:
        return sum(edge.type == EdgeType.OUTER for edge in piece) == 2

    def step(self, node: backtracking.Node) -> None:
        """Use context to receive PieceContext for the PieceMatcher for the next piece"""
        piece = self.puzzle.get_piece(node.piece_id)
        is_corner_piece = self.is_corner_piece(piece)
        should_be_corner = self.should_be_corner()
        if should_be_corner is not None:
            if is_corner_piece != should_be_corner:
                raise NoSolutionError(node)

        if is_corner_piece:
            if self.__side == 0:
                if self.x + 1 not in self.dimension:
                    raise NoSolutionError(node)
                self.y_max = (
                    self.dimension[1] if self.x == self.dimension[0] - 1 else self.dimension[0]
                )
            self.__side += 1

        dx, dy, _ = self._DIRECTIONS[self.__side]
        self.x += dx
        self.y += dy

        if self.x < 0 or self.y < 0:
            raise ValueError(f"Negative coordinates ({self.x},{self.y})")

    def should_be_corner(self) -> Optional[bool]:
        """assumes that the position has not yet been updated."""
        if self.__side == 0 and self.x == max(self.dimension) - 1:
            return True
        if self.__side == 1:
            if self.y_max is None:
                raise ValueError("y_max should have been set at this point")
            return self.y == self.y_max - 1
        if self.__side == 2:
            return self.x == 0
        return None

    def get_context(self) -> PieceContext:
        _, _, attr = self._DIRECTIONS[self.__side]
        pc = self.ctx.get_context(self.x, self.y)
        setattr(pc, attr, self.straight_edge)
        return pc

    def rotate_first_piece(self, piece: PuzzlePiece) -> None:
        while (
            piece.bottom_edge.type is not EdgeType.OUTER
            or piece.left_edge.type is not EdgeType.OUTER
        ):
            piece.rotate_edges()

    def solved(self, _depth: int = 0) -> bool:
        """Are we done?"""
        return self.__side == 3 and self.x == 0 and self.y == 0

    def solve(self) -> list[list[PuzzlePiece]]:
        """First solving iteration, place first piece and call solver_iterative()"""
        first_piece = deepcopy(self.corner_pieces.pop(0))
        self.rotate_first_piece(first_piece)  # Rotate until bottom and left are OUTER
        self.ctx.add_piece_at(first_piece, self.x, self.y)
        self.root = backtracking.Node(
            parent=None,
            depth=0,
            piece_id=first_piece.id,
            probability=0,
            orientation=first_piece.rotation,
        )

        self.solve_iterative(self.root)
        self.ctx.lock_frame()
        return self.ctx.to_list()
