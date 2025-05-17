from copy import deepcopy
from functools import cached_property
from math import isqrt
from typing import List,  Tuple
from puzzle_solver.model import Puzzle, PuzzlePiece, Edge
from puzzle_solver.model.edge import EdgeType
from puzzle_solver.piece_matcher import PieceContext, PieceMatcher
from puzzle_solver.solver.backtracking import backtracking
from puzzle_solver.solver.backtracking.base_solver import BaseSolver
from puzzle_solver.solver.exceptions import NoSolutionError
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
    ):
        super().__init__(puzzle, ctx, piece_matcher)
        self.__side = 0
        self.x, self.y = 0, 0
        self.straight_edge = straight_edge
        self.determined_dimensions: Tuple[int, int] | None = None

    @cached_property
    def possible_dimensions(self) -> List[Tuple[int, int]]:
        """calculate dimensions of puzzle"""
        n = len(self.puzzle)
        fp = self.piece_matcher.piece_count
        h = ((fp + 4) + isqrt((fp + 4) ** 2 - 16 * n)) // 4
        w = n // h
        return [(w, h), (h, w)]

    @cached_property
    def corner_pieces(self) -> list[PuzzlePiece]:
        return [piece for piece in self.puzzle if self.piece_is_corner(piece)]

    def piece_is_corner(self, piece: PuzzlePiece) -> bool:
        return sum(edge.type == EdgeType.OUTER for edge in piece) == 2

    def try_compute_dimensions(self, node: backtracking.Node) -> None:
        """Deduce dimensionss from first corner placed"""
        if not self.determined_dimensions:
            if self.piece_is_corner(self.puzzle.get_piece(node.piece_id)):
                for w, h in self.possible_dimensions:
                    if node.x == w - 1 or node.y == h - 1:
                        self.determined_dimensions = (w, h)
                        return
                raise NoSolutionError

    def get_sides_from_dimension(self, node: backtracking.Node) -> int:
        """Use dimension and corresponding corners to evaluate current placement"""
        self.try_compute_dimensions(node)

        if not self.determined_dimensions:
            return 0

        w, h = self.determined_dimensions
        should_be_corner = (
            (node.x == 0 and node.y == 0)
            or (node.x == w - 1 and node.y == 0)
            or (node.x == w - 1 and node.y == h - 1)
            or (node.x == 0 and node.y == h - 1)
        )

        if should_be_corner:
            if not self.piece_is_corner(self.puzzle.get_piece(node.piece_id)):
                raise NoSolutionError
            return self.__side + 1
        return self.__side

    def backtrack_dimension(self, node: backtracking.Node) -> None:
        """When backtracking a dim different to current is possible, recalculate"""

        def backtrack_dim(node: backtracking.Node) -> None:
            """backtrack to first corner placed, compute dim"""
            if node.y:  # first time we hit y = 0 we are at the bottom right corner
                if not node.parent:
                    raise NoSolutionError
                backtrack_dim(node.parent)
            self.determined_dimensions = None
            self.try_compute_dimensions(node)

        if node.y:
            backtrack_dim(node)
        else:
            self.determined_dimensions = None

    def backtrack(self) -> backtracking.Node:
        """Current path is bad, look for a better one"""
        node = backtracking.find_best(self.root)  # type: ignore
        if not node:
            raise NoSolutionError
        self.x, self.y = node.x, node.y
        self.backtrack_dimension(node)
        self.update_ctx(node)
        return node


    def pretty_print_2d(self, matrix: list[list[PuzzlePiece]]) -> None:
        s = [[str(e) for e in row] for row in matrix]
        lens = [max(map(len, col)) for col in zip(*s)]
        fmt = '\t'.join('{{:{}}}'.format(x) for x in lens)
        table = [fmt.format(*row) for row in s]
        print('\n'.join(table))

    def update_ctx(self, node: backtracking.Node) -> None:
        """Update context with node"""
        self.__side = self.get_sides_from_dimension(node)
        # piece = deepcopy(self.puzzle.get_piece(node.piece_id))
        # piece.rotate_n_times(node.orientation)
        # print(f"Node Orientation: {node.orientation}")
        # self.ctx.set_piece_at(piece, node.coord.x, node.coord.y)
        self.ctx.clear()
        self.update_ctx_recursive(node)
        self.pretty_print_2d(self.ctx.to_list())
        self.ctx.draw()

    def next_context(self) -> PieceContext:
        """Use context to receive PieceContext for the PieceMatcher for the next piece"""
        dx, dy, attr = self._DIRECTIONS[self.__side]
        self.x += dx
        self.y += dy
        if self.x < 0 or self.y < 0:
            raise ValueError(f"Negative coordinates ({self.x},{self.y})")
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
        return self.x == 0 and self.y == 1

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
            x=self.x, 
            y=self.y
        )

        self.solve_iterative(self.root)
        return self.ctx.to_list()
