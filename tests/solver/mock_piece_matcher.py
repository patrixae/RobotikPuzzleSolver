import math
from copy import deepcopy

from puzzle_solver.edge_matcher import EdgeMatchMatrix
from puzzle_solver.model.puzzle import Puzzle
from puzzle_solver.model.edge import Edge
from puzzle_solver.piece_matcher import PieceContext, PieceMatchResult, PieceMatcher

class MockPieceMatcher(PieceMatcher):
    def __init__(self, puzzle: Puzzle):
        self.puzzle = deepcopy(puzzle)
        self.puzzle.normalize()
        edges = puzzle.get_edges()
        self.edge_match_matrix = compute_match_matrix(edges)
    

    def match_piece(self, context: PieceContext) -> list[PieceMatchResult]:
        for edge in context:
            print(edge)
        raise Exception("not implemented")

def compute_match_matrix(edges: list[Edge]) -> EdgeMatchMatrix:
    matrix: EdgeMatchMatrix = []
    for i, edge1 in enumerate(edges):
        row: list[float] = []
        for j, edge2 in enumerate(edges):
            if i==j:
                row.append(0)
            else:
                row.append(compare_edge(edge1, edge2))
        matrix.append(row)
    return matrix

def compare_edge(e1: Edge, e2: Edge) -> float:
    diff = e1 - e2
    diff_sum = sum([p.length() for p in diff.points])
    return math.exp(-diff_sum)