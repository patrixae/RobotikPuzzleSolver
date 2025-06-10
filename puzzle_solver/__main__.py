from argparse import ArgumentParser
import logging
import sys
from typing import Any

from puzzle_solver import file_parser
from puzzle_solver.edge_matcher.edge_match_matrix import create_edge_match_matrix
from puzzle_solver.model import Edge
from puzzle_solver.test_data import test_data
from puzzle_solver.edge_matcher.composite_edge_matcher import CompositeEdgeMatcher
from puzzle_solver.edge_matcher.edge_match_algorithm import EdgeMatchingAlgorithm
from puzzle_solver.piece_matcher import PieceMatcher
from puzzle_solver.solver.bottom_up_solver import BottomUpSolver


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

    puzzle = puzzle.get_normalize()

    edge_matcher = CompositeEdgeMatcher(args.edge_matcher, puzzle)
    edge_match_matrix = create_edge_match_matrix(edge_matcher.match, puzzle)
    piece_matcher = PieceMatcher(edge_match_matrix)
    BottomUpSolver(
        piece_matcher, puzzle, Edge([], "straight", "straight_piece_id")
    )  # todo give straight edge to solver


if __name__ == "__main__":
    main()
