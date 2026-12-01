#!/usr/bin/env python3

import argparse
import subprocess
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run an Advent of Code solution.")
    parser.add_argument("year", type=int, help="Puzzle year, for example 2024")
    parser.add_argument("day", type=int, choices=range(1, 26), help="Puzzle day")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    day_directory = Path(__file__).parent / str(args.year) / f"day{args.day:02d}"
    candidates = (day_directory / f"day{args.day:02d}.py", day_directory / "main.py")
    solution = next((candidate for candidate in candidates if candidate.is_file()), None)

    if solution is None:
        print(f"No solution found for {args.year}, day {args.day:02d}.", file=sys.stderr)
        return 1

    return subprocess.run(
        [sys.executable, solution.name],
        cwd=day_directory,
        check=False,
    ).returncode


if __name__ == "__main__":
    raise SystemExit(main())

