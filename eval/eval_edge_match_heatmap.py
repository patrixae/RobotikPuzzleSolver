import os
import random
import unittest
from puzzle_solver.edge_matcher.edge_match_matrix import create_edge_match_matrix, create_edge_match_matrices
from puzzle_solver.file_parser import get_sample_1
from puzzle_solver.piece_matcher.mock_piece_matcher import MockPieceMatcher
from puzzle_solver.edge_matcher.composite_edge_matcher import EdgeMatchingAlgorithm
from puzzle_solver.solver.backtracking.solver import FrameSolver, InnerSolver
from puzzle_solver.edge_matcher.composite_edge_matcher import CompositeEdgeMatcher
from puzzle_solver.solver.puzzle_context import PuzzleContext
from puzzle_solver.test_data.generator.generator import Generator


class TestEdgeMatchHeatMap(unittest.TestCase):
    def test_edge_match_heatmap_generator(self):
        random.seed(1337)
        dim_x, dim_y = 5, 5
        puzzle = Generator(dim_x, dim_y).generate()
        normalized_puzzle = puzzle.get_normalize()
        edge_matcher = CompositeEdgeMatcher([EdgeMatchingAlgorithm.MOCK], normalized_puzzle)
        frame_matrix, inner_matrix = create_edge_match_matrices(
            edge_matcher.match, normalized_puzzle
        )

        full_matrix = create_edge_match_matrix(
            edge_matcher.match, normalized_puzzle
        )

        frame_matrix.plot_heatmap("eval-frame")
        inner_matrix.plot_heatmap("eval-inner")
        full_matrix.plot_heatmap("eval-full")

    def test_edge_match_heatmap_sample(self):
        os.environ["STRAIGHT_EDGE_THRESHOLD"] = "30" # todo hacky af
        random.seed(1337)
        puzzle = get_sample_1()
        normalized_puzzle = puzzle.get_normalize()
        edge_matcher = CompositeEdgeMatcher([EdgeMatchingAlgorithm.EDGEDISTANCE], normalized_puzzle)

        frame_matrix, inner_matrix = create_edge_match_matrices(
            edge_matcher.match, normalized_puzzle
        )
        full_matrix = create_edge_match_matrix(
            edge_matcher.match, normalized_puzzle
        )

        frame_matrix.plot_heatmap("eval-sample1-frame")
        inner_matrix.plot_heatmap("eval-sample1-inner")
        full_matrix.plot_heatmap("eval-sample1-full")
