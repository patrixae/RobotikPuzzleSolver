from typing import Optional, cast
from tabulate import tabulate
from puzzle_solver.model.puzzle import Puzzle
from puzzle_solver.model.puzzle_piece import PuzzlePiece
from puzzle_solver.piece_matcher.piece_context import PieceContext

import math
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
import cv2
import os
from pathlib import Path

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
        plt.ion()
        self.fig, self.axs = plt.subplots(self.max_side_length, self.max_side_length)
        plt.show()
        self.images = []


    def clear(self) -> None:
        self.context: list[list[Optional[PuzzlePiece]]] = [
            [None for _ in range(self.max_side_length)] for _ in range(self.max_side_length)
        ]

    def contained_pieces(self) -> set[str]:
        return {p.id for row in self.context for p in row if p}

    def add_piece_at(self, piece: PuzzlePiece, x: int, y: int) -> None:
        assert (
            self.context[y][x] is None
        ), f"tried to override piece at {x}, {y}, please delete the piece if this is intentional"
        self.context[y][x] = piece

    def remove_piece_at(self, x: int, y: int) -> None:
        self.context[y][x] = None

    def set_piece_at(self, piece: PuzzlePiece, x: int, y: int) -> None:
        self.remove_piece_at(x, y)
        self.add_piece_at(piece, x, y)

    def piece_at(self, x: int, y: int) -> bool:
        return bool(self.context[y][x])

    def get_context(self, x: int, y: int) -> PieceContext:
        print(f"Getting context: {x}, {y}")
        limit_y = len(self.context)
        limit_x = len(self.context[0])

        top_piece = self.context[y + 1][x] if y + 1 < limit_y else None
        right_piece = self.context[y][x + 1] if x + 1 < limit_x else None
        bottom_piece = self.context[y - 1][x] if y - 1 >= 0 else None
        left_piece = self.context[y][x - 1] if x - 1 >= 0 else None

        top_edge = top_piece.bottom_edge if top_piece else None
        right_edge = right_piece.left_edge if right_piece else None
        bottom_edge = bottom_piece.top_edge if bottom_piece else None
        left_edge = left_piece.right_edge if left_piece else None

        return PieceContext(top_edge, right_edge, bottom_edge, left_edge)

    def __str__(self) -> str:
        return tabulate(self.context, tablefmt="grid")

    def to_list(self) -> list[list[PuzzlePiece]]:
        xs, ys = zip(
            *(
                (x, y)
                for y, row in enumerate(self.context)
                for x, piece in enumerate(row)
                if piece is not None
            )
        )
        max_x, max_y = max(xs), max(ys)
        return [
            [cast(PuzzlePiece, self.context[y][x]) for x in range(max_x + 1)]
            for y in range(max_y + 1)
        ]


    def draw(self):
        for im in self.images:
            im.remove()
        self.images = []

        for x, row in enumerate(self.context):
            for y, piece in enumerate(row):
                if not piece or not piece.image_path:
                    continue

                path = Path(__file__).parent / Path("../../sample_data/sample_01/images/") / Path(piece.image_path).name

                img = cv2.imread(path, cv2.IMREAD_UNCHANGED)  # type: ignore
                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

                for _ in range(piece._rotation):
                    img = cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)

                self.images.append(self.axs[self.max_side_length-1-x][y].imshow(img))
        self.fig.canvas.draw()
        self.fig.canvas.flush_events()

