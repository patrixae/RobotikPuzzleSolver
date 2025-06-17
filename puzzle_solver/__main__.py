from argparse import ArgumentParser
import logging
import sys
from typing import Any

from puzzle_solver import file_parser
from puzzle_solver.edge_matcher.edge_match_matrix import (
    create_edge_match_matrices,
)
from puzzle_solver.test_data import test_data
from puzzle_solver.edge_matcher.composite_edge_matcher import CompositeEdgeMatcher
from puzzle_solver.edge_matcher.edge_match_algorithm import EdgeMatchingAlgorithm
from puzzle_solver.piece_matcher import PieceMatcher
from puzzle_solver.solver.backtracking.solver import Solver


def arg_parse() -> ArgumentParser:
    """
    Generate Argument Parser for command line arguments.

    Following arguments are defined:
    - log_level
    - mock
    - edge_matcher
    - DATA
    """
    parser = ArgumentParser(description="Puzzle solver")
    parser.add_argument(
        "--log-level",
        "-l",
        type=str,
        choices=["CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"],
        help="set log level",
        default="WARNING",
    )
    parser.add_argument("--mock", "-m", help="use generated test data", action="store_true")
    parser.add_argument(
        "--edge-matcher",
        "-e",
        nargs="*",
        choices=[opt.value for opt in EdgeMatchingAlgorithm],
        default=None,
        help="Choose one or more options(default: ALL).",
    )
    parser.add_argument("DATA", help="file storing puzzle data", type=str, nargs="?", default=None)

    return parser


def set_log_level(log_level: str) -> None:
    """
    Set the log level to the given level.

    Raises a ValueError if the Log Level is invalid.
    """
    numeric_level: int | Any = getattr(logging, log_level.upper(), None)  # type: ignore
    if not isinstance(numeric_level, int):  # type: ignore
        raise ValueError(f"Invalid log level: {log_level}")

    logging.basicConfig(level=numeric_level)


def main() -> None:
    parser = arg_parse()
    args = parser.parse_args()

    set_log_level(args.log_level)  # type: ignore

    if not args.mock and args.DATA is None:  # type: ignore
        logging.error("No data source specified")
        parser.print_help()
        sys.exit(-1)

    puzzle = (
        test_data.get_puzzle() if args.mock else file_parser.get_puzzle(args.DATA)  # type: ignore
    )

    normalized_puzzle = puzzle.get_normalize()

    edge_matcher = CompositeEdgeMatcher(
        [EdgeMatchingAlgorithm.BITMAP_IMAGE, EdgeMatchingAlgorithm.EUCLIDEAN], normalized_puzzle
    )
    frame_matrix, inner_matrix = create_edge_match_matrices(edge_matcher.match, normalized_puzzle)

    piece_matcher_frame = PieceMatcher(frame_matrix, puzzle)
    piece_matcher_inner = PieceMatcher(inner_matrix, puzzle)
    straight_edge = piece_matcher_frame.get_straight_edge()
    Solver(piece_matcher_frame, piece_matcher_inner, normalized_puzzle, straight_edge).solve()


if __name__ == "__main__":
    main()
