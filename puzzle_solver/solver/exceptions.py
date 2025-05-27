class NoSolutionError(Exception):
    def __init__(self, message: str = "No solution found") -> None:
        super().__init__(message)
