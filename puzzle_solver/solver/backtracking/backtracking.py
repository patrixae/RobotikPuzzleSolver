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
    x: int
    y: int
    children: list[Optional["Node"]] = field(default_factory=list)

    def __lt__(self, other: "Node") -> bool:
        return self.probability > other.probability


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


def remove_bad_children(node: Node, threshold: float) -> None:
    """Removes children of a node if these have a probability lower than threshold"""
    pruned_children: list[Optional[Node]] = []
    for child in node.children:
        if child is not None and child.probability >= threshold:
            pruned_children.append(child)
    node.children = pruned_children


def remove_bad_nodes(node: Optional[Node], threshold: float) -> Optional[Node]:
    """removes all nodes in the graph with a probability lower than threshold."""
    if node is None:
        return None
    pruned_children: list[Optional[Node]] = []
    for c in node.children:
        pruned_child = remove_bad_nodes(c, threshold)
        if pruned_child is not None:
            pruned_children.append(pruned_child)
    node.children = pruned_children

    if node.probability < threshold:
        return None
    return node
