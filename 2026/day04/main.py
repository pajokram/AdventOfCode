possible_characters = "roygbv"


def find_shortest_instruction(barcode_pattern: str) -> str | None:
    if any(char != '?' and char not in possible_characters for char in barcode_pattern):
        return None

    for length in range(1, len(barcode_pattern) + 1):
        instruction = try_find_instruction_of_length(barcode_pattern, length)
        if instruction is not None:
            return instruction

    return None


def try_find_instruction_of_length(barcode_pattern: str, length: int) -> str | None:
    instruction = ['?'] * length
    for i, char in enumerate(barcode_pattern):
        if char == '?':
            continue

        position = i % length
        # Wurde schon ersetzt und passt bei Wiederholung nicht? -> Zu kurze instruction
        if instruction[position] not in ('?', char):
            return None

        # Fragezeichen ersetzen, sobald notwendig
        instruction[position] = char

    # Jedes verbleibende Fragezeichen kann egal wie ersetzt werden
    return ''.join(instruction).replace('?', possible_characters[0])


def shortest_instruction_length(barcode_pattern: str) -> int:
    instruction = find_shortest_instruction(barcode_pattern)
    if instruction is None:
        raise ValueError(f"Invalid barcode pattern: {barcode_pattern!r}")
    return len(instruction)


def solve(label, filename):
    with open(filename) as file:
        patterns = [line.strip() for line in file]

    part_1 = sum(shortest_instruction_length(pattern) for pattern in patterns)
    part_2 = shortest_instruction_length("".join(patterns))

    print(f"{label}:")
    print("Part 1:", part_1)
    print("Part 2:", part_2)


if __name__ == "__main__":
    for label, filename in (("Test", "test.txt"), ("Input", "input.txt")):
        solve(label, filename)
