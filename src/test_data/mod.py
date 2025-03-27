from model.puzzle import Puzzle

COLUMNS = 20 
ROWS    = 10

def get() -> Puzzle:
    puzzle = Generator(ROWS, COLUMNS).generate()
    puzzle.shuffle()
