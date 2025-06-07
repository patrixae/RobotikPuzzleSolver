# pylint: disable=too-many-instance-attributes

from dataclasses import dataclass, field
import heapq
from typing import Optional


@dataclass
class Node:
    parent: Optional["Node"]
    depth: int
    piece_id: str
    probability: float
    orientation: int
    children: list[Optional["Node"]] = field(default_factory=list)

    def __lt__(self, other: "Node") -> bool:
        return self.probability > other.probability

    def get_ancestry(self) -> list["Node"]:
        """Return list of nodes from self up to the root (including self)."""
        lineage = []
        current: Optional["Node"] = self
        while current is not None:
            lineage.append(current)
            current = current.parent
        lineage.reverse()
        return lineage


class NoSolutionError(Exception):
    def __init__(self, node: Node, message: str = "No solution found") -> None:
        super().__init__(message)
        self.node = node


def find_best(node: Optional[Node]) -> Optional[Node]:
    frontier: list[Node] = []
    if node is None:
        return None
    heapq.heappush(frontier, node)
    best: Optional[Node] = None
    while frontier:
        current = heapq.heappop(frontier)
        if not current.children:
            if best is None or current.probability > best.probability:
                best = current
        else:
            for child in current.children:
                if child is not None:
                    heapq.heappush(frontier, child)
    return best


def remove_node(node: Node) -> None:
    parent = node.parent
    if not parent:
        raise ValueError("Trying to remove root node")

    for idx, child in enumerate(parent.children):
        if child is node:
            parent.children[idx] = None
            return
    raise ValueError("Fatal, Node not present in parent")
