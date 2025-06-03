import unittest
from puzzle_solver.file_parser import get_sample_1


class TestFileParser(unittest.TestCase):

    def test_load_sample_data(self):
        puzzle = get_sample_1()
        assert len(puzzle) != 0, "loaded empty puzzle"
        for piece in puzzle:
            assert len(piece.edges) != 0, "loaded empty piece"
            for edge in piece:
                assert len(edge.points) != 0, "loaded empty edge"
                for point in edge:
                    assert point.x is not None
                    assert point.y is not None
