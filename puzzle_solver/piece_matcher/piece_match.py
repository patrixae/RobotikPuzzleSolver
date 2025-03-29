from dataclasses import dataclass
from typing import Optional, Union

@dataclass
class PieceMatch:
    id: int
    edge: Union[0,1,2,3]
    probability: float
    