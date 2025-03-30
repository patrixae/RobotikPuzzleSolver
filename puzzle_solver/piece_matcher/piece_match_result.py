from dataclasses import dataclass
from typing import Literal

@dataclass
class PieceMatchResult:
    id: int
    edge: Literal[0,1,2,3]
    probability: float
    