import os
import pickle
import numpy as np
from typing import Tuple
import unittest
import random
from puzzle_solver.edge_matcher.edge_distance.edge_matcher import EdgeDistanceEdgeMatcher
from puzzle_solver.edge_matcher.edge_match_matrix import EdgeAttributes, EdgeMatchMatrix
from puzzle_solver.edge_matcher.mock.edge_matcher import MockEdgeMatcher
from puzzle_solver.file_parser import get_sample_1
from puzzle_solver.test_data.generator import Generator
from puzzle_solver.edge_matcher import (
    CompositeEdgeMatcher,
    create_edge_match_matrices,
)
from puzzle_solver.edge_matcher.edge_match_algorithm import EdgeMatchingAlgorithm
from puzzle_solver.test_data.test_data import get_puzzle


def check_size(testcase: unittest.TestCase, dim_x: int, dim_y: int):
    puzzle = Generator(dim_x, dim_y).generate()
    edge_matcher = CompositeEdgeMatcher([EdgeMatchingAlgorithm.MOCK], puzzle)
    frame, inner = create_edge_match_matrices(edge_matcher.match, puzzle)
    frame_pieces = dim_x * 2 + dim_y * 2 - 4
    frame_amount = 16 + (frame_pieces - 4) * 3
    total_edges = 4 * len(puzzle.pieces)
    inner_amount = total_edges - frame_amount
    testcase.assertEqual(len(frame.matrix), frame_amount)
    testcase.assertEqual(len(inner.matrix), inner_amount)


class TestEdgeMatchMatrix(unittest.TestCase):
    def test_various_sizes(self):
        test_dims = [(2, 2), (2, 15), (5, 5), (8, 10)]

        def rand_dim():
            return random.randint(2, 16)

        test_dims += [(rand_dim(), rand_dim()) for _ in range(5)]

        for ds in test_dims:
            with self.subTest(dim_x=ds[0], dim_y=ds[1]):
                check_size(self, *ds)

    def test_serialization(self):
        os.environ["MATRIX_CACHE"] = "1"
        puzzle = get_puzzle(5, 5, 42)
        edge_matcher = CompositeEdgeMatcher([EdgeMatchingAlgorithm.MOCK], puzzle)
        frame, inner = create_edge_match_matrices(edge_matcher.match, puzzle)
        with open("data/edge_match_matrices.pkl", "rb") as f:
            result: Tuple[EdgeMatchMatrix, EdgeMatchMatrix] = pickle.load(f)
        serialized_frame, serialized_inner = result
        self.assertListEqual(frame.matrix.tolist(), serialized_frame.matrix.tolist())
        self.assertListEqual(inner.matrix.tolist(), serialized_inner.matrix.tolist())
        os.environ["MATRIX_CACHE"] = ""

    def test_tmp(self):
        k=3
        arr = np.array([
            [1,2,3,4,10],
            [3,4,5,6,0]
        ])
        result = np.zeros_like(arr)
        row_indices = np.arange(arr.shape[0])[:, None]
        top_k_indices = np.argpartition(arr, -k, axis=1)[:, -k:]
        result[row_indices, top_k_indices] = arr[row_indices, top_k_indices]
        print(result)
    
    def test_row_wise_normalization(self):
        puzzle = get_sample_1().get_normalize()
        edges = [attribute for piece in puzzle.pieces for attribute in EdgeAttributes.from_piece(piece)]
        emm = EdgeMatchMatrix(EdgeDistanceEdgeMatcher(puzzle).match, edges)
        print(emm.matrix[1])
