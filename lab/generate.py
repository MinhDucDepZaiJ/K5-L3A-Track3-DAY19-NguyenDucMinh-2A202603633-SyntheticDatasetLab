"""Run a seeded offline policy and keep the verifier's full audit trail."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from random import Random

from lab.environment import MOVES, State, Task, reset, shortest, step, verify


def sample(task: Task, rng: Random) -> list[str]:
    """Rank local moves by weight and distance with seeded exploration."""
    state = State()
    visited = {state.position}
    path = []
    while state.position != task.goal:
        options = []
        for action in MOVES:
            try:
                candidate = step(task, state, action)
            except ValueError:
                continue
            if candidate.position in visited:
                continue
            distance = sum(abs(a - b) for a, b in zip(task.goal, candidate.position))
            score = candidate.cost - state.cost + 2 * distance + rng.uniform(0, 4)
            options.append((score, action, candidate))
        if not options:
            break
        _, action, state = min(options)
        path.append(action)
        visited.add(state.position)
    return path


def summarize(rows: list[dict]) -> dict:
    counts = Counter(row["verdict"]["reason"] for row in rows)
    outcomes = defaultdict(set)
    for row in rows:
        outcomes[row["task_id"]].add(row["verdict"]["pass"])
    return {
        "tasks": len(outcomes), "attempts": len(rows), "kept": counts["ok"],
        "rejected": len(rows) - counts["ok"],
        "pass_rate": counts["ok"] / len(rows),
        "tasks_with_pass": sum(True in values for values in outcomes.values()),
        "tasks_with_mixed_results": sum(len(values) == 2 for values in outcomes.values()),
        "reasons": dict(sorted(counts.items())),
    }


def generate(first_seed: int, tasks: int, attempts: int) -> list[dict]:
    rows = []
    for seed in range(first_seed, first_seed + tasks):
        task = reset(seed)
        optimum, reference = shortest(task)
        if not verify(task, reference)["pass"]:
            raise RuntimeError(f"Reference failed for seed {seed}")
        for attempt in range(attempts):
            policy_seed = seed * 100_003 + attempt
            actions = sample(task, Random(policy_seed))
            rows.append({
                "task_id": f"grid-{seed:04d}", "task_seed": seed, "attempt": attempt,
                "policy": "seeded_local_grid_policy_v1", "policy_seed": policy_seed,
                "task": {"grid": task.grid, "budget": task.budget, "start": [0, 0],
                         "goal": task.goal},
                "reference_cost": optimum, "actions": actions,
                "verdict": verify(task, actions),
            })
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first-seed", type=int, default=100)
    parser.add_argument("--tasks", type=int, default=30)
    parser.add_argument("--attempts", type=int, default=6)
    parser.add_argument("--out", type=Path, default=Path("data"))
    args = parser.parse_args()
    if args.tasks < 1 or not 0 < args.attempts <= 100_003:
        parser.error("tasks must be positive and attempts must be in 1..100003")
    rows = generate(args.first_seed, args.tasks, args.attempts)
    args.out.mkdir(parents=True, exist_ok=True)
    for name, outcome in (("kept", True), ("rejected", False)):
        content = "".join(json.dumps(row, ensure_ascii=False) + "\n"
                          for row in rows if row["verdict"]["pass"] is outcome)
        (args.out / f"{name}.jsonl").write_text(content, encoding="utf-8", newline="\n")
    summary = json.dumps(summarize(rows), indent=2) + "\n"
    (args.out / "metrics.json").write_text(summary, encoding="utf-8", newline="\n")
    print(summary, end="")


if __name__ == "__main__":
    main()
