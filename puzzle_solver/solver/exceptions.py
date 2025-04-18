
class NoSolutionError(Exception):
    def __init__(self) -> None:
        super().__init__("No solution found")


