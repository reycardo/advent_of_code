from advent_of_code.utils.tools import get_txt_files, read_input, timing_decorator
from advent_of_code.utils.colors import magenta_color, reset_color
import re

files = get_txt_files(__file__)
#########
# Start #
#########

class FancyMicrowave:    
    button_pattern = re.compile(r"\[(?:(\d+)|([*/])(\d+)|(\d+)->(\d+)|(oct|bksp))\]")

    def __init__(self, buttons):
        self.display = 0
        self.buttons = {b: self.compile_button(b) for b in buttons}

    @classmethod
    def compile_button(cls, button):
        match = cls.button_pattern.fullmatch(button)
        if not match:
            raise ValueError(f"Unknown button: {button}")
        digits, op, operand, old, new, name = match.groups()
        if digits:
            return lambda d: int(f"{d}{digits}")
        if op == "*":
            return lambda d: d * int(operand)
        if op == "/":
            return lambda d: d // int(operand)
        if old:
            return lambda d: int(str(d).replace(old, new))
        if name == "oct":
            return lambda d: int(oct(d)[2:])
        return lambda d: d // 10  # bksp

    def press(self, button):
        self.display = self.buttons[button](self.display)
        return self.display


class Puzzle:
    def __init__(self, text_input):
        self.input = text_input
        self.parsed_input = self.input[0].split()

    def solve_part1(self):
        return sum(self.explore(max_presses=3))

    def solve_part2(self):
        return sum(self.explore(max_digits=4))

    def explore(self, max_presses=None, max_digits=None):
        """BFS from the start display; maps each reached display to the shortest button sequence."""
        FM = FancyMicrowave(self.parsed_input)
        paths = {FM.display: []}
        frontier = [FM.display]
        presses = 0
        while frontier and (max_presses is None or presses < max_presses):
            presses += 1
            next_frontier = []
            for n in frontier:
                for button, f in FM.buttons.items():
                    new = f(n)
                    if new in paths or (max_digits and len(str(new)) > max_digits):
                        continue
                    paths[new] = paths[n] + [button]
                    next_frontier.append(new)
            frontier = next_frontier
        return paths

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
    assert main(raw=files["test"], part=1) == 4268
    assert main(raw=files["test"], part=2) == 35332647
    
    # solutions
    print("\nRunning Solutions:")
    assert main(raw=files["input"], part=1) == 26904
    assert main(raw=files["input"], part=2) == 43594368 


def solve():
    print("\nSolving:")
    answer1 = main(raw=files["input"], part=1)
    print(f"Answer part1: {magenta_color}{answer1}{reset_color}")
    answer2 = main(raw=files["input"], part=2)
    print(f"Answer part2: {magenta_color}{answer2}{reset_color}")


if __name__ == "__main__":
    run_tests()
    solve()
