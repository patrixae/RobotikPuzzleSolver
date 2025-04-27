from copy import deepcopy
from puzzle_solver.model import Puzzle, PuzzlePiece, Edge
from puzzle_solver.model.edge import EdgeType
from puzzle_solver.piece_matcher import PieceContext, PieceMatcher
from puzzle_solver.solver.backtracking import backtracking
from puzzle_solver.solver.backtracking.base_solver import BaseSolver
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
        self.corner_pieces: list[PuzzlePiece] = self.get_corner_pieces()
        self.__side = 0
        self.x, self.y = 0, 0
        self.straight_edge = straight_edge

    def get_corner_pieces(self) -> list[PuzzlePiece]:
        return [piece for piece in self.puzzle if self.piece_is_corner(piece)]

    def piece_is_corner(self, piece: PuzzlePiece) -> bool:
        return sum(edge.type == EdgeType.OUTER for edge in piece) == 2

    def update_ctx_recursive(self, node: backtracking.Node) -> None:
        piece = deepcopy(self.puzzle.get_piece(node.piece_id))
        piece.rotate_n_times(node.orientation)
        self.ctx.remove_piece_at(node.coord.x, node.coord.y)
        self.ctx.add_piece_at(piece, node.coord.x, node.coord.y)
        if node.parent:
            if self.piece_is_corner(self.puzzle.get_piece(node.piece_id)):
                self.__side += 1
            self.update_ctx_recursive(node.parent)

    def update_ctx(self, node: backtracking.Node) -> None:
        self.__side = 0
        self.update_ctx_recursive(node)

    def next_context(self) -> PieceContext:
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
            and piece.left_edge.type is not EdgeType.OUTER
        ):
            piece.rotate_edges()

    def solved(self, _depth: int = 0) -> bool:
        return self.x == 0 and self.y == 1

    def solve(self) -> list[list[PuzzlePiece]]:
        first_piece = self.corner_pieces.pop(0)
        self.rotate_first_piece(first_piece)  # Rotate until bottom and left are OUTER
        self.ctx.add_piece_at(first_piece, self.x, self.y)

        first_piece_attr = backtracking.PieceAttributes(first_piece.id, 0, 0, self.x, self.y)
        self.root = backtracking.Node(None, 0, first_piece_attr)

        self.solve_recursive(self.root, 1)
        return self.ctx.to_list()
