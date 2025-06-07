from copy import deepcopy
import matplotlib.pyplot as plt
import unittest
import math
import numpy as np
from itertools import permutations
from sortedcontainers import SortedList

from numpy.typing import NDArray
from puzzle_solver.edge_matcher.composite_edge_matcher import (
    CompositeEdgeMatcher,
    EdgeMatchingAlgorithm,
)
from puzzle_solver.edge_matcher.edge_match_matrix import EdgeMatchMatrix, create_edge_match_matrix
from puzzle_solver.file_parser import get_sample_1
from puzzle_solver.model.puzzle import Puzzle
from puzzle_solver.model.puzzle_piece import PuzzlePiece
from puzzle_solver.solver.gradient.gradient_solver import GradientSolver
from puzzle_solver.test_data.generator.generator import Generator
from puzzle_solver.test_data.test_data import get_puzzle
from test.solver.assert_puzzle_solved import assert_puzzle_solved
from dataclasses import dataclass


@dataclass
class Quadruple:
    match_val: float
    x1: int
    x2: int
    y1: int
    y2: int
    

class BoundedSortedList:
    def __init__(self, key, maxlen: int):
        self.key = key
        self.maxlen = maxlen
        self._list = SortedList(key=self._wrapped_key)

    def _wrapped_key(self, item):
        k = self.key(item)
        return -k

    def add(self, item):
        self._list.add(item)
        if len(self._list) > self.maxlen:
            self._list.pop(-1)

    def __iter__(self):
        return iter(self._list)

    def __len__(self):
        return len(self._list)

    def __getitem__(self, i):
        return self._list[i]

    def __repr__(self):
        return repr(list(self._list))

def reinforced_multiply(A, B):
    A_exp = A[:, :, None]  # shape (n, m, 1)
    B_exp = B.T[None, :, :]  # shape (1, m, m)
    
    power_1 = np.power(A_exp, 1/B_exp)  # (n, m, m)
    power_2 = np.power(B_exp, 1/A_exp)  # (n, m, m)

    result = (power_1 * power_2).sum(axis=1)  # sum over k
    return result

def softmax_columnwise(x):
    e_x = np.exp(x - np.max(x, axis=0, keepdims=True))  # numerical stability
    return e_x / (e_x.sum(axis=0, keepdims=True) + 1e-8)

def speciale(pmm: NDArray[np.float32], id_lookup: list[str]):
    for u in range(pmm.shape[0]):
        max_v = 0
        max_i = 0
        for v in range(pmm.shape[0]):
            if u == v:
                continue

            p1 = id_lookup[u]
            p2 = id_lookup[v]
            r1 = pmm[u]
            r2 = pmm[v]
            row = np.zeros_like(pmm[0])
            for i in range(pmm.shape[0]):
                row[i] = math.pow(pmm[u][i], 1/pmm[v][i]) * math.pow(pmm[v][i], 1/pmm[u][i])
            row /= sum(row)
            total = sum(sorted(row, reverse=True)[:2])
            if total > max_v:
                max_v = total
                max_i = v
        print(f"{id_lookup[u]} matches best with {id_lookup[max_i]}")

def speciale2(pmm: NDArray[np.float32], id_lookup: list[str], frame_pieces: int):
    approx_quadruples = pmm.shape[0]*4 - 2 * frame_pieces - 4 # every piece in the middle is in 4 quadruples (except for edges 2 and corners 1)
    quadruples = BoundedSortedList(lambda q: q.match_val, approx_quadruples)
    for x1 in range(pmm.shape[0]):
        for y1 in range(pmm.shape[0]):
            for x2 in range(x1+1, pmm.shape[0]):
                for y2 in range(y1+1, pmm.shape[0]):
                    match_val = pmm[x1][y1] + pmm[x1][y2] + pmm[x2][y2] + pmm[x1][y2]
                    quadruples.add(Quadruple(match_val, x1, x2, y1, y2))
    mat = np.zeros_like(pmm, dtype=np.int8)
    for quad in quadruples:
        mat[quad.x1][quad.y1] = 1
        mat[quad.x2][quad.y1] = 1
        mat[quad.x1][quad.y2] = 1
        mat[quad.x2][quad.y2] = 1
    plot_confusion(mat, id_lookup)

def speciale3(puzzle: Puzzle, emm: EdgeMatchMatrix):
    frame_pieces = 3*2+2*7-4
    approx_quadruples = len(puzzle)*4 - 2 * frame_pieces - 4 # every piece in the middle is in 4 quadruples (except for edges 2 and corners 1)
    quadruples = BoundedSortedList(lambda q: q.match_val, round(approx_quadruples))
    emm.normalize_rows()
    emm.exponentiate()
    emm.normalize_rows()
    for i_p1 in range(len(puzzle)):
        piece1 = puzzle.pieces[i_p1]
        for i_p2 in range(i_p1+1, len(puzzle)):
            piece2 = puzzle.pieces[i_p2]
            for i_p3 in range(i_p2+1, len(puzzle)):
                piece3 = puzzle.pieces[i_p3]
                for i_p4 in range(i_p3+1, len(puzzle)):
                    piece4 = puzzle.pieces[i_p4]
                    # 4*3*2 == constant !
                    for p1, p2, p3, p4 in permutations([(piece1, i_p1), (piece2, i_p2), (piece3, i_p3), (piece4, i_p4)], 4):
                        match_val = optim_orientation(p1[0], p2[0], p3[0], p4[0], emm)
                        quadruples.add(Quadruple(match_val, p1[1], p4[1], p2[1], p3[1]))
    
    mat = np.zeros((len(puzzle), len(puzzle)), dtype=np.int8)
    for quad in quadruples:
        mat[quad.x1][quad.y1] = 1
        mat[quad.x2][quad.y1] = 1
        mat[quad.x1][quad.y2] = 1
        mat[quad.x2][quad.y2] = 1
    plot_confusion(mat, [piece.id for piece in puzzle])


def optim_orientation(l1: PuzzlePiece,l2: PuzzlePiece,u1: PuzzlePiece,u2: PuzzlePiece, emm: EdgeMatchMatrix)->float:
    # todo js only works for now
    #l1, l2 = deepcopy(l1_), deepcopy(l2_)
    #u1, u2 = deepcopy(u1_), deepcopy(u2_)
    best_match = 0
    for _ in range(4):
        l1.rotate_edges()
        for _ in range(4):
            l2.rotate_edges()
            for _ in range(4):
                u1.rotate_edges()
                for _ in range(4):
                    u2.rotate_edges()
                    match_val = emm.matrix[emm.index_by_id[u1.right_edge.id]][emm.index_by_id[u2.left_edge.id]] * \
                    emm.matrix[emm.index_by_id[u1.bottom_edge.id]][emm.index_by_id[l1.top_edge.id]]* \
                    emm.matrix[emm.index_by_id[u2.bottom_edge.id]][emm.index_by_id[l2.top_edge.id]]* \
                    emm.matrix[emm.index_by_id[l1.right_edge.id]][emm.index_by_id[l2.left_edge.id]]
                    best_match = max(best_match, match_val)
    return best_match

def plot_confusion(mat: NDArray[np.int8], id_lookup: list[str]):
    lookup = {id:i for i, id in enumerate(id_lookup)}
    truth = np.zeros_like(mat)
    for i in range(2,4):
        for j in range(2,8):
            v1 = lookup[f"p{i-1}{j-1}"]
            v2 = lookup[f"p{i-1}{j}"]
            v3 = lookup[f"p{i}{j-1}"]
            v4 = lookup[f"p{i}{j}"]
            truth[v1][v2] = 1
            truth[v1][v3] = 1
            truth[v4][v2] = 1
            truth[v4][v3] = 1
    truth |= truth.T
    plt.clf()
    TP = (mat == 1) & (truth == 1)
    FP = (mat == 1) & (truth == 0)
    FN = (mat == 0) & (truth == 1)
    TN = (mat == 0) & (truth == 0)

    # Assign colors (R, G, B)
    colored = np.zeros((*mat.shape, 3))
    colored[TP] = [0, 1, 0]       # Green
    colored[FP] = [1, 0, 0]       # Red
    colored[FN] = [0.5, 0, 0.5]   # Purple
    colored[TN] = [1, 1, 1]       # White

    # Plot
    plt.figure(figsize=(8, 8))
    plt.imshow(colored, interpolation='none')
    plt.xticks(list(range(len(id_lookup))), id_lookup, rotation=90)
    plt.yticks(list(range(len(id_lookup))), id_lookup)
    plt.show()


class TestGradientSolver(unittest.TestCase):

    def test_solver(self):
        dim_x, dim_y = 5, 5
        puzzle = Generator(dim_x, dim_y).generate()
        puzzle.shuffle(42)
        normalized_puzzle = puzzle.get_normalize()
        edge_matcher = CompositeEdgeMatcher([EdgeMatchingAlgorithm.MOCK], puzzle)
        matrix = create_edge_match_matrix(edge_matcher.match, normalized_puzzle)
        solved_puzzle = GradientSolver("test_results/test_gradient_solver").solve(
            puzzle, matrix
        )
        assert_puzzle_solved(solved_puzzle, dim_x, dim_y)
    
    def test_gpt(self):
        puzzle_pieces = [piece for piece in get_sample_1().pieces if int(piece.id.removeprefix("p")) < 41]
        puzzle = Puzzle(puzzle_pieces)
        puzzle.shuffle(42)
        normalized_puzzle = puzzle.get_normalize()
        edge_matcher = CompositeEdgeMatcher([EdgeMatchingAlgorithm.BITMAP_IMAGE], puzzle)
        matrix = create_edge_match_matrix(edge_matcher.match, normalized_puzzle)

        pmm, piece_ids = matrix.to_piece_match()
        pmm = np.exp(pmm)
        #pmm = pmm / (pmm.sum(axis=0, keepdims=True) + 1e-8)
        #pmm = softmax_columnwise(pmm)
        #speciale3(puzzle, matrix)

        for _ in range(100):
            plt.clf()
            plt.imshow(pmm)
            plt.xticks(list(range(len(piece_ids))), piece_ids, rotation=90)
            plt.yticks(list(range(len(piece_ids))), piece_ids)
            plt.show()
            speciale2(pmm, piece_ids, 2*3 + 2*7 - 4)

            #pmm += pmm @ pmm.T * 0.001
            #pmm = reinforced_multiply(pmm, pmm)

            pmm = softmax_columnwise(pmm)

            np.fill_diagonal(pmm, 0)
            print(pmm)

        pmm = pmm * 255
        print(pmm)

    def test_solver_sample(self):
        puzzle = get_sample_1()
        puzzle.shuffle(42)
        normalized_puzzle = puzzle.get_normalize()
        edge_matcher = CompositeEdgeMatcher([EdgeMatchingAlgorithm.BITMAP_IMAGE], puzzle)
        matrix = create_edge_match_matrix(edge_matcher.match, normalized_puzzle)

        matrix.exponentiate()
        matrix.normalize_rows()
        matrix.cutoff(10)
        #matrix.normalize_rows()
        solved_puzzle = GradientSolver("test_results/test_gradient_solver_image").solve(
            puzzle, matrix
        )
