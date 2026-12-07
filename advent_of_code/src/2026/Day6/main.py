from advent_of_code.utils.tools import get_txt_files, read_input, timing_decorator
from advent_of_code.utils.colors import magenta_color, reset_color
from collections import defaultdict

files = get_txt_files(__file__)
#########
# Start #
#########


class Puzzle:
    def __init__(self, text_input):
        self.input = text_input
        self.input_parsed = [self.parse_line(line) for line in text_input if line]

    @staticmethod
    def parse_line(line):
        bounds, *values = line.split(",")
        start, end = map(int, bounds.split("-", 1))
        return {start: [end, *map(int, values)]}


    def solve_part1(self):
        appended = defaultdict(list)
        for entry in self.input_parsed:
            for key, values in entry.items():
                appended[key].extend(values)
                for value in values:
                    appended[value].append(key)
        self.input_appended = dict(appended)
        self.matrix = self.build_matrix()
        return self.find_middle_of_square()

    def build_matrix(self):
        """Lay the graph out as a square grid, starting from a corner (a key with 2 neighbours)."""
        graph = self.input_appended
        corner = next(k for k, v in graph.items() if len(v) == 2)

        # Top row: walk along the border (degree <= 3) until reaching another corner.
        row = [corner]
        placed = {corner}
        current = graph[corner][0]
        while True:
            row.append(current)
            placed.add(current)
            if len(graph[current]) == 2:
                break
            current = next(n for n in graph[current] if n not in placed and len(graph[n]) <= 3)

        # Each following row: the only unplaced neighbour of the cell above is the one below.
        matrix = [row]
        for _ in range(len(row) - 1):
            next_row = [next(n for n in graph[above] if n not in placed) for above in matrix[-1]]
            placed.update(next_row)
            matrix.append(next_row)
        return matrix

    def find_middle_of_square(self):
        middle = len(self.matrix) // 2
        return self.matrix[middle][middle]

    def find_transformation(self, anchors):
        """Deduce the rotation/reflection plus shift that maps matrix coordinates onto the anchors' coordinates."""
        pos = {key: (r, c) for r, row in enumerate(self.matrix) for c, key in enumerate(row)}
        orientations = [
            lambda r, c: (r, c),
            lambda r, c: (r, -c),
            lambda r, c: (-r, c),
            lambda r, c: (-r, -c),
            lambda r, c: (c, r),
            lambda r, c: (c, -r),
            lambda r, c: (-c, r),
            lambda r, c: (-c, -r),
        ]
        (first_key, (target_r, target_c)), *others = anchors.items()
        for orient in orientations:
            r, c = orient(*pos[first_key])
            dr, dc = target_r - r, target_c - c
            if all(
                (orient(*pos[k])[0] + dr, orient(*pos[k])[1] + dc) == target
                for k, target in others
            ):
                return lambda key: (orient(*pos[key])[0] + dr, orient(*pos[key])[1] + dc)
        raise ValueError("No transformation satisfies the anchors")

    def solve_part2(self):
        self.solve_part1()
        transform = self.find_transformation({1: (47, 30), 2: (29, 59), 3: (56, 35)})
        return transform(2026)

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
    assert main(raw=files["test"], part=1) == 6
    # assert main(raw=files["test"], part=2) == 35332647
    
    # # solutions
    print("\nRunning Solutions:")
    assert main(raw=files["input"], part=1) == 1492
    assert main(raw=files["input"], part=2) == (46, 48) 


def solve():
    print("\nSolving:")
    answer1 = main(raw=files["input"], part=1)
    print(f"Answer part1: {magenta_color}{answer1}{reset_color}")
    answer2 = main(raw=files["input"], part=2)
    print(f"Answer part2: {magenta_color}{answer2}{reset_color}")


if __name__ == "__main__":
    run_tests()
    solve()
