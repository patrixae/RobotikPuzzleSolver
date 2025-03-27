from dataclasses import dataclass
from typing import Optional

from lib.model.edge import Edge

@dataclass
class PieceContext:
    top_edge: Optional[Edge]
    right_edge: Optional[Edge]
    bottom_edge: Optional[Edge]
    left_edge: Optional[Edge]
