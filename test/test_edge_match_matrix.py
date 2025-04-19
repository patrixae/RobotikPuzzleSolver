import unittest
import random
from puzzle_solver.test_data.generator import Generator
from puzzle_solver.edge_matcher import (
    CompositeEdgeMatcher,
    EdgeMatchingAlgorithm,
    create_edge_match_matrices,
)


def check_size(testcase: unittest.TestCase, dim_x: int, dim_y: int):
    puzzle = Generator(dim_x, dim_y).generate()
    edge_matcher = CompositeEdgeMatcher([EdgeMatchingAlgorithm.MOCK], puzzle)
    inner, frame = create_edge_match_matrices(edge_matcher.match, puzzle)
    frame_pieces = dim_x * 2 + dim_y * 2 - 4
    frame_amount = 16 + (frame_pieces - 4) * 3
    total_edges = 4 * len(puzzle.pieces)
    inner_amount = total_edges - frame_amount
    testcase.assertEqual(len(frame.matrix), frame_amount)
    testcase.assertEqual(len(inner.matrix), inner_amount)


class TestEdgeMatchMatrix(unittest.TestCase):
    def test_various_sizes(self):
        test_dims = [(2, 2), (3, 3), (2, 15), (5, 5), (8, 10)]

        def rand_dim():
            return random.randint(2, 16)

        test_dims += [(rand_dim(), rand_dim()) for _ in range(5)]

        for ds in test_dims:
            with self.subTest(dim_x=ds[0], dim_y=ds[1]):
                check_size(self, *ds)
