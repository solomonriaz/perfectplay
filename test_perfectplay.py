import random

import pytest

from perfectplay import EMPTY, Board, Position, Solver, moves, play, search, show, won


# Who wins an empty board, from John Tromp's table: https://tromp.github.io/c4/c4.html
@pytest.mark.parametrize("width, height, value", [(4, 4, 0), (5, 4, 0), (4, 5, 0), (6, 4, -1)])
def test_empty_boards_match_the_published_values(width, height, value):
    assert Solver(Board(width, height)).value(EMPTY) == value


def random_position(board, rng, stones):
    p = EMPTY
    for _ in range(stones):
        p = play(p, rng.choice(moves(board, p)))
        if won(board, p.mine ^ p.all):
            return None
    return p


def has_line(board, stones):
    """The same question asked the slow way, on a grid."""
    grid = {
        (c, r)
        for c in range(board.width)
        for r in range(board.height)
        if stones >> c * (board.height + 1) + r & 1
    }
    return any(
        all((c + i * dc, r + i * dr) in grid for i in range(4))
        for c, r in grid
        for dc, dr in ((1, 0), (0, 1), (1, 1), (1, -1))
    )


def minimax(board, p):
    if has_line(board, p.mine ^ p.all):
        return -1
    return max((-minimax(board, play(p, cell)) for cell in moves(board, p)), default=0)


def test_the_solver_agrees_with_plain_minimax():
    rng, board, checked = random.Random(0), Board(5, 4), 0
    while checked < 60:
        p = random_position(board, rng, rng.randint(12, 18))
        if p:
            solver = Solver(board)
            assert solver.value(p) == minimax(board, p), show(board, p)
            for cell, value in solver.after(p).items():
                assert value == -minimax(board, play(p, cell))
            checked += 1


def test_lines():
    rng, board = random.Random(1), Board(7, 6)
    for _ in range(3000):
        stones = sum(1 << c * 7 + r for c in range(7) for r in range(6) if rng.random() < 0.45)
        assert won(board, stones) == has_line(board, stones)


def test_search_takes_a_win_and_stops_one():
    board = Board(7, 6)
    three = sum(1 << c * 7 for c in range(3))
    fourth = 1 << 3 * 7
    other = sum(1 << c * 7 + 1 for c in range(3))
    assert search(board, Position(three, three | other), 300, random.Random(0)) == fourth
    assert search(board, Position(other, three | other), 300, random.Random(0)) == fourth


def test_same_seed_same_move():
    picks = {search(Board(6, 5), EMPTY, 50, random.Random(3)) for _ in range(5)}
    assert len(picks) == 1
