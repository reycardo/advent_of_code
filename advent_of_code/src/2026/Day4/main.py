from advent_of_code.utils.tools import get_txt_files, read_input, timing_decorator
from advent_of_code.utils.colors import magenta_color, reset_color

files = get_txt_files(__file__)
#########
# Start #
#########


class Puzzle:
    available_colors = ["r", "o", "y", "g", "b", "v"]

    missing_color = "?"

    def __init__(self, text_input):
        self.input = text_input
        self.barcodes = [line for line in self.input if line]
        


    def get_distinct_colors_of_barcode(self, barcode):
        return set(barcode) - {self.missing_color}

    def shortest_instructions(self, barcode):
        # Smallest period p where every residue class has at most one known colour
        for p in range(1, len(barcode) + 1):
            if all(
                len(self.get_distinct_colors_of_barcode(barcode[i::p])) <= 1
                for i in range(p)
            ):
                return p

    def solve_part1(self):
        return sum(self.shortest_instructions(b) for b in self.barcodes)

    def solve_part2(self):        
        self.single_barcode = "".join(b for b in self.barcodes)        
        return self.shortest_instructions(self.single_barcode)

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
    assert main(raw=files["test"], part=1) == 16
    assert main(raw=files["test2"], part=2) == 16
    
    # solutions
    print("\nRunning Solutions:")
    assert main(raw=files["input"], part=1) == 8029
    assert main(raw=files["input"], part=2) == 1605 


def solve():
    print("\nSolving:")
    answer1 = main(raw=files["input"], part=1)
    print(f"Answer part1: {magenta_color}{answer1}{reset_color}")
    answer2 = main(raw=files["input"], part=2)
    print(f"Answer part2: {magenta_color}{answer2}{reset_color}")


if __name__ == "__main__":
    run_tests()
    solve()
