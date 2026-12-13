def do_operation(operation: str, val: int) -> int:
    if operation == "bksp":
        return val // 10
    if operation == "oct":
        return int(format(val, "o"))
    if "->" in operation:
        source, target = operation.split("->")
        return int(str(val).replace(source, target))
    if operation.startswith("*"):
        return val * int(operation[1:])
    if operation.startswith("/"):
        return val // int(operation[1:])
    return val * 10 + int(operation)


def find_reachable_numbers(operations: list[str]) -> set[int]:
    seen = {0}
    pending = [0]

    while pending:
        value = pending.pop()
        for operation in operations:
            next_value = do_operation(operation, value)
            if 0 <= next_value <= 9999 and next_value not in seen:
                seen.add(next_value)
                pending.append(next_value)

    return seen


def solve(label, filename):
    with open(filename) as file:
        operations = [op[1:-1] for op in file.readline().split()]

    possible_numbers = {0}
    for _ in range(3):
        possible_numbers = possible_numbers.union(
            {do_operation(op, val) for val in possible_numbers for op in operations})

    print(f"{label}:")
    print("Part 1:", sum(possible_numbers))
    print("Part 2:", sum(find_reachable_numbers(operations)))


if __name__ == "__main__":
    for label, filename in (("Test", "test.txt"), ("Input", "input.txt")):
        solve(label, filename)
