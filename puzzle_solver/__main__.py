from argparse import ArgumentParser
import logging

from puzzle_solver import file_parser
from puzzle_solver.test_data import test_data
from puzzle_solver.edge_matcher import CompositeEdgeMatcher, EdgeMatchingAlgorithm
from puzzle_solver.piece_matcher import PieceMatcherImpl
from puzzle_solver.solver.ring_solver import RingSolver


def arg_parse() -> ArgumentParser:
    parser = ArgumentParser(description="Puzzle solver")
    parser.add_argument(
        "--log-level",
        "-l",
        type=str,
        choices=["CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"],
        help="set log level",
        default="WARNING",
    )
    parser.add_argument(
        "--mock", "-m", help="use generated test data", action="store_true"
    )
    parser.add_argument(
        "--edge-matcher",
        "-e",
        nargs="*",
        choices=[opt.value for opt in EdgeMatchingAlgorithm],
        default=None,
        help="Choose one or more options(default: ALL).",
    )
    parser.add_argument(
        "DATA", help="file storing puzzle data", type=str, nargs="?", default=None
    )

    return parser


def set_log_level(log_level: str):
    numeric_level = getattr(logging, log_level.upper(), None)
    if not isinstance(numeric_level, int):
        raise ValueError(f"Invalid log level: {log_level}")

    logging.basicConfig(level=numeric_level)


def main():
    parser = arg_parse()
    args = parser.parse_args()

    set_log_level(args.log_level)

    if not args.mock and args.DATA is None:
        logging.error("No data source specified")
        parser.print_help()
        exit(-1)

    puzzle = test_data.get_puzzle() if args.mock else file_parser.get_puzzle(args.DATA)

    edge_matcher = CompositeEdgeMatcher(args.edge_matcher, puzzle)
    piece_matcher = PieceMatcherImpl(edge_matcher)
    RingSolver(piece_matcher)


if __name__ == "__main__":
    main()
