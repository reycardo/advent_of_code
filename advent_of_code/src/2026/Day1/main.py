from advent_of_code.utils.tools import get_txt_files, read_input, timing_decorator
from advent_of_code.utils.colors import magenta_color, reset_color
from collections import Counter
from math import prod

files = get_txt_files(__file__)
#########
# Start #
#########


class Puzzle:
    def __init__(self, text_input):
        self.input = text_input
        self.parsed_input = [int(i) for i in text_input if i]
        self.count_dict = Counter(self.parsed_input)

    def get_top_n_numbers(self, n, reverse=False):
        """Get top n most common (or least common if reverse=True) numbers"""
        all_sorted = self.count_dict.most_common()
        sorted_items = reversed(all_sorted[-n:]) if reverse else all_sorted[:n]
        return [number for number, count in sorted_items]

    def solve_part1(self):
        # Get 3 most common numbers and multiply them
        most_common = self.get_top_n_numbers(3, reverse=False)
        return prod(most_common)

    def solve_part2(self):
        # Get 3 least common numbers and multiply them
        least_common = self.get_top_n_numbers(3, reverse=True)
        return prod(least_common)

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
    assert main(raw=files["test"], part=1) == 186276
    assert main(raw=files["test"], part=2) == 193050

    # solutions
    print("\nRunning Solutions:")
    assert main(raw=files["input"], part=1) == 239018234
    assert main(raw=files["input"], part=2) == 136246968


def solve():
    print("\nSolving:")
    answer1 = main(raw=files["input"], part=1)
    print(f"Answer part1: {magenta_color}{answer1}{reset_color}")
    answer2 = main(raw=files["input"], part=2)
    print(f"Answer part2: {magenta_color}{answer2}{reset_color}")


if __name__ == "__main__":
    run_tests()
    solve()
