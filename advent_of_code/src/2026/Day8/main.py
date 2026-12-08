from math import isqrt

from advent_of_code.utils.tools import get_txt_files, read_input, timing_decorator
from advent_of_code.utils.colors import magenta_color, reset_color

files = get_txt_files(__file__)
#########
# Start #
#########


class Puzzle:
    def __init__(self, text_input):
        self.input = text_input
        self.seed = self.input[0].split()[-1]
        self.pw_start = int(self.input[1].split()[-1])
        self.pw_length = int(self.input[2].split()[-1])


    def extend(self):
        target = self.pw_start + self.pw_length
        password = list(self.seed)
        i = 0

        while len(password) < target:
            password.extend(reversed(password[i:2 * i + 1]))
            i += 1

        return "".join(password)

    def solve_part1(self):
        password = self.extend()
        answer = password[self.pw_start - 1:self.pw_start-1+self.pw_length]
        return answer

    def char_at(self, pos):
        """Character at 0-indexed pos. Iteration n appends a block of n + 1 chars
        starting at len(seed) + n(n+1)/2; offset k in it copies position 2n - k."""
        seed_len = len(self.seed)
        while pos >= seed_len:
            r = pos - seed_len
            n = (isqrt(8 * r + 1) - 1) // 2
            pos = 2 * n - (r - n * (n + 1) // 2)
        return self.seed[pos]

    def solve_part2(self):
        start = self.pw_start + 100000000000000 - 1
        return "".join(self.char_at(p) for p in range(start, start + self.pw_length))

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
    assert main(raw=files["test"], part=1) == "dceacbed"
    assert main(raw=files["test"], part=2) == "edebcaac"
    
    # # solutions
    print("\nRunning Solutions:")
    assert main(raw=files["input"], part=1) == "ngtrwmtgjwmkktrw"
    assert main(raw=files["input"], part=2) == "ggmkngjwrtkngjmw"


def solve():
    print("\nSolving:")
    answer1 = main(raw=files["input"], part=1)
    print(f"Answer part1: {magenta_color}{answer1}{reset_color}")
    answer2 = main(raw=files["input"], part=2)
    print(f"Answer part2: {magenta_color}{answer2}{reset_color}")


if __name__ == "__main__":
    run_tests()
    solve()
