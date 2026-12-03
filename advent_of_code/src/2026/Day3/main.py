from advent_of_code.utils.tools import Grid, Point, get_txt_files, read_input, timing_decorator
from advent_of_code.utils.colors import magenta_color, reset_color
from itertools import combinations

files = get_txt_files(__file__)
#########
# Start #
#########


class Puzzle:
    
    def __init__(self, text_input):
        self.input = text_input
        self.grid = Grid([list(line) for line in self.input if line])
        self.trees = [
            point
            for point in self.grid.all_points()
            if self.grid.value_at_point(point) == "#"
        ]

    def get_squares(self, axis_aligned_only=True):
        """Set of squares (each a frozenset of 4 trees) using any pair of trees as a side.
        With axis_aligned_only, only pairs sharing a row or column are considered."""
        squares = set()
        tree_set = set(self.trees)
        for a, b in combinations(self.trees, 2):
            dx, dy = b.x - a.x, b.y - a.y
            if axis_aligned_only and dx and dy:
                continue
            # rotate the side 90° to either side to get the other two corners
            for sx, sy in ((-dy, dx), (dy, -dx)):
                c = Point(b.x + sx, b.y + sy)
                d = Point(a.x + sx, a.y + sy)
                if c in tree_set and d in tree_set:
                    squares.add(frozenset((a, b, c, d)))
        return squares

    def solve_part1(self):
        return len(self.get_squares())

    def solve_part2(self):
        return len(self.get_squares(axis_aligned_only=False))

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
    assert main(raw=files["test"], part=1) == 1
    assert main(raw=files["test2"], part=1) == 1
    assert main(raw=files["test3"], part=1) == 1
    assert main(raw=files["test4"], part=1) == 1

    assert main(raw=files["test5"], part=1) == 2
    assert main(raw=files["test6"], part=1) == 2
    assert main(raw=files["test7"], part=1) == 2
    assert main(raw=files["test8"], part=1) == 2

    assert main(raw=files["test9"], part=1) == 5
    assert main(raw=files["test10"], part=1) == 30
    assert main(raw=files["test11"], part=2) == 196
    
    # solutions
    print("\nRunning Solutions:")
    assert main(raw=files["input"], part=1) == 270
    assert main(raw=files["input"], part=2) == 821    

def solve():
    print("\nSolving:")
    answer1 = main(raw=files["input"], part=1)
    print(f"Answer part1: {magenta_color}{answer1}{reset_color}")
    answer2 = main(raw=files["input"], part=2)
    print(f"Answer part2: {magenta_color}{answer2}{reset_color}")


if __name__ == "__main__":
    run_tests()
    solve()
