from dataclasses import dataclass
from typing import Literal


@dataclass
class PieceMatchResult:
    id: str
    piece_orientation: Literal[0, 1, 2, 3]
    probability: float
