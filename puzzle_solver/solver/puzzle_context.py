import math
from typing import Optional
from tabulate import tabulate
from puzzle_solver.model.puzzle_piece import PuzzlePiece
from puzzle_solver.piece_matcher.piece_context import PieceContext


class NoContextFoundError(Exception):
    def __init__(self, x: int, y: int) -> None:
        super().__init__(f"There was no piece context found at x: '{x}', y: '{y}'")


class PuzzleContext:
    """
    the context assumes that one side of the puzzle wont be longer than sqrt(piece_count) * 2

    therefore a puzzle with 16 pieces must remain within the bounds
        sqrt(piece_count) / 2
        |
        -------- sqrt(piece_count) * 2
    """

    def __init__(self, piece_count: int) -> None:
        self.max_side_length = math.ceil(math.sqrt(piece_count) * 2)
        self.context: list[list[Optional[PuzzlePiece]]] = [
            [None for _ in range(self.max_side_length)] for _ in range(self.max_side_length)
        ]

    def add_piece_at(self, piece: PuzzlePiece, x: int, y: int) -> None:
        assert (
            self.context[x][y] is None
        ), f"tried to override piece at {x}, {y}, please delete the piece if this is intentional"
        self.context[x][y] = piece

    def remove_piece_at(self, x: int, y: int) -> None:
        self.context[x][y] = None

    def get_context(self, x: int, y: int) -> PieceContext:
        top_piece = (
            self.context[x + 1][y] if x <= len(self.context) and y < len(self.context[0]) else None
        )
        right_piece = (
            self.context[x][y + 1] if x < len(self.context) and y < len(self.context[0]) else None
        )
        bottom_piece = self.context[x - 1][y] if x > 0 and y < len(self.context[0]) else None
        left_piece = self.context[x][y - 1] if x < len(self.context) and y > 0 else None

        top_edge = top_piece.bottom_edge if top_piece is not None else None
        right_edge = right_piece.left_edge if right_piece is not None else None
        bottom_edge = bottom_piece.top_edge if bottom_piece is not None else None
        left_edge = left_piece.right_edge if left_piece is not None else None

        return PieceContext(top_edge, right_edge, bottom_edge, left_edge)

    def __str__(self) -> str:
        return tabulate(self.context, tablefmt="grid")
