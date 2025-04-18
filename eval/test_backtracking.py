import unittest
import random
import string

import matplotlib.pyplot as plot
import networkx as nx

from puzzle_solver.solver.backtracking import backtracking
from puzzle_solver.piece_matcher import PieceMatchResult
from eval.test_eval_edge_matcher import save_plot


def piece_matcher_get_next_piece(node: backtracking.Node):
    def get_rand_result():
        id_ = "".join(random.choices(string.ascii_uppercase + string.digits, k=5))
        return PieceMatchResult(id_, random.randint(0, 4), random.random())

    def get_node(res, node):
        return backtracking.Node(node, node.depth + 1, res.id, res.probability, 0, 0, 0)

    return [get_node(get_rand_result(), node) for i in range(3)]


def plot_tree(root, filename="backtracking-tree-graph"):
    def add_nodes_edges(graph, node, edge_labels):
        if node is None:
            return
        node_label = f"{node.piece_id}-{node.depth}"
        graph.add_node(node_label, probability=node.probability)
        for child in node.children:
            if child is not None:
                child_label = f"{child.piece_id}-{child.depth}"
                graph.add_node(child_label, probability=child.probability)
                graph.add_edge(node_label, child_label)
                edge_labels[(node_label, child_label)] = f"{child.probability:.2f}"
                add_nodes_edges(graph, child, edge_labels)

    edge_labels = {}
    graph = nx.DiGraph()
    add_nodes_edges(graph, root, edge_labels)
    fig, ax = plot.subplots(figsize=(40, 32))
    pos = nx.nx_agraph.graphviz_layout(
        graph, prog="dot", args="-Gnodesep=4 -Granksep=4"
    )
    nx.draw(
        graph,
        pos,
        with_labels=True,
        node_color="lightblue",
        edge_color="gray",
        arrows=True,
        ax=ax,
    )
    nx.draw_networkx_edge_labels(graph, pos, edge_labels=edge_labels, ax=ax)
    plot.title("Backtracking tree")
    save_plot(fig, filename, 300)
    plot.close(fig)


class TestBacktracking(unittest.TestCase):
    def test_backtracking(self):
        pieces = 50  # How many pieces must be matched
        threshold = 0.7  # Cut off probability
        iterations = pieces**2
        root = backtracking.Node(None, "root", 0, 0, 0, 0, 0)
        root.children = piece_matcher_get_next_piece(root)

        # we wont need more than pieces**2 iterations
        for _ in range(iterations):
            best_node = backtracking.find_best(root)
            if best_node.depth == (pieces - 1):  # reduce by one because we start at 0
                break
            best_node.children = piece_matcher_get_next_piece(best_node)
            backtracking.remove_bad_children(best_node, threshold)

        else:
            # If we reach the else clause, the loop never broke
            self.fail(f"Failed to find a solution within {iterations} iterations")
        plot_tree(root)
