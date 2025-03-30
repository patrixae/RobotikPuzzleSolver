from dataclasses import dataclass
from typing import Literal

@dataclass
class PieceMatchResult:
    id: str
    edge: Literal[0,1,2,3]
    probability: float
    