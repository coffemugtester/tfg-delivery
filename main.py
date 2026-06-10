"""
Main entry point for the backtesting CLI.

Routes commands to appropriate handlers in the commands module.
"""

from commands import (
    build_parser,
    handle_compare_multi_command,
    DEFAULT_ASSETS,
)
from config import parse_date


def main():
    # Build parser and parse arguments
    parser = build_parser()
    args = parser.parse_args()

    # Parse dates
    start = parse_date(args.start)
    end = parse_date(args.end)

    if start >= end:
        raise ValueError("Start date must be earlier than end date.")

    # Route to compare-multi command handler
    if args.command == "compare-multi":
        handle_compare_multi_command(args, None, start, end, DEFAULT_ASSETS)


if __name__ == "__main__":
    main()
