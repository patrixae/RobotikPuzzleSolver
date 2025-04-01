from puzzle_solver.model.puzzle import Puzzle
from puzzle_solver.test_data.generator.generator import Generator


def get_puzzle(rows=10, cols=20) -> Puzzle:
    puzzle = Generator(rows, cols).generate()
    puzzle.shuffle()
    return puzzle
