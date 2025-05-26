from math import isqrt
from typing import Tuple
from puzzle_solver.model import Puzzle


def calculate_dimensions(puzzle: Puzzle) -> Tuple[int, int]:
    """calculate dimensions of puzzle"""
    n = len(puzzle)
    fp = __count_frame_pieces(puzzle)
    h = ((fp + 4) + isqrt((fp + 4) ** 2 - 16 * n)) // 4
    w = n // h
    return (w, h)


def __count_frame_pieces(puzzle: Puzzle) -> int:
    return len([piece for piece in puzzle if piece.is_frame])
