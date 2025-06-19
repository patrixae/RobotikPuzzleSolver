# pylint: disable=no-member
# pylint: disable=too-many-instance-attributes

import math
from typing import Optional, cast
from pathlib import Path
from tabulate import tabulate
import matplotlib.pyplot as plt
import cv2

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
        self._prev_lines: Optional[int] = None
        self.context: list[list[Optional[PuzzlePiece]]] = [
            [None for _ in range(self.max_side_length)] for _ in range(self.max_side_length)
        ]
        plt.ion()  # type: ignore
        self._fig, self._axs = plt.subplots(
            self.max_side_length, self.max_side_length
        )  # type: ignore
        self._fig.subplots_adjust(left=0, right=0.5, top=0.7, bottom=0, wspace=0, hspace=0)

        for axs in self._axs:
            for axe in axs:
                axe.axis("off")
        plt.show()  # type: ignore
        self.images = []  # type: ignore
        self.frame_locked = False
        self.frame_bounds: tuple[int, int, int, int] = (0, 0, 0, 0)

    def lock_frame(self) -> None:
        # calc frame boundaries
        coords = [
            (x, y) for y, row in enumerate(self.context) for x, p in enumerate(row) if p is not None
        ]
        min_x = min(x for x, _ in coords)
        max_x = max(x for x, _ in coords)
        min_y = min(y for _, y in coords)
        max_y = max(y for _, y in coords)

        self.frame_bounds = (min_x, max_x, min_y, max_y)
        self.frame_locked = True

    def clear(self) -> None:
        if not self.frame_locked:
            self.context = [
                [None for _ in range(self.max_side_length)] for _ in range(self.max_side_length)
            ]
            return

        # If the frame is locked only clear the inside
        min_x, max_x, min_y, max_y = self.frame_bounds
        for y in range(min_y, max_y + 1):
            for x in range(min_x, max_x + 1):
                if x == min_x or x == max_x or y == min_y or y == max_y:
                    continue
                self.context[y][x] = None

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

    def pretty_print_2d(self) -> None:
        max_cols = max((len(row) for row in self.context), default=0)
        s = []
        for row in self.context:
            str_row = [str(e) if e is not None else "" for e in row]
            # pad to max_cols
            str_row += [""] * (max_cols - len(str_row))
            s.append(str_row)
        lens = [max(map(len, col)) for col in zip(*s)] if s else []
        fmt = "\t".join(f"{{:{w}}}" for w in lens)
        table = [fmt.format(*row) for row in s]
        num_lines = len(table) + 1  # include blank
        if self._prev_lines is not None:
            print(f"\033[{self._prev_lines}A", end="")
        for line in table:
            print(f"{line}\033[K")
        print("\033[K")
        self._prev_lines = num_lines

    def draw(self) -> None:
        for im in self.images:  # type: ignore
            im.remove()  # type: ignore
        self.images = []

        for x, row in enumerate(self.context):
            for y, piece in enumerate(row):
                if not piece or piece.image_data is None or not piece.image_data.any():
                    continue

                img = piece.image_data  # type: ignore
                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)  # type: ignore

                for _ in range(piece.rotation):
                    img = cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)  # type: ignore

                self.images.append(
                    self._axs[self.max_side_length - 1 - x][y].imshow(img)
                )  # type: ignore
        self._fig.canvas.draw()  # type: ignore
        self._fig.canvas.flush_events()  # type: ignore

    def store_image(self) -> None:
        path = Path(__file__).parent / Path("../../test_results/context_solved_puzzle_vis.png")
        path.parent.mkdir(exist_ok=True)
        self._fig.savefig(path, dpi=1400, bbox_inches="tight", pad_inches=0)
        print(f"File saved: {path}")
