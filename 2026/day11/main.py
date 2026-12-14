TARGET = 2026
INFINITY = float("inf")


def parse_instruction(line):
    calculation, _, condition = line.partition(" if ")
    _, _, left, operator, right = calculation.split()
    if operator == "+":
        amount = int(right)
    else:
        amount = int(left)

    # Ohne Bedingung gilt die Anweisung für jede Zahl.
    first_allowed = -INFINITY
    last_allowed = INFINITY
    if condition:
        _, comparison, limit = condition.split()
        if comparison == "<":
            last_allowed = int(limit) - 1
        else:
            first_allowed = int(limit) + 1
    return operator, amount, first_allowed, last_allowed


def part1(instructions):
    value = TARGET
    for operator, amount, first_allowed, last_allowed in instructions:
        if value < first_allowed or value > last_allowed:
            continue
        if operator == "+":
            value += amount
        else:
            value = amount - value
    return value


def undo_instruction(instruction, first, last):
    operator, amount, first_allowed, last_allowed = instruction
    previous_ranges = []
    # Außerhalb der Bedingung bleibt der Wert gleich.
    if first < first_allowed:
        previous_ranges.append((first, min(last, first_allowed - 1)))
    if last > last_allowed:
        previous_ranges.append((max(first, last_allowed + 1), last))

    # Wenn die Anweisung ausgeführt wird, müssen wir die Grenzen auch zurück rechnen, also die Operatoren "drehen"
    if operator == "+":
        first_before = first - amount
        last_before = last - amount
    else:
        # Bei a - x wird aus dem größten Ergebnis der kleinste Startwert.
        first_before = amount - last
        last_before = amount - first

    # Nur Startwerte, die die Bedingung erfüllen, gehören in diesen Bereich.
    first_before = max(first_before, first_allowed)
    last_before = min(last_before, last_allowed)
    if first_before <= last_before:
        previous_ranges.append((first_before, last_before))

    return previous_ranges


def merge_ranges(ranges):
    merged = []
    for first, last in sorted(ranges):
        if merged:
            previous_first, previous_last = merged[-1]
            if first <= previous_last + 1:
                merged[-1] = (previous_first, max(previous_last, last))
                continue
        merged.append((first, last))
    return merged


def part2(instructions):
    # Reversing the instructions while keeping the conditions
    # lead to a list intervals (with a split whenever a condition has its limits)
    ranges = [(TARGET, TARGET)]
    for instruction in reversed(instructions):
        previous_ranges = []
        for first, last in ranges:
            previous_ranges.extend(undo_instruction(instruction, first, last))
        ranges = merge_ranges(previous_ranges)

    count = 0
    for first, last in ranges:
        count += last - first + 1
    return count


def solve(label, filename):
    instructions = []
    with open(filename) as file:
        for line in file:
            if line.strip():
                instructions.append(parse_instruction(line))

    print(f"{label}:")
    print("Part 1:", part1(instructions))
    print("Part 2:", part2(instructions))


if __name__ == "__main__":
    solve("Test", "test.txt")
    solve("Input", "input.txt")
