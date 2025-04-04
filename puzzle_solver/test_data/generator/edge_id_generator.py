class EdgeIdGenerator:
    """
    Not thread save !
    """

    def __init__(self) -> None:
        self.count = 0

    def get_next_id(self) -> str:
        edge_id = str(self.count)
        self.count += 1
        return edge_id

    def reset(self) -> None:
        self.count = 0
