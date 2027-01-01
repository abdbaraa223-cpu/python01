import random
import sys
from collections import deque


GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)


def get_neighbors(state):
    """Return all valid states reachable in one move."""
    zero = state.index(0)
    row, col = divmod(zero, 3)

    moves = []

    if row > 0:
        moves.append(zero - 3)
    if row < 2:
        moves.append(zero + 3)
    if col > 0:
        moves.append(zero - 1)
    if col < 2:
        moves.append(zero + 1)

    neighbors = []

    for position in moves:
        new_state = list(state)
        new_state[zero], new_state[position] = (
            new_state[position],
            new_state[zero]
        )
        neighbors.append(tuple(new_state))

    return neighbors


def is_solvable(state):
    """Check whether the puzzle can reach the goal state."""
    numbers = [n for n in state if n != 0]
    inversions = 0

    for i in range(len(numbers)):
        for j in range(i + 1, len(numbers)):
            if numbers[i] > numbers[j]:
                inversions += 1

    return inversions % 2 == 0


def generate_puzzle():
    """Generate a random solvable puzzle."""
    state = list(GOAL)

    for _ in range(30):
        state = random.choice(get_neighbors(tuple(state)))

    return tuple(state)


def print_puzzle(state):
    """Display the puzzle as a 3x3 grid."""
    for i in range(0, 9, 3):
        print(*state[i:i + 3])


def reconstruct_path(parent, state):
    """Reconstruct a path from the initial state."""
    path = []

    while state is not None:
        path.append(state)
        state = parent[state]

    return path[::-1]


def solve_dfs(initial):
    """Find the first solution using Depth-First Search."""
    stack = [initial]
    visited = {initial}
    parent = {initial: None}

    while stack:
        current = stack.pop()

        if current == GOAL:
            return reconstruct_path(parent, current)

        for neighbor in get_neighbors(current):
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor] = current
                stack.append(neighbor)

    return None


def solve_bfs(initial):
    """Find the shortest solution using Breadth-First Search."""
    queue = deque([initial])
    visited = {initial}
    parent = {initial: None}

    while queue:
        current = queue.popleft()

        if current == GOAL:
            return reconstruct_path(parent, current)

        for neighbor in get_neighbors(current):
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor] = current
                queue.append(neighbor)

    return None


def main():
    if len(sys.argv) == 1:
        initial = generate_puzzle()

    elif len(sys.argv) == 10:
        try:
            initial = tuple(int(x) for x in sys.argv[1:])
        except ValueError:
            print("Error: All puzzle values must be integers.")
            return

        if sorted(initial) != list(range(9)):
            print("Error: Enter each number from 0 to 8 exactly once.")
            return

    else:
        print("Usage: python3 puzzle_solver_ad.py [9 puzzle numbers]")
        return

    print("Initial state of the puzzle:")
    print_puzzle(initial)

    print("Solving the puzzle...")

    if not is_solvable(initial):
        print("Puzzle is unsolvable!")
        return

    shortest_solution = solve_bfs(initial)

    if shortest_solution is None:
        print("Puzzle is unsolvable!")
        return

    shortest_moves = len(shortest_solution) - 1

    print(f"Solving in {shortest_moves} moves")
    print(f"Shortest path found: {shortest_moves} moves")

    for step, state in enumerate(shortest_solution[1:], start=1):
        print(f"Step {step}:")
        print_puzzle(state)


if __name__ == "__main__":
    main()
