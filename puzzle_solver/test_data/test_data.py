from puzzle_solver.model.puzzle import Puzzle
from puzzle_solver.test_data.generator.generator import Generator

COLUMNS = 20 
ROWS    = 10

def get_puzzle() -> Puzzle:
    puzzle = Generator(ROWS, COLUMNS).generate()
    puzzle.shuffle()
    return puzzle
