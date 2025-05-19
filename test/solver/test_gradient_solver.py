import torch
import unittest
import torch.nn.functional as F

from puzzle_solver.edge_matcher.composite_edge_matcher import CompositeEdgeMatcher, EdgeMatchingAlgorithm
from puzzle_solver.edge_matcher.edge_match_matrix import create_edge_match_matrix
from puzzle_solver.solver.gradient_solver import GradientSolver
from puzzle_solver.test_data.generator.generator import Generator
from test.solver.assert_puzzle_solved import assert_puzzle_solved


class TestGradientSolver(unittest.TestCase):

    def test_something(self):
        a = torch.tensor([[2,3],[4,5]], dtype=torch.float32)
        print(a.mean(dim=0))# - a.mean(dim=1))
        print(a-a.mean(dim=0))# - a.mean(dim=1))

    def test_solver(self):
        torch.set_printoptions(threshold=100, precision=2, sci_mode=False)
        

        dim_x, dim_y = 7, 7
        puzzle = Generator(dim_x, dim_y).generate()
        #puzzle.pieces[1], puzzle.pieces[3] = puzzle.pieces[3], puzzle.pieces[1]
        puzzle.shuffle(42)
        normalized_puzzle = puzzle.get_normalize()
        edge_matcher = CompositeEdgeMatcher([EdgeMatchingAlgorithm.MOCK])
        matrix = create_edge_match_matrix(
            edge_matcher.match, normalized_puzzle
        )
        GradientSolver().solve(matrix)
        #assert_puzzle_solved(solved_puzzle, dim_x, dim_y)
