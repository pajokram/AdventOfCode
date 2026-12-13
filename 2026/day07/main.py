import re

import numpy as np

Point = tuple[int, int]
Equation = tuple[list[tuple[str, int]], Point]

POSITION_PATTERN = re.compile(
    r"(?P<node>\w+) is at (?P<x>[+-]?\d+),(?P<y>[+-]?\d+)"
)
OFFSET_PATTERN = re.compile(
    r"(?P<node>\w+) is (?P<dx>[+-]\d+),(?P<dy>[+-]\d+) from (?P<neighbor>\w+)"
)
BETWEEN_PATTERN = re.compile(
    r"(?P<node>\w+) is between (?P<neighbor1>\w+) and (?P<neighbor2>\w+)"
)


def parse_equations(lines: list[str]) -> list[Equation]:
    equations = []
    for line_number, line in enumerate(lines, start=1):
        line = line.strip()
        if match := POSITION_PATTERN.fullmatch(line):
            terms = [(match["node"], 1)]
            point = (int(match["x"]), int(match["y"]))
        elif match := OFFSET_PATTERN.fullmatch(line):
            terms = [(match["node"], 1), (match["neighbor"], -1)]
            point = (int(match["dx"]), int(match["dy"]))
        elif match := BETWEEN_PATTERN.fullmatch(line):
            terms = [(match["node"], 2), (match["neighbor1"], -1), (match["neighbor2"], -1)]
            point = (0, 0)
        else:
            raise ValueError(f"Invalid position rule on line {line_number}: {line!r}")
        equations.append((terms, point))
    return equations


def solve_positions(equations: list[Equation], targets: tuple[str, ...]) -> dict[str, Point]:
    nodes = sorted({node for terms, _ in equations for node, _ in terms})
    columns = {node: index for index, node in enumerate(nodes)}
    if not any(target in columns for target in targets):
        return {}

    # Jede Regel ist eine Zeile, jeder Ort eine Spalte. Rechts stehen x und y.
    matrix = np.zeros((len(equations), len(nodes)))
    for row, (terms, _) in enumerate(equations):
        for node, coefficient in terms:
            matrix[row, columns[node]] += coefficient
    constants = np.array([point for _, point in equations])

    solution = np.linalg.lstsq(matrix, constants, rcond=None)[0]
    if not np.allclose(matrix @ solution, constants, rtol=0, atol=1e-7):
        return {}

    positions = {}
    for target in targets:
        if target not in columns:
            continue
        point = solution[columns[target]]
        rounded = np.rint(point)
        if not np.allclose(point, rounded, rtol=0, atol=1e-7):
            raise ValueError(f"{target} does not have integer coordinates.")
        positions[target] = (int(rounded[0]), int(rounded[1]))
    return positions


def solve(label, filename):
    with open(filename) as file:
        equations = parse_equations(file.read().splitlines())
    positions = solve_positions(equations, ("SHOVEL", "X"))

    x_shovel, y_shovel = positions["SHOVEL"]
    x_x, y_x = positions.get("X", ("NONE", "NONE"))
    print(f"{label}:")
    print("Part 1:", f"{x_shovel},{y_shovel}")
    print("Part 2:", f"{x_x},{y_x}")


if __name__ == "__main__":
    for label, filename in (("Test", "test.txt"), ("Input", "input.txt")):
        solve(label, filename)
