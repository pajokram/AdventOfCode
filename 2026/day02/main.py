waypoints_base = "roygbv"

def next_letter_pos(pos, letter, letter_positions):
    base_length = len(waypoints_base)
    cycle = max(0, pos) // base_length
    candidate = cycle * base_length + letter_positions[letter][0]

    if candidate <= pos:
        candidate += base_length

    return candidate


def solve(label, filename):
    with open(filename) as file:
        program_letters = file.read().strip()

    letter_positions = {
        letter: [
            index
            for index, value in enumerate(waypoints_base)
            if value == letter
        ]
        for letter in set(waypoints_base)
    }

    ## Part 1

    pos = -1

    for program_letter in program_letters:
        pos = next_letter_pos(pos, program_letter, letter_positions)

    ## Part 2

    pos_2 = 0

    for program_letter in sorted(program_letters, reverse=True, key=lambda letter: {"r": 6, "v": 5, "b": 4, "g": 3, "y": 2, "o": 1}[letter]):
        pos_2 = next_letter_pos(pos_2, program_letter, letter_positions)

    print(f"{label}:")
    print("Part 1:", pos)
    print("Part 2:", pos_2)


for label, filename in (("Test", "test.txt"), ("Input", "input.txt")):
    solve(label, filename)
