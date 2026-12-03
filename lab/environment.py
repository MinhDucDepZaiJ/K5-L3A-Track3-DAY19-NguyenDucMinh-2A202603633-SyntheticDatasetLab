"""Weighted grid tasks and deterministic replay for Lab 19."""
from dataclasses import dataclass
from heapq import heappop, heappush
from random import Random

MOVES = {"N": (-1, 0), "S": (1, 0), "W": (0, -1), "E": (0, 1)}
Position = tuple[int, int]


@dataclass(frozen=True)
class Task:
    grid: tuple[tuple[int, ...], ...]
    budget: int

    @property
    def goal(self) -> Position:
        return len(self.grid) - 1, len(self.grid[0]) - 1


@dataclass(frozen=True)
class State:
    position: Position = (0, 0)
    cost: int = 0


def step(task: Task, state: State, action: str) -> State:
    if type(action) is not str or action not in MOVES:
        raise ValueError("invalid_action")
    dr, dc = MOVES[action]
    r, c = state.position[0] + dr, state.position[1] + dc
    if not (0 <= r < len(task.grid) and 0 <= c < len(task.grid[0])):
        raise ValueError("out_of_bounds")
    weight = task.grid[r][c]
    if weight == 0:
        raise ValueError("blocked_cell")
    return State((r, c), state.cost + weight)


def shortest(task: Task) -> tuple[int, list[str]]:
    queue = [(0, (0, 0), ())]
    best = {(0, 0): 0}
    while queue:
        cost, position, path = heappop(queue)
        if cost != best[position]:
            continue
        if position == task.goal:
            return cost, list(path)
        for action in MOVES:
            try:
                candidate = step(task, State(position, cost), action)
            except ValueError:
                continue
            if candidate.cost < best.get(candidate.position, float("inf")):
                best[candidate.position] = candidate.cost
                heappush(queue, (candidate.cost, candidate.position, path + (action,)))
    raise ValueError("unreachable")


def reset(seed: int) -> Task:
    rng = Random(seed)
    size = 5 + seed % 2
    grid = [[rng.randint(1, 6) if rng.random() > 0.19 else 0
             for _ in range(size)] for _ in range(size)]
    # Plant a traversable corridor, while allowing cheaper routes elsewhere.
    corridor = ["S"] * (size - 1) + ["E"] * (size - 1)
    rng.shuffle(corridor)
    r = c = 0
    grid[r][c] = 1
    for action in corridor:
        dr, dc = MOVES[action]
        r, c = r + dr, c + dc
        grid[r][c] = grid[r][c] or rng.randint(1, 6)
    cells = tuple(map(tuple, grid))
    optimum, _ = shortest(Task(cells, 0))
    return Task(cells, optimum + 3)


def verify(task: Task, output: object) -> dict:
    state = State()
    visited = {state.position}

    def verdict(reason: str, checked: int) -> dict:
        return {"pass": reason == "ok", "reason": reason, "checked_steps": checked,
                "position": list(state.position), "cost": state.cost}

    if type(output) is not list:
        return verdict("invalid_format", 0)
    if len(output) > sum(len(row) for row in task.grid) - 1:
        return verdict("too_many_steps", 0)
    for index, action in enumerate(output):
        if state.position == task.goal:
            return verdict("trailing_actions", index)
        try:
            state = step(task, state, action)
        except ValueError as error:
            return verdict(str(error), index)
        if state.position in visited:
            return verdict("repeated_cell", index + 1)
        visited.add(state.position)
        if state.cost > task.budget:
            return verdict("over_budget", index + 1)
    return verdict("ok" if state.position == task.goal else "wrong_goal", len(output))
