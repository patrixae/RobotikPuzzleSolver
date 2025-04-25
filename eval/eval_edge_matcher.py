import os
import unittest
import matplotlib.pyplot as plot

from puzzle_solver.test_data import get_puzzle
from puzzle_solver.edge_matcher.edge_match_matrix import (
    EdgeMatchMatrix,
    create_edge_match_matrix,
)
from puzzle_solver.piece_matcher.mock_piece_matcher import MockPieceMatcher
from puzzle_solver.edge_matcher.composite_edge_matcher import CompositeEdgeMatcher
from puzzle_solver.edge_matcher.composite_edge_matcher import EdgeMatchingAlgorithm


def save_plot(fig, filename: str, dpi: int = 100):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base_dir, f"../test_results/{filename}.png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.savefig(path, bbox_inches="tight", dpi=dpi)
    print(f"File written: {path}")


def plot_edge_match_matrix(edge_match_matrix: EdgeMatchMatrix, alg: str):
    fig, ax = plot.subplots(figsize=(16, 12))

    flattened_matrix = [i for sub in edge_match_matrix.matrix for i in sub]

    counts, _, bars = ax.hist(flattened_matrix, bins=10, edgecolor="black")
    ax.set_xlabel("Probability")
    ax.set_ylabel("Count")
    ax.set_title(f"Edge Matcher Eval: {alg}")
    for bar_, count in zip(bars, counts):
        ax.text(
            bar_.get_x() + bar_.get_width() / 2,
            count,
            count,
            ha="center",
            va="bottom",
            fontsize=9,
        )
    save_plot(fig, f"edge-match-matrix-{alg}-eval")
    plot.close(fig)


class TestEvalEdgeMatcher(unittest.TestCase):
    def test_mock_piece_matcher(self):
        puzzle = get_puzzle(9, 9, 42)
        edge_matcher = CompositeEdgeMatcher([EdgeMatchingAlgorithm.MOCK])
        edge_match_matrix = create_edge_match_matrix(edge_matcher.match, puzzle)

        plot_edge_match_matrix(
            edge_match_matrix,
            "Mock-Piece-Matcher",
        )
