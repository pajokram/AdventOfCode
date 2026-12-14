UP = (-1, 0)
DOWN = (1, 0)
LEFT = (0, -1)
RIGHT = (0, 1)

NEIGHBOR_OFFSETS = (UP, DOWN, LEFT, RIGHT)

CONNECTION_OFFSETS = {
    "|": (UP, DOWN),
    "-": (LEFT, RIGHT),
    "F": (DOWN, RIGHT),
    "7": (DOWN, LEFT),
    "L": (UP, RIGHT),
    "J": (UP, LEFT),
}

BASE_PRINT_TIMES = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}

def read_board(lines):
    board = {}
    for row, line in enumerate(lines):
        for column, symbol in enumerate(line):
            if symbol == "#":
                continue
            if symbol == ".":
                board[row, column] = list(CONNECTION_OFFSETS)
            else:
                board[row, column] = [symbol]
    return board


def find_matching_shapes(board, cell):
    row, column = cell
    matching_shapes = board[cell]
    for row_offset, column_offset in NEIGHBOR_OFFSETS:
        offset = (row_offset, column_offset)
        reverse_offset = (-row_offset, -column_offset)
        neighbor_cell = (row + row_offset, column + column_offset)

        # Außerhalb des Bretts und bei einer Wand gibt es keine Verbindung.
        neighbor_can_connect = False
        neighbor_can_leave_gap = neighbor_cell not in board
        for neighbor_shape in board.get(neighbor_cell, []):
            if reverse_offset in CONNECTION_OFFSETS[neighbor_shape]:
                neighbor_can_connect = True
            else:
                neighbor_can_leave_gap = True

        # Benachbarte Felder müssen sich einig sein, ob sie verbunden sind oder nicht
        remaining_shapes = []
        for shape in matching_shapes:
            if offset in CONNECTION_OFFSETS[shape]:
                if neighbor_can_connect:
                    remaining_shapes.append(shape)
            elif neighbor_can_leave_gap:
                remaining_shapes.append(shape)
        matching_shapes = remaining_shapes
    return matching_shapes


def filter_shapes_iteratively(board):
    changed = True
    while changed:
        changed = False
        for cell, cell_shapes in board.items():
            matching_shapes = find_matching_shapes(board, cell)
            if not matching_shapes:
                raise ValueError(f"No shape fits cell {cell}.")
            if matching_shapes != cell_shapes:
                board[cell] = matching_shapes
                changed = True


def required_connections(board):
    connected_neighbors = {}
    for (row, column), cell_shapes in board.items():
        neighbors = []
        for row_offset, column_offset in NEIGHBOR_OFFSETS:
            offset = (row_offset, column_offset)
            all_shapes_connect = True
            for shape in cell_shapes:
                if offset not in CONNECTION_OFFSETS[shape]:
                    all_shapes_connect = False
                    break
            if all_shapes_connect:
                neighbors.append((row + row_offset, column + column_offset))
        connected_neighbors[row, column] = neighbors
    return connected_neighbors


def follow_trace(connected_neighbors, start_cell):
    previous_cell = None
    current_cell = start_cell
    visited_count = 1
    while True:
        next_cell = None
        for neighbor in connected_neighbors[current_cell]:
            if neighbor != previous_cell:
                next_cell = neighbor
                break
        if next_cell is None:
            return current_cell, visited_count
        if next_cell == start_cell:
            return start_cell, visited_count
        previous_cell = current_cell
        current_cell = next_cell
        visited_count += 1


def remove_incomplete_loops(board):
    connected_neighbors = required_connections(board)
    changed = False
    for start_cell, start_neighbors in connected_neighbors.items():
        if len(start_neighbors) != 1:
            continue
        end_cell, visited_count = follow_trace(connected_neighbors, start_cell)

        # Allumfassende Schleife erlauben!
        if visited_count == len(board) or end_cell in start_neighbors:
            continue

        start_row, start_column = start_cell
        end_row, end_column = end_cell
        closing_offset = (end_row - start_row, end_column - start_column)
        if closing_offset not in NEIGHBOR_OFFSETS:
            continue

        # Liegen Start und Ende einer "Spur" nebeneinander,
        # muss die Verbindung unterbunden werden, damit wir keine Schleife kriegen.
        cell_shapes = board[start_cell]
        remaining_shapes = []
        for shape in cell_shapes:
            if closing_offset not in CONNECTION_OFFSETS[shape]:
                remaining_shapes.append(shape)
        if remaining_shapes != cell_shapes:
            board[start_cell] = remaining_shapes
            changed = True
    return changed


def calculate_print_time(board):
    total_time = 0
    for (row, column), cell_shapes in board.items():
        if len(cell_shapes) == 1:
            shape = cell_shapes[0]
            position_factor = 1 + row + 1000 * column
            total_time += BASE_PRINT_TIMES[shape] * position_factor
    return total_time


def complete_single_loop(board):
    while remove_incomplete_loops(board):
        filter_shapes_iteratively(board)

    # Ein beliebiges Feld reicht, um die fertige Schleife zu prüfen.
    start_cell = next(iter(board))
    connected_neighbors = required_connections(board)
    end_cell, visited_count = follow_trace(connected_neighbors, start_cell)
    if end_cell != start_cell or visited_count != len(board):
        raise ValueError("No loop connects all traces.")


def solve_file(label, filename):
    with open(filename) as file:
        board = read_board(file.read().splitlines())

    filter_shapes_iteratively(board)
    print(f"{label}:")
    print("Part 1:", calculate_print_time(board))

    complete_single_loop(board)
    print("Part 2:", calculate_print_time(board))


if __name__ == "__main__":
    for label, filename in (("Test", "test.txt"), ("Input", "input.txt")):
        solve_file(label, filename)
