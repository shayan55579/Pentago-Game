"""Pentago game logic (no rendering code in here).

A turn in Pentago has two mandatory parts:
    1. place a marble in any empty hole
    2. twist one of the four 3x3 quadrants by 90 degrees (clockwise or not)

A player wins by having five (or more) marbles in a row, horizontally,
vertically or diagonally, after either part of the turn.  If the rotation
gives *both* players five in a row the game is a draw.
"""
import numpy as np

from .constans import EMPTY, BLACK_P, RED_P, DRAW

# ---------------------------------------------------------------------------
# All 32 five-cell windows on a 6x6 board
# ---------------------------------------------------------------------------
WINDOWS = []
# horizontal
for _r in range(6):
    for _c in range(2):
        WINDOWS.append([(_r, _c + k) for k in range(5)])
# vertical
for _c in range(6):
    for _r in range(2):
        WINDOWS.append([(_r + k, _c) for k in range(5)])
# diagonal top-left -> bottom-right
for _r in range(2):
    for _c in range(2):
        WINDOWS.append([(_r + k, _c + k) for k in range(5)])
# diagonal bottom-left -> top-right
for _r in range(2):
    for _c in range(2):
        WINDOWS.append([(_r + 4 - k, _c + k) for k in range(5)])

_W_ROWS = np.array([[p[0] for p in w] for w in WINDOWS])
_W_COLS = np.array([[p[1] for p in w] for w in WINDOWS])

# Quadrant -> (top-left row, top-left col).  1=TL 2=TR 3=BL 4=BR
BLOCK_ORIGINS = {1: (0, 0), 2: (0, 3), 3: (3, 0), 4: (3, 3)}


class Game:
    """Mutable board state plus the rules of Pentago."""

    def __init__(self, grid=None, marked=0):
        if grid is None:
            self.grid = np.zeros((6, 6), dtype=np.int8)
        else:
            self.grid = grid.copy()
        self.marked = marked

    # -- basic helpers ------------------------------------------------------
    def copy(self):
        return Game(self.grid, self.marked)

    def is_empty(self, row, col):
        return bool(self.grid[row][col] == EMPTY)

    def is_full(self):
        return self.marked >= 36

    def place(self, row, col, player):
        """Place a marble.  Returns True on success."""
        if not (0 <= row < 6 and 0 <= col < 6):
            return False
        if self.grid[row][col] != EMPTY:
            return False
        self.grid[row][col] = player
        self.marked += 1
        return True

    # alias kept for compatibility with the old code base
    mark_squers = place

    def rotate(self, block, clockwise=True):
        """Twist quadrant ``block`` (1-4) by 90 degrees."""
        br, bc = BLOCK_ORIGINS[block]
        k = -1 if clockwise else 1          # np.rot90 is counter-clockwise
        sub = self.grid[br:br + 3, bc:bc + 3]
        self.grid[br:br + 3, bc:bc + 3] = np.rot90(sub, k=k)

    def apply_move(self, move, player):
        """Apply a full Pentago move ``(row, col, block, clockwise)``."""
        row, col, block, clockwise = move
        self.place(row, col, player)
        self.rotate(block, clockwise)

    # -- win / draw detection ------------------------------------------------
    def has_five(self, player):
        """True if ``player`` owns any complete five-cell window."""
        vals = self.grid[_W_ROWS, _W_COLS]          # (32 windows, 5 cells)
        return bool((vals == player).all(axis=1).any())

    def result(self):
        """Current game result.

        Returns one of: 0 (game on), BLACK_P, RED_P or DRAW.
        """
        five1 = self.has_five(BLACK_P)
        five2 = self.has_five(RED_P)
        if five1 and five2:
            return DRAW                 # rotation gave both players five
        if five1:
            return BLACK_P
        if five2:
            return RED_P
        if self.is_full():
            return DRAW
        return 0

    # -- move generation (used by the AI) -------------------------------------
    def _placement_cells(self):
        """Empty cells worth considering for placement.

        Everything within Chebyshev distance 2 of an existing marble covers
        every block that contains a marble completely, so no relevant
        placement is ever pruned.  On an (almost) empty board we fall back to
        all empty cells.
        """
        cells = []
        if self.marked == 0:
            return [(r, c) for r in range(6) for c in range(6)]
        occupied = np.argwhere(self.grid != EMPTY)
        for r in range(6):
            for c in range(6):
                if self.grid[r][c] == EMPTY:
                    d = np.abs(occupied - [r, c]).max(axis=1).min()
                    if d <= 2:
                        cells.append((r, c))
        if not cells:   # extremely defensive: never return an empty list
            return [(r, c) for r in range(6) for c in range(6)
                    if self.grid[r][c] == EMPTY]
        return cells

    def candidate_moves(self, player):
        """All distinct ``(row, col, block, clockwise)`` moves.

        Rotating an empty/full-block often produces identical boards, so
        moves are de-duplicated by the board they produce.
        """
        moves = []
        seen = set()
        for row, col in self._placement_cells():
            base = self.grid.copy()
            base[row][col] = player
            for block, (br, bc) in BLOCK_ORIGINS.items():
                sub = base[br:br + 3, bc:bc + 3]
                if not sub.any():
                    # rotating a fully empty block changes nothing: one rep
                    rotations = [(True, sub)]
                else:
                    rotations = [(True, np.rot90(sub, k=-1)),
                                 (False, np.rot90(sub, k=1))]
                for clockwise, rotated in rotations:
                    new_grid = base.copy()
                    new_grid[br:br + 3, bc:bc + 3] = rotated
                    key = new_grid.tobytes()
                    if key not in seen:
                        seen.add(key)
                        moves.append((row, col, block, clockwise))
        return moves

    # -- legacy helpers kept so old snippets do not crash ----------------------
    def emty_squers(self, row, col):
        return self.is_empty(row, col)

    def getEmptySquers(self):
        return [(r, c) for r in range(6) for c in range(6)
                if self.grid[r][c] == EMPTY]

    def final_state(self):
        return self.result()
