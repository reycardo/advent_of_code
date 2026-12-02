from advent_of_code.utils.tools import get_txt_files, read_input, timing_decorator
from advent_of_code.utils.colors import magenta_color, reset_color
from collections import Counter

files = get_txt_files(__file__)
#########
# Start #
#########


class Puzzle:
    waypoints = 'roygbv'
    
    def __init__(self, text_input):
        self.input = text_input
        self.program = [i for i in text_input if i][0]
        self.count_dict = Counter(self.program)

    def solve_part1(self):
        available_waypoints = self.waypoints[1:] + self.waypoints[:1]
        traveled_distance = 0
        for order in self.program:
            travel_distance = available_waypoints.index(order) + 1
            available_waypoints = available_waypoints[travel_distance:] + available_waypoints[:travel_distance]
            traveled_distance += travel_distance
        return traveled_distance


    def solve_part2(self):        
        r_distance = self.count_dict['r'] * 6
        repeat_distance = sum(max(self.count_dict[c] - 1, 0) * 6 for c in 'vbyo')
        transitions = 5 + 5 + 4 + 5

        return r_distance + repeat_distance + transitions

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
    assert main(raw=files["test2"], part=1) == 11
    assert main(raw=files["test3"], part=1) == 30
    assert main(raw=files["test4"], part=1) == 35

    # solutions
    print("\nRunning Solutions:")
    assert main(raw=files["input"], part=1) == 3544
    assert main(raw=files["input"], part=2) == 5683    


def solve():
    print("\nSolving:")
    answer1 = main(raw=files["input"], part=1)
    print(f"Answer part1: {magenta_color}{answer1}{reset_color}")
    answer2 = main(raw=files["input"], part=2)
    print(f"Answer part2: {magenta_color}{answer2}{reset_color}")


if __name__ == "__main__":
    run_tests()
    solve()
