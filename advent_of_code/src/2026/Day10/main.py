from advent_of_code.utils.tools import get_txt_files, read_input, timing_decorator
from advent_of_code.utils.colors import magenta_color, reset_color
import heapq
from collections import deque
from itertools import groupby
from math import prod


files = get_txt_files(__file__)
#########
# Start #
#########


DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))


class Pocket:
    """A walled-off area of a region holding one robot and its shelter."""

    SHELTER = "S"

    def __init__(self, grid, robot):
        self.robot = robot
        self.moves = {}  # cell -> next cell for each direction (stays put if blocked)
        self.shelter = None
        self.flood_fill(grid)
        self.distance = self.distances_from_shelter()

    def flood_fill(self, grid):
        seen = {self.robot}
        queue = deque([self.robot])
        while queue:
            row, col = queue.popleft()
            if grid[row][col] == Pocket.SHELTER:
                self.shelter = (row, col)
            targets = []
            for dr, dc in DIRECTIONS:
                r, c = row + dr, col + dc
                if 0 <= r < len(grid) and 0 <= c < len(grid[r]) and grid[r][c] != "#":
                    targets.append((r, c))
                    if (r, c) not in seen:
                        seen.add((r, c))
                        queue.append((r, c))
                else:
                    targets.append((row, col))
            self.moves[(row, col)] = tuple(targets)

    def distances_from_shelter(self):
        distance = {self.shelter: 0}
        queue = deque([self.shelter])
        while queue:
            cell = queue.popleft()
            for nxt in self.moves[cell]:
                if nxt not in distance:
                    distance[nxt] = distance[cell] + 1
                    queue.append(nxt)
        return distance


class Region:
    ROBOT = "@"

    def __init__(self, grid):
        self.grid = grid
        self.robots = self.find_robots()
        self.pockets = [Pocket(grid, robot) for robot in self.robots.values()]

    def find_robots(self):
        """Robot ids follow reading order; values are (row, col) positions."""
        positions = [
            (row, col)
            for row, line in enumerate(self.grid)
            for col, char in enumerate(line)
            if char == Region.ROBOT
        ]
        return dict(enumerate(positions))

    def min_instructions(self):
        return sum(pocket.distance[pocket.robot] for pocket in self.pockets)

    def min_broadcast_instructions(self):
        """A* over the tuple of robot positions; every instruction moves all robots."""
        pockets = self.pockets
        shelters = tuple(pocket.shelter for pocket in pockets)

        def heuristic(positions):
            return max(p.distance[pos] for p, pos in zip(pockets, positions))

        start = tuple(pocket.robot for pocket in pockets)
        best = {start: 0}
        heap = [(heuristic(start), 0, start)]
        while heap:
            _, steps, positions = heapq.heappop(heap)
            if best[positions] < steps:
                continue
            if positions == shelters:
                return steps
            for d in range(len(DIRECTIONS)):
                new_positions = tuple(
                    p.moves[pos][d] for p, pos in zip(pockets, positions)
                )
                if steps + 1 < best.get(new_positions, float("inf")):
                    best[new_positions] = steps + 1
                    heapq.heappush(
                        heap,
                        (steps + 1 + heuristic(new_positions), steps + 1, new_positions),
                    )
        raise Exception("impossible")


class Puzzle:
    def __init__(self, text_input):
        self.input = text_input
        self.regions = self.parse_input()

    def parse_input(self):
        return [
            Region(list(lines))
            for is_region, lines in groupby(self.input, key=bool)
            if is_region
        ]

    def solve_part1(self):
        return prod(region.min_instructions() for region in self.regions)

    def solve_part2(self):
        return prod(region.min_broadcast_instructions() for region in self.regions)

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
    assert main(raw=files["test"], part=1) == 48384
    assert main(raw=files["test"], part=2) == 21 * 16 * 34    


def solve():
    print("\nSolving:")
    answer1 = main(raw=files["input"], part=1)
    print(f"Answer part1: {magenta_color}{answer1}{reset_color}")
    answer2 = main(raw=files["input"], part=2)
    print(f"Answer part2: {magenta_color}{answer2}{reset_color}")


if __name__ == "__main__":
    run_tests()
    solve()
