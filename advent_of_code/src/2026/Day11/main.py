from advent_of_code.utils.tools import get_txt_files, read_input, timing_decorator
from advent_of_code.utils.colors import magenta_color, reset_color


files = get_txt_files(__file__)
#########
# Start #
#########

INF = float("inf")


def intersect(low, high, other_low, other_high):
    return max(low, other_low), min(high, other_high)


def merge(ranges):
    merged = []
    for low, high in sorted(r for r in ranges if r[0] <= r[1]):
        if merged and low <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], high))
        else:
            merged.append((low, high))
    return merged


class Instruction:
    def __init__(self, text):
        self.text = text
        self.parse(text)
        self.func = self.build_lambda()

    def parse(self, text):
        expression, _, condition = text.removeprefix("acc = ").partition(" if acc ")
        tokens = expression.split()
        self.is_add = tokens[0] == "acc"
        self.x = int(tokens[2]) if self.is_add else int(tokens[0])
        if condition:
            self.operation, value = condition.split()
            self.y = int(value)
        else:
            self.operation, self.y = None, None

    def build_lambda(self):
        x, y = self.x, self.y
        operation = (lambda acc: acc + x) if self.is_add else (lambda acc: x - acc)
        if self.operation == "<":
            return lambda acc: operation(acc) if acc < y else acc
        if self.operation == ">":
            return lambda acc: operation(acc) if acc > y else acc
        return operation

    def __call__(self, acc):
        return self.func(acc)

    def splits(self):
        """Ranges of acc where the condition is true / false."""
        if self.operation is None:
            return (-INF, INF), None
        if self.operation == "<":
            return (-INF, self.y - 1), (self.y, INF)
        return (self.y + 1, INF), (-INF, self.y)

    def invert(self, low, high):
        """Range of acc values that the operation maps into [low, high]."""
        if self.is_add:
            return low - self.x, high - self.x
        return self.x - high, self.x - low

    def solve_ranged(self, ranges):
        """Given the ranges of acc after this instruction, return the ranges before it."""
        true_split, false_split = self.splits()
        result = []
        for low, high in ranges:
            # condition true: acc was transformed into [low, high]
            result.append(intersect(*self.invert(low, high), *true_split))
            # condition false: acc passed through unchanged
            if false_split:
                result.append(intersect(low, high, *false_split))
        return merge(result)



class Puzzle:
    def __init__(self, text_input):
        self.input = text_input
        self.acc = 2026
        self.instructions = self.parse_input()

    def parse_input(self):
        return [Instruction(command) for command in self.input if command]

    def solve_part1(self):
        acc = self.acc
        for instruction in self.instructions:
            acc = instruction(acc)
        return acc

    def solve_part2(self):
        ranges = [(self.acc, self.acc)]
        for instruction in reversed(self.instructions):
            ranges = instruction.solve_ranged(ranges)
        return sum(high - low + 1 for low, high in ranges)

    def solve(self, part):
        if part == 1:            
            return self.solve_part1()
        if part == 2:
            return self.solve_part2()

@timing_decorator
def main(raw, part):
    text_input = read_input(raw)
    input_parsed = [i if i else "" for i in text_input]
    puzzle = Puzzle(input_parsed)
    return puzzle.solve(part)


def run_tests():
    print("\nRunning Tests:")    
    assert main(raw=files["test"], part=1) == 3545
    assert main(raw=files["test"], part=2) == 40
    
    print("\nRunning Solutions:")
    assert main(raw=files["input"], part=1) == 35083925
    assert main(raw=files["input"], part=2) == 133742684096692

def solve():
    print("\nSolving:")
    answer1 = main(raw=files["input"], part=1)
    print(f"Answer part1: {magenta_color}{answer1}{reset_color}")
    answer2 = main(raw=files["input"], part=2)
    print(f"Answer part2: {magenta_color}{answer2}{reset_color}")


if __name__ == "__main__":
    run_tests()
    solve()
