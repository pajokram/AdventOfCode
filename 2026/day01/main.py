from math import prod

def solve(label, filename):
    appearances = {}
    with open(filename) as file:
        for line in file:
            value = line.strip()
            prev_val = appearances.setdefault(value, 0)
            appearances[value] = prev_val + 1

    sorted_values = sorted(
        appearances.items(), key=lambda item: item[1], reverse=True
    )
    part_1 = prod(int(value) for value, _ in sorted_values[:3])
    part_2 = prod(int(value) for value, _ in sorted_values[-3:])

    print(f"{label}:")
    print("Part 1:", part_1)
    print("Part 2:", part_2)


for label, filename in (("Test", "test.txt"), ("Input", "input.txt")):
    solve(label, filename)
