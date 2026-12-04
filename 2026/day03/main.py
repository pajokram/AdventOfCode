def solve(label, filename):
    with open(filename) as file:
        field = [line.strip() for line in file]

    height = len(field)
    width = len(field[0])

    squares = 0

    for y in range(height):
        for x in range(width):
            for length in range(1, min(width - x, height - y)):
                if (field[y][x] == "#"
                        and field[y + length][x] == "#"
                        and field[y + length][x + length] == "#"
                        and field[y][x + length] == "#"):
                    squares += 1

    rotated_squares = 0

    for y in range(height):
        for x in range(width):
            if field[y][x] != "#":
                continue

            max_diff_x = min(width - 1 - x, height - 1 - y)
            for diff_x in range(1, max_diff_x + 1):
                max_diff_y = min(x, height - 1 - y - diff_x)
                for diff_y in range(max_diff_y + 1):
                    if diff_x == 0 and diff_y == 0:
                        continue

                    points = (
                        (x, y),
                        (x + diff_x, y + diff_y),
                        (x - diff_y, y + diff_x),
                        (x + diff_x - diff_y, y + diff_x + diff_y),
                    )

                    if all(
                        0 <= point_x < width
                        and 0 <= point_y < height
                        and field[point_y][point_x] == "#"
                        for point_x, point_y in points
                    ):
                        rotated_squares += 1

    print(f"{label}:")
    print("Part 1:", squares)
    print("Part 2:", rotated_squares)


for label, filename in (("Test", "test.txt"), ("Input", "input.txt")):
    solve(label, filename)
