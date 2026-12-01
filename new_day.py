#!/usr/bin/env python3

import argparse
import subprocess
import tempfile
from pathlib import Path


MAIN_TEMPLATE = '''def solve(label, filename):
    with open(filename) as file:
        lines = [line.strip() for line in file]

    print(f"{label}:")
    print("Part 1:", 0)
    print("Part 2:", 0)


for label, filename in (("Test", "test.txt"), ("Input", "input.txt")):
    solve(label, filename)
'''


CHROME_SCRIPT = '''on run argv
    set inputUrl to item 1 of argv
    set outputPath to item 2 of argv

    tell application "Google Chrome"
        if not (exists front window) then make new window
        set inputTab to make new tab at end of tabs of front window with properties {URL:inputUrl}

        repeat while loading of inputTab
            delay 0.1
        end repeat

        try
            save inputTab in POSIX file outputPath as "only html"
        on error errorMessage number errorNumber
            close inputTab
            error errorMessage number errorNumber
        end try

        close inputTab
    end tell
end run
'''


def download_input(year, day):
    url = f"https://adventofcode.com/{year}/day/{day}/input"
    with tempfile.TemporaryDirectory() as temporary_directory:
        output_path = Path(temporary_directory) / "input"
        result = subprocess.run(
            ["osascript", "-e", CHROME_SCRIPT, url, str(output_path)],
            capture_output=True,
            check=False,
            text=True,
        )

        if result.returncode != 0:
            error = result.stderr.strip()
            raise SystemExit(f"Could not download input through Chrome: {error}")

        saved_files = [path for path in Path(temporary_directory).iterdir() if path.is_file()]
        if len(saved_files) != 1:
            raise SystemExit("Chrome did not save the puzzle input.")

        content = saved_files[0].read_text()

    invalid_messages = (
        "Please log in",
        "Puzzle inputs differ by user",
        "Please don't repeatedly request",
    )
    stripped_content = content.lstrip().lower()
    if (
        not content
        or any(message in content for message in invalid_messages)
        or stripped_content.startswith(("<!doctype html", "<html"))
    ):
        raise SystemExit("Log in to Advent of Code in Chrome or wait for the puzzle to unlock.")

    return content


def main():
    parser = argparse.ArgumentParser(description="Create a new Advent of Code day.")
    parser.add_argument("year", type=int)
    parser.add_argument("day", type=int, choices=range(1, 26))
    args = parser.parse_args()

    day_directory = Path(__file__).parent / str(args.year) / f"day{args.day:02d}"
    if day_directory.exists():
        raise SystemExit(f"{day_directory} already exists.")

    input_text = download_input(args.year, args.day)

    day_directory.mkdir(parents=True)
    (day_directory / "main.py").write_text(MAIN_TEMPLATE)
    (day_directory / "test.txt").write_text("")
    (day_directory / "input.txt").write_text(input_text)

    print(f"Created {day_directory.relative_to(Path(__file__).parent)}")
    print(f"Downloaded {len(input_text.splitlines())} input lines")


if __name__ == "__main__":
    main()
