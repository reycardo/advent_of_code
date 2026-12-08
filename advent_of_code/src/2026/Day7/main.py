from advent_of_code.utils.tools import get_txt_files, read_input, timing_decorator
from advent_of_code.utils.colors import magenta_color, reset_color
import re
import numpy as np
from collections import defaultdict

files = get_txt_files(__file__)
#########
# Start #
#########


class Puzzle:
    def __init__(self, text_input):
        self.input = text_input
        self.rules = defaultdict(list)
        for parsed in filter(None, map(self.parse_line, text_input)):
            self.add_rule(*parsed)

    ABS = re.compile(r"(\w+) is at (-?\d+),(-?\d+)")
    OFF = re.compile(r"(\w+) is ([+-]?\d+),([+-]?\d+) from (\w+)")
    MID = re.compile(r"(\w+) is between (\w+) and (\w+)")

    @classmethod
    def parse_line(cls, line):
        """Return (name, rule) or None for blank/unknown lines."""
        if m := cls.ABS.fullmatch(line):
            return m[1], ("abs", (int(m[2]), int(m[3])))
        if m := cls.OFF.fullmatch(line):
            return m[1], ("off", m[4], (int(m[2]), int(m[3])))
        if m := cls.MID.fullmatch(line):
            return m[1], ("mid", m[2], m[3])

    def add_rule(self, name, rule):
        """Store the rule under name, plus the inverse rule for each name it references."""
        self.rules[name].append(rule)
        if rule[0] == "off":
            _, src, (dx, dy) = rule
            self.rules[src].append(("off", name, (-dx, -dy)))
        elif rule[0] == "mid":
            _, p, q = rule
            self.rules[p].append(("reflect", name, q))
            self.rules[q].append(("reflect", name, p))

    def resolve(self, start):
        """Forward-chain: apply any rule whose inputs are known until nothing changes."""
        if not hasattr(self, "known"):
            self.known = {}
            changed = True
            while changed:
                changed = False
                for name, rules in self.rules.items():
                    if name in self.known:
                        continue
                    for r in rules:
                        value = self.apply(r, self.known.get)
                        if value is not None:
                            self.known[name] = value
                            changed = True
                            break
        return self.known.get(start)

    @staticmethod
    def apply(rule, get):
        kind = rule[0]
        if kind == "abs":
            return rule[1]
        if kind == "off":
            p = get(rule[1])
            return p and (p[0] + rule[2][0], p[1] + rule[2][1])
        p, q = get(rule[1]), get(rule[2])
        if p is None or q is None:
            return None
        if kind == "mid":
            return ((p[0] + q[0]) // 2, (p[1] + q[1]) // 2)
        # reflect: name is the midpoint of (me, q) -> me = 2 * mid - q
        return (2 * p[0] - q[0], 2 * p[1] - q[1])


    def solve_part1(self):        
        x, y = self.resolve("SHOVEL")
        return f"{x},{y}"


    def solve_part2(self):
        x, y = self.solve_linear("X")
        return f"{x},{y}"

    def solve_linear(self, target):
        """Treat every instruction as a linear equation A @ points = B and solve it."""
        parsed = [p for p in map(self.parse_line, self.input) if p]
        names = {n: i for i, n in enumerate({n for p in parsed for n in self.names_in(p)})}
        A = np.zeros((len(parsed), len(names)))
        B = np.zeros((len(parsed), 2))
        for row, (name, rule) in enumerate(parsed):
            if rule[0] == "abs":
                A[row, names[name]] = 1
                B[row] = rule[1]
            elif rule[0] == "off":
                A[row, names[name]] += 1
                A[row, names[rule[1]]] -= 1
                B[row] = rule[2]
            else:
                A[row, names[name]] += 2
                A[row, names[rule[1]]] -= 1
                A[row, names[rule[2]]] -= 1
        points, _, rank, _ = np.linalg.lstsq(A, B, rcond=None)
        # the target is determined only if no null-space direction moves it
        null_space = np.linalg.svd(A)[2][rank:]
        if np.abs(null_space[:, names[target]]).max(initial=0) > 1e-9:
            return None
        return tuple(int(round(v)) for v in points[names[target]])

    @staticmethod
    def names_in(parsed):
        name, rule = parsed
        return [name, *(r for r in rule[1:] if isinstance(r, str))]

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
    assert main(raw=files["test"], part=1) == "10185,13797"
    # assert main(raw=files["test"], part=2) == 35332647
    
    # # solutions
    print("\nRunning Solutions:")
    assert main(raw=files["input"], part=1) == "10364,15127"
    assert main(raw=files["input"], part=2) == "17387,11625"


def solve():
    print("\nSolving:")
    answer1 = main(raw=files["input"], part=1)
    print(f"Answer part1: {magenta_color}{answer1}{reset_color}")
    answer2 = main(raw=files["input"], part=2)
    print(f"Answer part2: {magenta_color}{answer2}{reset_color}")


if __name__ == "__main__":
    run_tests()
    solve()
