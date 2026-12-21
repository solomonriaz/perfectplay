"""Connect Four on small boards: a perfect player, and tree search that has to find its way.

A position is two integers. Each column takes height + 1 bits, bottom up, and the extra bit stays
empty so that lines cannot wrap around.
"""

from __future__ import annotations

import math
import random
from functools import cache
from typing import NamedTuple


class Board(NamedTuple):
    width: int
    height: int


class Position(NamedTuple):
    mine: int  # stones of the player to move
    all: int


EMPTY = Position(0, 0)


@cache
def _layout(board: Board) -> tuple[tuple[int, int], ...]:
    """(lowest cell, top cell) of every column, the middle ones first."""
    step = board.height + 1
    order = sorted(range(board.width), key=lambda c: abs(2 * c - board.width + 1))
    return tuple((1 << c * step, 1 << c * step + board.height - 1) for c in order)


def moves(board: Board, p: Position) -> list[int]:
    """The cells a stone can land in, as single bits."""
    found = []
    for bottom, top in _layout(board):
        if not p.all & top:
            column = (top << 1) - bottom
            found.append((p.all + bottom) & column)
    return found


def won(board: Board, stones: int) -> bool:
    step = board.height + 1
    for shift in (1, step, step - 1, step + 1):
        pairs = stones & (stones >> shift)
        if pairs & (pairs >> 2 * shift):
            return True
    return False


def play(p: Position, cell: int) -> Position:
    return Position(p.mine ^ p.all, p.all | cell)


class Solver:
    """Exact values by alpha-beta: 1 the player to move wins, 0 a draw, -1 loses."""

    def __init__(self, board: Board) -> None:
        self.board = board
        self.known: dict[Position, tuple[int, int]] = {}  # lowest and highest possible value

    def value(self, p: Position, low: int = -1, high: int = 1) -> int:
        options = moves(self.board, p)
        if not options:
            return 0
        theirs = p.mine ^ p.all
        forced = 0
        for cell in options:
            if won(self.board, p.mine | cell):
                return 1
            if won(self.board, theirs | cell):
                forced |= cell
        if forced:
            if forced & (forced - 1):
                return -1  # two threats at once, and only one can be stopped
            options = [forced]
        floor, ceiling = self.known.get(p, (-1, 1))
        low, high = max(low, floor), min(high, ceiling)
        if low >= high:
            return floor if floor >= high else ceiling
        best, first_low = -1, low
        for cell in options:
            best = max(best, -self.value(play(p, cell), -high, -low))
            low = max(low, best)
            if low >= high:
                break
        if best <= first_low:
            self.known[p] = (floor, best)
        elif best >= high:
            self.known[p] = (best, ceiling)
        else:
            self.known[p] = (best, best)
        return best

    def after(self, p: Position) -> dict[int, int]:
        """The value of every move for the player making it."""
        return {
            cell: 1 if won(self.board, p.mine | cell) else -self.value(play(p, cell))
            for cell in moves(self.board, p)
        }


def search(board: Board, p: Position, budget: int, rng: random.Random, explore: float = 1.0) -> int:
    """Monte Carlo tree search (UCT). Plays `budget` random games and returns the most tried move."""
    root = _Node(board, p)
    for _ in range(budget):
        node, path = root, []
        while node.children and not node.untried:
            log = math.log(node.visits)
            node, parent = max(
                ((child, node) for child in node.children),
                key=lambda pair: (
                    1 - pair[0].score / pair[0].visits + explore * math.sqrt(log / pair[0].visits)
                ),
            )
            path.append(parent)
        if node.untried:
            cell = node.untried.pop(rng.randrange(len(node.untried)))
            child = _Node(board, play(node.position, cell), cell)
            node.children.append(child)
            path.append(node)
            node = child
        path.append(node)
        # Scores are for the player to move: 1 a win, 0.5 a draw, 0 a loss.
        score = node.result if node.result is not None else _playout(board, node.position, rng)
        for seen in reversed(path):
            seen.visits += 1
            seen.score += score
            score = 1 - score
    return max(root.children, key=lambda c: c.visits).cell


class _Node:
    __slots__ = ("cell", "children", "position", "result", "score", "untried", "visits")

    def __init__(self, board: Board, position: Position, cell: int = 0) -> None:
        self.position, self.cell = position, cell
        self.visits, self.score = 0, 0.0
        self.children: list[_Node] = []
        self.result: float | None = None
        self.untried = moves(board, position)
        if won(board, position.mine ^ position.all):
            self.result, self.untried = 0.0, []
        elif not self.untried:
            self.result = 0.5


def _playout(board: Board, p: Position, rng: random.Random) -> float:
    mine_to_move = True
    while options := moves(board, p):
        cell = options[rng.randrange(len(options))]
        if won(board, p.mine | cell):
            return 1.0 if mine_to_move else 0.0
        p, mine_to_move = play(p, cell), not mine_to_move
    return 0.5


def show(board: Board, p: Position) -> str:
    """X is the player to move."""
    rows = []
    for row in reversed(range(board.height)):
        cells = (1 << c * (board.height + 1) + row for c in range(board.width))
        rows.append(" ".join("X" if p.mine & b else "O" if p.all & b else "." for b in cells))
    return "\n".join(rows)
