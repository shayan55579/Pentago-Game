"""Logic tests for the Pentago engine (no pygame needed).

Run with:   python3 tests/test_game.py        (or: python3 -m pytest tests/)
"""
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..",
                                "Pentago Pygame-2"))

from Pentago.game import Game, BLOCK_ORIGINS            # noqa: E402
from Pentago.AI import AI                                # noqa: E402
from Pentago.constans import BLACK_P, RED_P, DRAW        # noqa: E402

CHECKS = []


def check(name):
    def deco(fn):
        CHECKS.append((name, fn))
        return fn
    return deco


def game_with(cells1=(), cells2=()):
    g = Game()
    for r, c in cells1:
        g.place(r, c, BLACK_P)
    for r, c in cells2:
        g.place(r, c, RED_P)
    return g


# ---------------------------------------------------------------------------
# rotations
# ---------------------------------------------------------------------------
@check("clockwise twist permutes a 3x3 block correctly")
def _():
    g = Game()
    vals = np.arange(1, 10, dtype=np.int8).reshape(3, 3)
    g.grid[0:3, 0:3] = vals
    g.rotate(1, clockwise=True)
    a, b, c, d, e, f, h, i, j = vals.flatten()
    expected = np.array([[h, d, a], [i, e, b], [j, f, c]], dtype=np.int8)
    assert (g.grid[0:3, 0:3] == expected).all(), g.grid[0:3, 0:3]
    assert not g.grid[3:6, :].any() and not g.grid[0:3, 3:6].any()


@check("counter-clockwise twist permutes a 3x3 block correctly")
def _():
    g = Game()
    vals = np.arange(1, 10, dtype=np.int8).reshape(3, 3)
    g.grid[3:6, 3:6] = vals
    g.rotate(4, clockwise=False)
    a, b, c, d, e, f, h, i, j = vals.flatten()
    expected = np.array([[c, f, j], [b, e, i], [a, d, h]], dtype=np.int8)
    assert (g.grid[3:6, 3:6] == expected).all(), g.grid[3:6, 3:6]
    assert not g.grid[0:3, :].any() and not g.grid[3:6, 0:3].any()


@check("twisting one block never touches the other three")
def _():
    g = game_with([(0, 0), (1, 4), (3, 2), (5, 5)], [(2, 2), (4, 4)])
    before = g.grid.copy()
    for block in (1, 2, 3, 4):
        for cw in (True, False):
            g2, br, bc = g.copy(), *BLOCK_ORIGINS[block]
            g2.rotate(block, cw)
            mask = np.ones((6, 6), dtype=bool)
            mask[br:br + 3, bc:bc + 3] = False
            assert (g2.grid[mask] == before[mask]).all()
            g3 = g2.copy()
            g3.rotate(block, not cw)          # twisting back restores
            assert (g3.grid == before).all()


# ---------------------------------------------------------------------------
# win detection
# ---------------------------------------------------------------------------
@check("horizontal / vertical / both diagonals are detected")
def _():
    assert game_with([(0, c) for c in range(1, 6)]).has_five(BLACK_P)
    assert game_with([(r, 3) for r in range(4)] +
                     [(5, 3)]).has_five(BLACK_P) is False  # only 4
    assert game_with([(r, 3) for r in range(1, 6)]).has_five(BLACK_P)
    assert game_with([(k, k + 1) for k in range(5)]).has_five(BLACK_P)      # \
    assert game_with([(4 - k, k) for k in range(5)]).has_five(BLACK_P)      # /
    assert game_with([(k + 1, k) for k in range(5)]).has_five(BLACK_P)
    assert not game_with([(0, 0), (1, 2), (2, 4)]).has_five(BLACK_P)


@check("result(): winners and both-five-is-a-draw")
def _():
    assert game_with([(0, c) for c in range(5)]).result() == BLACK_P
    g = game_with([(0, c) for c in range(5)],
                  [(5, c) for c in range(1, 6)])
    assert g.has_five(BLACK_P) and g.has_five(RED_P)
    assert g.result() == DRAW


@check("a twist can create the winning five")
def _():
    # (3,5) and (5,3) are off the diagonal; after twisting block 4 clockwise
    # they land on (3,3) and (5,5), completing (1,1)..(5,5).
    g = game_with([(1, 1), (2, 2), (4, 4), (3, 5), (5, 3)])
    assert g.result() == 0                # no five before the twist
    g.rotate(4, clockwise=True)           # (3,5)->(5,5), (5,3)->(3,3)
    assert g.has_five(BLACK_P), g.grid
    assert g.result() == BLACK_P


@check("full board with no five anywhere is a draw")
def _():
    a = [1, 1, 2, 2, 1, 1]
    b = [2, 2, 1, 1, 2, 2]
    g = Game()
    rows = [a, b, a, b, a, b]
    for r in range(6):
        for c in range(6):
            g.place(r, c, rows[r][c])
    assert g.is_full()
    assert not g.has_five(1) and not g.has_five(2), g.grid
    assert g.result() == DRAW


# ---------------------------------------------------------------------------
# move generation
# ---------------------------------------------------------------------------
@check("candidate moves are legal, unique and leave the board untouched")
def _():
    g = game_with([(2, 2), (3, 3)], [(0, 5)])
    snapshot = g.grid.copy()
    moves = g.candidate_moves(BLACK_P)
    assert moves, "no moves generated"
    outcomes = set()
    for m in moves:
        child = g.copy()
        r, c, block, cw = m
        assert child.is_empty(r, c) and 1 <= block <= 4
        child.apply_move(m, BLACK_P)
        assert child.marked == g.marked + 1
        outcomes.add(child.grid.tobytes())
    assert len(outcomes) == len(moves), "duplicate boards generated"
    assert (g.grid == snapshot).all(), "generation mutated the board"


@check("candidate moves include an immediate win when one exists")
def _():
    g = game_with([(5, c) for c in range(4)], [(0, 0), (1, 1)])
    wins = 0
    for m in g.candidate_moves(BLACK_P):
        child = g.copy()
        child.apply_move(m, BLACK_P)
        wins += child.has_five(BLACK_P)
    assert wins > 0


# ---------------------------------------------------------------------------
# AI
# ---------------------------------------------------------------------------
@check("random AI returns legal full moves")
def _():
    g = game_with([(2, 2)], [(3, 3)])
    ai = AI(level=0, player=RED_P)
    m = ai.evaluate(g)
    assert m is not None and g.is_empty(m[0], m[1]) and 1 <= m[2] <= 4


@check("AI takes an immediate winning move")
def _():
    g = game_with([(0, 0)], [(5, c) for c in range(4)])   # red needs (5,4)
    ai = AI(level=1, player=RED_P)
    m = ai.evaluate(g)
    g.apply_move(m, RED_P)
    assert g.result() == RED_P, g.grid


@check("smart AI never allows an immediate loss (blocks or breaks the four)")
def _():
    # black has four in row 0 and needs only (0,4)
    g = game_with([(0, c) for c in range(4)], [(2, 2), (3, 3), (4, 4)])
    ai = AI(level=2, player=RED_P)
    m = ai.evaluate(g)
    g.apply_move(m, RED_P)
    for human in g.candidate_moves(BLACK_P):
        child = g.copy()
        child.apply_move(human, BLACK_P)
        assert child.result() != BLACK_P, f"AI allowed immediate win: {m}"


@check("smart AI answers a fresh board quickly")
def _():
    g = game_with([(2, 2)], [(3, 3)])
    ai = AI(level=2, player=RED_P)
    t0 = time.time()
    assert ai.evaluate(g) is not None
    assert time.time() - t0 < 10, "AI is too slow"


# ---------------------------------------------------------------------------
def main():
    failed = 0
    for name, fn in CHECKS:
        try:
            fn()
        except AssertionError as exc:
            failed += 1
            print(f"FAIL  {name}\n      {exc}")
        else:
            print(f"ok    {name}")
    print(f"\n{len(CHECKS) - failed}/{len(CHECKS)} checks passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
