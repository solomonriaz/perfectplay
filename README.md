# perfectplay

[![tests](https://github.com/solomonriaz/perfectplay/actions/workflows/tests.yml/badge.svg)](https://github.com/solomonriaz/perfectplay/actions/workflows/tests.yml)

Scores tree search on Connect Four against perfect play. An exact solver knows
the right answer to every position, so there is no need to guess how good a
move was. With 100 simulated games per move, search finds a perfect move 84% of the
time. With 3,000 it is still only 91%.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/results-dark.svg">
  <img src="assets/results-light.svg" alt="More simulations help, with less and less to gain. none, a random move 34%; 10 48%; 30 68%; 100 84%; 300 87%; 1,000 90%; 3,000 91%">
</picture>

## Inspired by Google DeepMind

[AlphaZero](https://deepmind.google/blog/alphazero-shedding-new-light-on-chess-shogi-and-go/)
learned chess, shogi and Go by playing against itself, with a neural network
guiding a Monte Carlo tree search. I wanted to know what the search does
on its own, in a game small enough to check every answer.

This is an independent project. It is not affiliated with Google DeepMind. There is
no neural network here and nothing is learned.

## How it works

- **The solver** uses alpha-beta search on bitboards with a table of known
  positions. It returns the exact value: win, draw or loss.
- **The search** (UCT) plays random games from the position. It tries promising
  moves more often and returns the move it tried most.

A move is perfect when it keeps the best result the position allows. If the
position can be won, a move that only draws is a mistake.

The solver is checked against
[John Tromp's table](https://tromp.github.io/c4/c4.html) of solved board sizes
(4×4, 5×4, 4×5 and 6×4) and against plain minimax on 60 random positions.

## Results

From `results.json`, written by `python benchmark.py`. 400 random positions on a
6×5 board with 10 to 14 stones, all with at least one wrong move.

| Simulated games per move | Perfect moves | When a win is possible | When only a draw is |
|---:|---:|---:|---:|
| none, a random move | 34% | 35% | 32% |
| 10 | 48% | 47% | 52% |
| 30 | 68% | 71% | 57% |
| 100 | 84% | 85% | 80% |
| 300 | 87% | 89% | 79% |
| 1,000 | 90% | 91% | 85% |
| 3,000 | 91% | 93% | 84% |

## What I take from it

Search gets good fast and then slows down. The first 100 games bring 49 points,
the next 2,900 bring 8. Random games are a poor guide when only one reply
punishes a mistake, because random players rarely find that reply. AlphaZero replaced
them with a network that judges the position.

Positions that can only be drawn stay harder, and with 89 of them the small ups
and downs in the last column are noise.

## Run it

```bash
pip install -e ".[dev]"   # no dependencies besides the test tools
python benchmark.py       # half a minute
pytest -q
```

```python
import random
from perfectplay import EMPTY, Board, Solver, search

board = Board(width=5, height=4)
Solver(board).value(EMPTY)  # 0, a draw
search(board, EMPTY, 1000, random.Random(0))  # the cell to play, as a bit
```

## Limitations

- Positions come from random play, so many of them would never appear between
  good players.
- One exploration constant (1.0) for all budgets. Tuning it per budget could
  move the numbers.
- The solver is pure Python. It takes seconds for an empty 6×4 board and is
  not meant for the full 7×6 game from the start.

## License

MIT, for the code in this repository.
