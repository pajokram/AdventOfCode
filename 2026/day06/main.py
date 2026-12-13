from dataclasses import dataclass, replace
from itertools import product
from math import isqrt

Point = tuple[int, int]


@dataclass(frozen=True)
class Transform:
    swap_axes: bool
    x_sign: int
    y_sign: int
    offset: Point = (0, 0)


def build_connection_map(lines: list[str]) -> dict[int, set[int]]:
    connection_map: dict[int, set[int]] = {}

    for line in lines:
        if not line.strip():
            continue

        node_text, neighbors_text = line.split("-", 1)
        node = int(node_text)
        neighbors = connection_map.setdefault(node, set())
        if not neighbors_text.strip():
            continue

        for neighbor in map(int, neighbors_text.split(",")):
            neighbors.add(neighbor)
            connection_map.setdefault(neighbor, set()).add(node)

    return connection_map


def follow_border(connections: dict[int, set[int]], corner: int, neighbor: int) -> list[int]:
    border = [corner, neighbor]
    while len(connections[border[-1]]) != 2:
        candidates = connections[border[-1]] - {border[-2]}
        (next_node,) = (node for node in candidates if len(connections[node]) < 4)
        border.append(next_node)
    return border


def build_position_map(connections: dict[int, set[int]]) -> dict[int, Point]:
    # Ecken haben nur 2 Nachbarn, nimm die erste
    corner = next(node for node, neighbors in connections.items() if len(neighbors) == 2)
    x_neighbor, y_neighbor = sorted(connections[corner])
    # Erste Ecke an (0,0) setzen, dann die Kanten nehmen (-> 3 Nachbarn)
    top = follow_border(connections, corner, x_neighbor)
    left = follow_border(connections, corner, y_neighbor)
    grid = {(x, 0): node for x, node in enumerate(top)}
    grid.update({(0, y): node for y, node in enumerate(left)})

    # Von den Kanten aus den Rest anhand der Nachbarn auffüllen
    for y in range(1, len(left)):
        for x in range(1, len(top)):
            above = grid[x, y - 1]
            left_of_cell = grid[x - 1, y]
            shared_neighbors = connections[above] & connections[left_of_cell]
            # Es gibt immer zwei Nachbarn, die sich beide teilen. Den gesuchten und den diagonal links oben.
            (grid[x, y],) = shared_neighbors - {grid[x - 1, y - 1]}

    return {node: position for position, node in grid.items()}


def transform_position(point: Point, transform: Transform) -> Point:
    dx, dy = transform.offset
    x, y = point
    if transform.swap_axes:
        x, y = y, x
    return transform.x_sign * x + dx, transform.y_sign * y + dy


def find_transform(current: dict[int, Point], desired: dict[int, Point]) -> Transform:
    for swap_axes, x_sign, y_sign in product((False, True), (1, -1), (1, -1)):
        orientation = Transform(swap_axes=swap_axes, x_sign=x_sign, y_sign=y_sign)
        offsets = set()
        for node, (fixed_x, fixed_y) in desired.items():
            x, y = transform_position(current[node], orientation)
            offsets.add((fixed_x - x, fixed_y - y))

        if len(offsets) == 1:
            return replace(orientation, offset=offsets.pop())
    raise ValueError("No valid transformation found.")


def solve(label, filename, fixed_positions, target_node):
    with open(filename) as file:
        connection_map = build_connection_map(file.read().splitlines())
    position_map = build_position_map(connection_map)
    position_to_node = {position: node for node, position in position_map.items()}
    center = (isqrt(len(position_map)) - 1) // 2

    current_positions = {node: position_map[node] for node in fixed_positions}
    transform = find_transform(current_positions, fixed_positions)
    aligned_positions = {node: transform_position(point, transform) for node, point in position_map.items()}
    target_x, target_y = aligned_positions[target_node]

    print(f"{label}:")
    print("Part 1:", position_to_node[(center, center)])
    print("Part 2:", f"{target_x},{target_y}")


if __name__ == "__main__":
    solve("Test", "test.txt", {1: (11, 20), 2: (10, 22), 3: (12, 20)}, target_node=7)
    solve("Input", "input.txt", {1: (47, 30), 2: (29, 59), 3: (56, 35)}, target_node=2026)
