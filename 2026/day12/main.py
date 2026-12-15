UP = (-1, 0)
DOWN = (1, 0)
LEFT = (0, -1)
RIGHT = (0, 1)
NEIGHBOR_OFFSETS = (UP, DOWN, LEFT, RIGHT)

def read_rooms(filename):
    layouts = {}
    floors = {}
    with open(filename) as file:
        blocks = []
        for block in file.read().split("\n\n"):
            block = block.strip()
            if block:
                blocks.append(block)

    for index in range(0, len(blocks), 3):
        header, layout, floor = blocks[index:index + 3]
        name = header.split('"')[1]
        layouts[name] = layout.splitlines()
        floors[name] = floor.splitlines()
    return layouts, floors


def dijkstra_distances(paths, start):
    distances = {start: 0}
    pending = {start: 0}
    while pending:
        position = min(pending, key=pending.get)
        distance = pending.pop(position)
        for neighbor, steps in paths[position]:
            new_distance = distance + steps
            if neighbor not in distances or new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                pending[neighbor] = new_distance
    return distances


def connect_neighbors(paths):
    for row, column in paths:
        for row_offset, column_offset in NEIGHBOR_OFFSETS:
            neighbor = (row + row_offset, column + column_offset)
            if neighbor in paths:
                paths[row, column].append((neighbor, 1))


def boundary_paths(paths, size):
    last = size - 1
    openings = []
    for row, column in paths:
        if row in (0, last) or column in (0, last):
            openings.append((row, column))

    # Für die nächste Ebene zählen nur Wege von einer Randöffnung zur anderen.
    routes = {}
    for opening in openings:
        distances = dijkstra_distances(paths, opening)
        exits = []
        for other_opening in openings:
            if other_opening != opening and other_opening in distances:
                exits.append((other_opening, distances[other_opening]))

        # Eine einzene Randöffnung ohne weiteren Ausgang ist eine Sackgasse.
        # Ecken müssen erhalten bleiben, weil sie zwei Nachbarräume verbinden können.
        row, column = opening
        is_corner = row in (0, last) and column in (0, last)
        if exits or is_corner:
            routes[opening] = exits
    return routes


def base_room_paths(floor):
    paths = {}
    for row, line in enumerate(floor):
        for column, tile in enumerate(line):
            if tile == ".":
                paths[row, column] = []

    connect_neighbors(paths)
    return boundary_paths(paths, len(floor))


def combine_rooms(layout, room_size, subroom_paths):
    combined_paths = {}
    for row, line in enumerate(layout):
        for column, room_name in enumerate(line):
            top = row * room_size
            left = column * room_size
            room_paths = subroom_paths[room_name]
            # Übersetze die Koordinaten des Unterraums in die des größeren Raums.
            for (entry_row, entry_column), exits in room_paths.items():
                entry = (top + entry_row, left + entry_column)
                combined_paths[entry] = []
                for (exit_row, exit_column), steps in exits:
                    exit_position = (top + exit_row, left + exit_column)
                    combined_paths[entry].append((exit_position, steps))

    connect_neighbors(combined_paths)
    return combined_paths


def fewest_workshop_steps(layouts, floors, expansions):
    base_size = len(floors["T"])
    rooms_per_side = len(layouts["T"])
    door_cache = {}

    def door_distances(room_name, level):
        # Wie weit ist es in diesem Raum auf dieser Ebene von Tür A zu Tür B?
        cache_key = (room_name, level)
        if cache_key in door_cache:
            return door_cache[cache_key]

        if level == 0:
            distances = base_room_paths(floors[room_name])
        else:
            layout = layouts[room_name]
            subroom_paths = {}
            for line in layout:
                for subroom_name in line:
                    if subroom_name not in subroom_paths:
                        subroom_paths[subroom_name] = door_distances(subroom_name, level - 1)

            subroom_size = base_size * rooms_per_side ** (level - 1)
            paths = combine_rooms(layout, subroom_size, subroom_paths)
            distances = boundary_paths(paths, subroom_size * rooms_per_side)

        door_cache[cache_key] = distances
        return distances

    # Raum T besteht auch ohne weitere Expansion schon aus Unterräumen.
    workshop_level = expansions + 1
    last_column = base_size * rooms_per_side ** workshop_level - 1
    workshop_paths = door_distances("T", workshop_level)
    exit_distances = []
    for (_, column), exits in workshop_paths.items():
        if column != 0:
            continue
        if last_column == 0:
            return 0
        for (_, exit_column), distance in exits:
            if exit_column == last_column:
                exit_distances.append(distance)
    if not exit_distances:
        raise ValueError("No path from the left edge to the right edge.")
    return min(exit_distances)

def solve_file(label, filename):
    layouts, floors = read_rooms(filename)
    print(f"{label}:")

    print("Part 1:", fewest_workshop_steps(layouts, floors, expansions=8))


if __name__ == "__main__":
    solve_file("Test", "test.txt")
    solve_file("Input", "input.txt")
