from math import isqrt

def letter_at(seed: str, index: int) -> str:
    seed_length = len(seed)
    while index >= seed_length:
        # offset zählt ab dem ersten angehängten Zeichen, also direkt nach dem Seed.
        offset = index - seed_length

        # Nach m Blöcken wurden 1 + 2 + ... + m = m * (m + 1) / 2 Zeichen angehängt.
        # Wir suchen das größte m, für das diese m Blöcke vor dem Zeichen liegen.
        #
        # Der gesuchte Block ist deshalb Schritt m + 1.
        #
        #   m * (m + 1) / 2 <= offset
        #   => (2m + 1)^2 <= 8*offset + 1
        #   => 2*m + 1 <= sqrt(8*offset + 1)
        #   => m <= (sqrt(8*offset + 1) - 1) // 2
        #   => step = m+1 = (sqrt(8*offset + 1) + 1) // 2
        step = (1 + isqrt(8 * offset + 1)) // 2

        # Die ersten n - 1 Blöcke bestimmen den Blockanfang relativ zum Ende des Seeds.
        block_start = step * (step - 1) // 2
        index_in_block = offset - block_start

        # Schritt n kopiert die Indizes n - 1 bis 2 * n - 2 rückwärts.
        # Für k = index_in_block gilt daher S[i] = S[2 * n - 2 - k].
        index = 2 * step - 2 - index_in_block

    return seed[index]


def read_password(seed: str, start_index: int, length: int) -> str:
    return "".join(letter_at(seed, index) for index in range(start_index, start_index + length))


def solve(label, filename):
    with open(filename) as file:
        seed, start_text, length_text = [line.split(": ", 1)[1] for line in file.read().splitlines()]

    start_index = int(start_text) - 1
    length = int(length_text)
    start_offset = 100_000_000_000_000

    print(f"{label}:")
    print("Part 1:", read_password(seed, start_index, length))
    print("Part 2:", read_password(seed, start_index + start_offset, length))


if __name__ == "__main__":
    for label, filename in (("Test", "test.txt"), ("Input", "input.txt")):
        solve(label, filename)
