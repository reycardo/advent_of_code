from advent_of_code.utils.tools import get_txt_files, read_input, timing_decorator
from advent_of_code.utils.colors import magenta_color, reset_color
import sys
from collections import deque
from enum import Enum

files = get_txt_files(__file__)
#########
# Start #
#########

class TraceType(Enum):
    DAMAGED = "·"
    VERTICAL = "│"
    HORIZONTAL = "─"
    BEND_UP_RIGHT = "└"
    BEND_UP_LEFT = "┘"
    BEND_DOWN_LEFT = "┐"
    BEND_DOWN_RIGHT = "┌"
    OBSTRUCTION = "█"

PRINT_TIMES = {
    TraceType.VERTICAL: 2,
    TraceType.HORIZONTAL: 3,
    TraceType.BEND_DOWN_RIGHT: 5,
    TraceType.BEND_DOWN_LEFT: 7,
    TraceType.BEND_UP_RIGHT: 11,
    TraceType.BEND_UP_LEFT: 13,
}

CONNECTED_PIPES = {
    TraceType.VERTICAL: ((0, 1), (0, -1)),
    TraceType.HORIZONTAL: ((1, 0), (-1, 0)),
    TraceType.BEND_UP_RIGHT: ((1, 0), (0, -1)),
    TraceType.BEND_UP_LEFT: ((-1, 0), (0, -1)),
    TraceType.BEND_DOWN_LEFT: ((-1, 0), (0, 1)),
    TraceType.BEND_DOWN_RIGHT: ((1, 0), (0, 1)),
}


DIRECTIONS = ((0, -1), (0, 1), (-1, 0), (1, 0))

# Bitmask per direction; opposite bits are UP<->DOWN and LEFT<->RIGHT.
UP, DOWN, LEFT, RIGHT = 1, 2, 4, 8
BIT_STEPS = ((UP, (0, -1)), (DOWN, (0, 1)), (LEFT, (-1, 0)), (RIGHT, (1, 0)))
STEP_OF_BIT = dict(BIT_STEPS)
OPPOSITE = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}
MASK_TO_TYPE = {
    sum(bit for bit, step in BIT_STEPS if step in pipes): trace_type
    for trace_type, pipes in CONNECTED_PIPES.items()
}
TYPE_TO_MASK = {trace_type: mask for mask, trace_type in MASK_TO_TYPE.items()}


class Trace:
    __slots__ = ("trace", "coords", "trace_type", "base_print_time", "position_factor", "print_time", "distance", "inside")

    def __init__(self, trace, coords) -> None:
        self.trace = trace
        self.coords = coords
        self.trace_type = TraceType(trace)
        self.base_print_time = PRINT_TIMES.get(self.trace_type, 0)
        self.print_time = self.calc_print_time()
        self.distance = None
        self.inside = False

    def set_trace_type(self, trace_type):
        self.trace_type = trace_type
        self.trace = trace_type.value
        self.base_print_time = PRINT_TIMES.get(trace_type, 0)
        self.print_time = self.calc_print_time()

    def calc_print_time(self):
        self.position_factor = 1 + 1000 * self.coords[0] + self.coords[1]
        return self.base_print_time * self.position_factor

    def __repr__(self):
        return self.trace

    def get_connected_pipes(self):
        return CONNECTED_PIPES.get(self.trace_type)

class Puzzle:
    def __init__(self, text_input):
        self.input = text_input
        self.input_parsed = [
            [Trace(trace, (y, x)) for y, trace in enumerate(row)]
            for x, row in enumerate(self.input)
        ]        
        

    def get_trace(self, x, y):
        if 0 <= y < len(self.input_parsed) and 0 <= x < len(self.input_parsed[y]):
            return self.input_parsed[y][x]
        return None

    def deduce_shape_of_damaged_trace(self, damaged_trace):
        """Return the only possible shape for the trace, or None if still ambiguous."""
        x, y = damaged_trace.coords
        required, forbidden = set(), set()
        for dx, dy in DIRECTIONS:
            neighbour = self.get_trace(x + dx, y + dy)
            if neighbour is None or neighbour.trace_type == TraceType.OBSTRUCTION:
                forbidden.add((dx, dy))
            elif neighbour.trace_type != TraceType.DAMAGED:
                if (-dx, -dy) in CONNECTED_PIPES[neighbour.trace_type]:
                    required.add((dx, dy))
                else:
                    forbidden.add((dx, dy))
        candidates = [
            trace_type
            for trace_type, pipes in CONNECTED_PIPES.items()
            if required <= set(pipes) and not forbidden & set(pipes)
        ]
        return candidates[0] if len(candidates) == 1 else None

    def deduce_damaged_traces(self):
        # Worklist propagation: resolving a tile can only unlock its damaged neighbours.
        pending = deque(
            trace
            for row in self.input_parsed
            for trace in row
            if trace.trace_type == TraceType.DAMAGED
        )
        while pending:
            trace = pending.popleft()
            if trace.trace_type != TraceType.DAMAGED:
                continue
            shape = self.deduce_shape_of_damaged_trace(trace)
            if shape is None:
                continue
            trace.set_trace_type(shape)
            x, y = trace.coords
            for dx, dy in DIRECTIONS:
                neighbour = self.get_trace(x + dx, y + dy)
                if neighbour and neighbour.trace_type == TraceType.DAMAGED:
                    pending.append(neighbour)

    def get_main_board_print_time(self):
        main_board_print_time = 0
        for row in self.input_parsed:
            for trace in row:
                if trace.trace_type in (TraceType.DAMAGED, TraceType.OBSTRUCTION):
                    continue                
                main_board_print_time += trace.print_time
        return main_board_print_time

    def solve_part1(self):
        self.deduce_damaged_traces()
        main_board_print_time = self.get_main_board_print_time()
        return main_board_print_time

    def propagate_loop_constraints(self, allowed, required, pending):
        """Edge-level propagation; every non-obstruction tile needs exactly 2 connections."""
        width, height = self.width, self.height
        pending = deque(pending)
        touched = set(pending)
        while pending:
            i = pending.popleft()
            a, r = allowed[i], required[i]
            if r & ~a:
                return None
            count_a, count_r = bin(a).count("1"), bin(r).count("1")
            if count_a < 2 or count_r > 2:
                return None
            if count_a == 2 and r != a:
                required[i] = r = a
                touched.add(i)
            elif count_r == 2 and a != r:
                allowed[i] = a = r
                touched.add(i)
            y, x = divmod(i, width)
            for bit, (dx, dy) in BIT_STEPS:
                nx, ny = x + dx, y + dy
                if not (0 <= nx < width and 0 <= ny < height):
                    continue
                n, opposite = ny * width + nx, OPPOSITE[bit]
                if not a & bit and allowed[n] & opposite:
                    allowed[n] &= ~opposite
                    pending.append(n)
                    touched.add(n)
                if r & bit and not required[n] & opposite:
                    required[n] |= opposite
                    pending.append(n)
                    touched.add(n)
        return touched

    def has_premature_loop(self, allowed, required, total, touched):
        """True if resolved tiles close a loop that doesn't cover every trace tile.

        Only loops through tiles changed in this step can be new, so walk from those.
        """
        width = self.width
        visited = set()
        for start in touched:
            a = allowed[start]
            if start in visited or a != required[start] or bin(a).count("1") != 2:
                continue
            i, bit, length = start, a & -a, 0
            while True:
                visited.add(i)
                length += 1
                dx, dy = STEP_OF_BIT[bit]
                i += dy * width + dx
                if i == start:
                    if length < total:
                        return True
                    break
                if i in visited or allowed[i] != required[i]:
                    break
                bit = required[i] & ~OPPOSITE[bit]
        return False

    def solve_loop(self, allowed, required, pending, total):
        touched = self.propagate_loop_constraints(allowed, required, pending)
        if touched is None:
            return None
        if self.has_premature_loop(allowed, required, total, touched):
            return None
        undecided = next((i for i, a in enumerate(allowed) if a != required[i]), None)
        if undecided is None:
            return allowed
        bit = next(
            b for b, _ in BIT_STEPS if allowed[undecided] & b and not required[undecided] & b
        )
        for choose_edge in (True, False):
            next_allowed, next_required = allowed[:], required[:]
            if choose_edge:
                next_required[undecided] |= bit
            else:
                next_allowed[undecided] &= ~bit
            solution = self.solve_loop(next_allowed, next_required, [undecided], total)
            if solution is not None:
                return solution
        return None

    def solve_part2(self):
        sys.setrecursionlimit(max(sys.getrecursionlimit(), 100000))
        self.height = len(self.input_parsed)
        self.width = len(self.input_parsed[0])
        allowed, required, pending = [], [], []
        for y, row in enumerate(self.input_parsed):
            for x, trace in enumerate(row):
                if trace.trace_type == TraceType.OBSTRUCTION:
                    allowed.append(0)
                    required.append(0)
                    continue
                if trace.trace_type == TraceType.DAMAGED:
                    mask = 0
                    for bit, (dx, dy) in BIT_STEPS:
                        neighbour = self.get_trace(x + dx, y + dy)
                        if neighbour and neighbour.trace_type != TraceType.OBSTRUCTION:
                            mask |= bit
                    allowed.append(mask)
                    required.append(0)
                else:
                    allowed.append(TYPE_TO_MASK[trace.trace_type])
                    required.append(TYPE_TO_MASK[trace.trace_type])
                pending.append(y * self.width + x)
        total = len(pending)
        solution = self.solve_loop(allowed, required, pending, total)
        for row in self.input_parsed:
            for trace in row:
                if trace.trace_type == TraceType.DAMAGED:
                    index = trace.coords[1] * self.width + trace.coords[0]
                    trace.set_trace_type(MASK_TO_TYPE[solution[index]])
        return self.get_main_board_print_time()

    def solve(self, part):
        if part == 1:            
            return self.solve_part1()
        if part == 2:
            return self.solve_part2()


GLYPHS = str.maketrans(".#7FLJ-|", "·█┐┌└┘─│")


@timing_decorator
def main(raw, part):
    text_input = read_input(raw)
    input_parsed = [i.translate(GLYPHS) if i else "" for i in text_input]
    puzzle = Puzzle(input_parsed)
    return puzzle.solve(part)


def run_tests():
    print("\nRunning Tests:")    
    assert main(raw=files["test"], part=1) == 290521
    assert main(raw=files["test2"], part=1) == 50104
    assert main(raw=files["test3"], part=1) == 1853455
    assert main(raw=files["test"], part=2) == 662985    
    assert main(raw=files["test3"], part=2) == 2663193
    
    # # solutions
    print("\nRunning Solutions:")
    assert main(raw=files["input"], part=1) == 8072985006
    assert main(raw=files["input"], part=2) == 8701547557


def solve():
    print("\nSolving:")
    answer1 = main(raw=files["input"], part=1)
    print(f"Answer part1: {magenta_color}{answer1}{reset_color}")
    answer2 = main(raw=files["input"], part=2)
    print(f"Answer part2: {magenta_color}{answer2}{reset_color}")


if __name__ == "__main__":
    run_tests()
    solve()
