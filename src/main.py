from argparse import ArgumentParser
import logging


import file_parser
import test_data
from edge_matcher import EdgeMatcher, ParserEdgeMatching
from solver import Solver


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
        choices=[ opt.value for opt in ParserEdgeMatching ],
        default=[ParserEdgeMatching.ALL],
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

    data = test_data.get() if args.mock else file_parser.get(args.DATA) 
    
    edge_matcher = EdgeMatcher(args.edge_matcher)

    Solver(edge_matcher, data)


if __name__ == "__main__":
    main()
