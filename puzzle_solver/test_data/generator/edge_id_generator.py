class EdgeIdGenerator:
    """
    Not thread save !
    """

    def __init__(self) -> None:
        self.count = 0

    def get_next_id(self) -> str:
        id = str(self.count)
        self.count += 1
        return id

    def reset(self):
        self.count = 0
