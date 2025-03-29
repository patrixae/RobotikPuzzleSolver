from argparse import ArgumentParser
import logging

import puzzle_solver.file_parser
from puzzle_solver import test_data
from puzzle_solver.edge_matcher import EdgeMatcher, EdgeMatchingAlgorithm
from puzzle_solver.piece_matcher import PieceMatcher
from puzzle_solver.solver import Solver


def arg_parse() -> ArgumentParser:
    parser = ArgumentParser(description="Puzzle solver")
    parser.add_argument(
        "--log-level",
        "-l", 
        type=str, 
        choices=["CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"], 
        help="set log level",
        default="WARNING"
    )
    parser.add_argument("--mock", "-m", help="use generated test data", action="store_true")
    parser.add_argument(
        "--edge-matcher", "-e",
        nargs="*",
        choices=[ opt.value for opt in EdgeMatchingAlgorithm ],
        default=None,
        help="Choose one or more options(default: ALL)."
    )
    parser.add_argument("DATA", help="file storing puzzle data", type=str, nargs="?",  default=None)

    return parser


def set_log_level(log_level: str):
    numeric_level = getattr(logging, log_level.upper(), None)
    if not isinstance(numeric_level, int):
        raise ValueError(f'Invalid log level: {args.log_level}')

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
    
    edge_matcher = EdgeMatcher(args.edge_matcher)
    piece_matcher = PieceMatcher(edge_matcher)

    Solver(piece_matcher)


if __name__ == "__main__":
    main()
