import heapq
from typing import Optional
from puzzle_solver.edge_matcher.edge_match_matrix import Probability


class Node:
    def __init__(self, piece_id: str, probability: Probability, depth: int) -> None:
        self.piece_id: str = piece_id
        self.probability: Probability = probability
        self.depth: int = depth
        self.children: list[Optional["Node"]] = []

    def __lt__(self, other: "Node") -> bool:
        return self.probability > other.probability


def find_best(node: Optional[Node]) -> Optional[Node]:
    frontier: list[Node] = []
    if node is None:
        return None
    heapq.heappush(frontier, node)
    best: Optional[Node] = None
    while frontier:
        current: Node = heapq.heappop(frontier)
        if current is None:
            continue
        if not current.children:
            if best is None or current.probability > best.probability:
                best = current
        else:
            for child in current.children:
                if child is not None:
                    heapq.heappush(frontier, child)
    return best


def remove_bad_children(node: Node, threshold: Probability):
    """Removes children of a node if these have a probabilty lower than threshold"""
    pruned_children = []
    for child in node.children:
        if child is not None and child.probability >= threshold:
            pruned_children.append(child)
    node.children = pruned_children

def remove_bad_nodes(node: Optional[Node], threshold: Probability) -> Optional[Node]:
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
