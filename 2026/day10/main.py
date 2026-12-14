NEIGHBOR_OFFSETS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def read_robot_regions(lines):
    walkable_fields = set()
    robot_positions = []
    shelters = []
    for row, line in enumerate(lines):
        for column, symbol in enumerate(line):
            if symbol == "#":
                continue

            position = (row, column)
            walkable_fields.add(position)
            if symbol == "@":
                robot_positions.append(position)
            elif symbol == "S":
                shelters.append(position)
    return walkable_fields, robot_positions, shelters


def move(position, offset, walkable_fields):
    row, column = position
    row_offset, column_offset = offset
    next_position = (row + row_offset, column + column_offset)
    if next_position in walkable_fields:
        return next_position
    return position


def smallest_field_distances_from_shelters(walkable_fields, shelters):
    distances = {}

    for shelter in shelters:
        distances[shelter] = 0

    current_fields = shelters
    while current_fields:
        next_fields = []
        for position in current_fields:
            for offset in NEIGHBOR_OFFSETS:
                neighbor = move(position, offset, walkable_fields)
                if neighbor not in distances:
                    distances[neighbor] = distances[position] + 1
                    next_fields.append(neighbor)
        current_fields = next_fields
    return distances


def find_longest_individual_path(robot_positions, distances):
    longest_path = 0
    for position in robot_positions:
        longest_path = max(longest_path, distances[position])
    return longest_path


def fewest_shared_moves(walkable_fields, robot_positions, distances):
    start_positions = tuple(robot_positions)

    # Weniger Befehle als der längste Einzelweg können niemals reichen.
    move_limit = find_longest_individual_path(start_positions, distances)

    while move_limit is not None:
        steps, next_limit = find_shortest_mutual_path(
            walkable_fields, start_positions, distances, move_limit
        )
        if steps is not None:
            return steps
        move_limit = next_limit

    raise ValueError("The robots cannot reach their shelters together.")


def find_shortest_mutual_path(walkable_fields, start_positions, distances, move_limit):
    current_constellation = [start_positions]
    visited_constellations = {start_positions}
    steps = 0
    next_limit = None

    while current_constellation:
        next_groups = []
        for positions in current_constellation:
            if all(distances[position] == 0 for position in positions):
                return steps, None

            for offset in NEIGHBOR_OFFSETS:
                next_positions = []
                for position in positions:
                    next_positions.append(move(position, offset, walkable_fields))
                next_group = tuple(next_positions)
                if next_group in visited_constellations:
                    continue
                visited_constellations.add(next_group)

                min_remaining_steps = find_longest_individual_path(next_group, distances)
                minimum_total_steps = steps + 1 + min_remaining_steps
                if minimum_total_steps <= move_limit:
                    next_groups.append(next_group)
                elif next_limit is None or minimum_total_steps < next_limit:
                    next_limit = minimum_total_steps

        current_constellation = next_groups
        steps += 1

    return None, next_limit


def solve(label, filename):
    with open(filename) as file:
        regions = file.read().strip().split("\n\n")

    part1 = 1
    part2 = 1

    for region in regions:
        walkable_fields, robot_positions, shelters = read_robot_regions(region.splitlines())
        distances = smallest_field_distances_from_shelters(walkable_fields, shelters)

        # Jeder Roboter allein
        individual_steps = 0
        for position in robot_positions:
            individual_steps += distances[position]

        part1 *= individual_steps

        # Alle Roboter gleichzeitig
        part2 *= fewest_shared_moves(walkable_fields, robot_positions, distances)

    print(f"{label}:")
    print("Part 1:", part1)
    print("Part 2:", part2)


if __name__ == "__main__":
    solve("Test", "test.txt")
    solve("Input", "input.txt")
