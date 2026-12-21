"""How often does tree search find a perfect move? Writes results.json. Takes under a minute."""

import json
import random
from concurrent.futures import ProcessPoolExecutor

from perfectplay import EMPTY, Board, Solver, moves, play, search, won

BOARD = Board(6, 5)
POSITIONS, BUDGETS = 400, (1, 10, 30, 100, 300, 1000, 3000)


def position(seed):
    """A random position where at least one move is a mistake, with the value of every move."""
    rng = random.Random(seed)
    while True:
        p = EMPTY
        for _ in range(rng.randint(10, 14)):
            p = play(p, rng.choice(moves(BOARD, p)))
            if won(BOARD, p.mine ^ p.all):
                break
        else:
            values = Solver(BOARD).after(p)
            if len(set(values.values())) > 1:
                return p, values


def one(seed):
    p, values = position(seed)
    best = max(values.values())
    row = {"best": best, "random": sum(v == best for v in values.values()) / len(values)}
    for budget in BUDGETS:
        cell = search(BOARD, p, budget, random.Random(seed))
        row[budget] = values[cell] == best
    return row


def share(key, among):
    return round(sum(r[key] for r in among) / len(among), 3)


if __name__ == "__main__":
    with ProcessPoolExecutor() as pool:
        rows = list(pool.map(one, range(POSITIONS), chunksize=4))
    groups = {
        "all": rows,
        "can win": [r for r in rows if r["best"] == 1],
        "can only draw": [r for r in rows if r["best"] == 0],
    }
    results = {
        "positions": {name: len(among) for name, among in groups.items()},
        "optimal": {
            name: {str(k): share(k, among) for k in ("random", *BUDGETS)}
            for name, among in groups.items()
        },
    }
    print(json.dumps(results, indent=2))
    with open("results.json", "w") as file:
        json.dump(results, file, indent=2)
