import unittest
import random
import string

import puzzle_solver.solver.backtracking as backtracking
from puzzle_solver.piece_matcher import PieceMatchResult

def piece_matcher_get_next_piece(depth):
    def get_rand_result():
        id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
        return PieceMatchResult(id, random.randint(0, 4), random.random())

    def get_node(res, depth):
        return backtracking.Node(res.id, res.probability, depth + 1)

    return [ get_node(get_rand_result(), depth) for i in range(3) ]


class TestBacktracking(unittest.TestCase):
    def test_backtracking(self):
        pieces = 9 # How many pieces must be matched
        root = backtracking.Node("root", 0, 0)
        root.children = piece_matcher_get_next_piece(root.depth)

        for child in root.children:
            print(child.depth)

        # we wont need more than 100 iterations
        for i in range(100):
            backtracking.remove_bad_nodes(root, 0.5)
            best_node = backtracking.find_best(root)
            print(f"{best_node.depth}")
            if best_node.depth == (pieces - 1): # reduce by one because we start at 0
                break
            best_node.children = piece_matcher_get_next_piece(best_node.depth)
        else:
            # If we reach the else clause, the loop never broke
            self.fail("Failed to find a solution within 100 iterations")
