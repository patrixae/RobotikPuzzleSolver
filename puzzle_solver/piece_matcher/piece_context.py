from dataclasses import dataclass
from typing import Iterator, Optional

from puzzle_solver.model import Edge


@dataclass
class PieceContext:
    top_edge: Optional[Edge] = None
    right_edge: Optional[Edge] = None
    bottom_edge: Optional[Edge] = None
    left_edge: Optional[Edge] = None

    def __iter__(self) -> Iterator[Optional["Edge"]]:
        yield self.top_edge
        yield self.right_edge
        yield self.bottom_edge
        yield self.left_edge

    def get_context_size(self) -> int:
        size = 0
        for edge in self:
            if edge is not None:
                size += 1
        return size

    def size(self) -> int:
        return sum(1 if edge is not None else 0 for edge in self)
