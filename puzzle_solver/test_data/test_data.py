import random
from typing import Union

from puzzle_solver.model.puzzle import Puzzle
from puzzle_solver.test_data.generator.generator import Generator


def get_puzzle(
    rows: int = 10, cols: int = 20, seed: Union[None | int] = None
) -> Puzzle:
    """Generate a random Puzzle"""
    random.seed(seed)
    puzzle = Generator(rows, cols).generate()
    puzzle.shuffle()
    return puzzle
