"""AI opponent for Pentago.

Level 0 plays random (but legal) moves.
Level 1 plays greedy one-ply minimax.
Level 2 searches two plies with alpha-beta pruning, so it spots its own
winning moves *and* blocks the opponent's immediate threats.

A "move" is a full Pentago turn: (row, col, block, clockwise).
"""
import random

from .constans import BLACK_P, RED_P, DRAW
from .game import Game, _W_ROWS, _W_COLS

WIN_SCORE = 10_000_000
# value of a window containing N of my marbles (and none of the opponent's)
LINE_VALUES = (0, 1, 10, 100, 1000, 10_000)


class AI:
    def __init__(self, level=2, player=RED_P):
        self.level = level
        self.player = player
        self.opponent = BLACK_P if player == RED_P else RED_P

    # ------------------------------------------------------------------
    # evaluation
    # ------------------------------------------------------------------
    def _evaluate_board(self, game):
        """Static score of ``game`` from this AI's point of view."""
        vals = game.grid[_W_ROWS, _W_COLS]              # (32, 5)
        mine = (vals == self.player).sum(axis=1)
        theirs = (vals == self.opponent).sum(axis=1)
        score = 0
        for n_mine, n_theirs in zip(mine, theirs):
            if n_theirs == 0:                            # open for me
                s = LINE_VALUES[n_mine]
                if s:
                    score += s
                    if n_mine == 3:                      # extra weight: one away
                        score += LINE_VALUES[3]
            elif n_mine == 0:                            # open for opponent
                s = LINE_VALUES[n_theirs]
                if s:
                    score -= s
                    if n_theirs == 3:
                        score -= LINE_VALUES[3]
        return score

    # ------------------------------------------------------------------
    # minimax with alpha-beta pruning
    # ------------------------------------------------------------------
    def _minimax(self, game, depth, alpha, beta, maximizing):
        result = game.result()
        if result != 0:
            if result == self.player:
                return WIN_SCORE + depth          # prefer faster wins
            if result == self.opponent:
                return -WIN_SCORE - depth
            return 0                              # draw
        if depth == 0:
            return self._evaluate_board(game)

        mover = self.player if maximizing else self.opponent
        if maximizing:
            value = -WIN_SCORE * 2
            for move in game.candidate_moves(mover):
                child = game.copy()
                child.apply_move(move, mover)
                value = max(value, self._minimax(child, depth - 1,
                                                 alpha, beta, False))
                alpha = max(alpha, value)
                if beta <= alpha:
                    break
            return value
        else:
            value = WIN_SCORE * 2
            for move in game.candidate_moves(mover):
                child = game.copy()
                child.apply_move(move, mover)
                value = min(value, self._minimax(child, depth - 1,
                                                 alpha, beta, True))
                beta = min(beta, value)
                if beta <= alpha:
                    break
            return value

    # ------------------------------------------------------------------
    # public API
    # ------------------------------------------------------------------
    def evaluate(self, game):
        """Return the best ``(row, col, block, clockwise)`` move for `game`."""
        moves = game.candidate_moves(self.player)
        if not moves:
            return None
        if self.level <= 0:
            return random.choice(moves)

        depth = 1 if self.level == 1 else 2
        best_moves = []
        best_value = -WIN_SCORE * 2
        alpha, beta = -WIN_SCORE * 2, WIN_SCORE * 2
        for move in moves:
            child = game.copy()
            child.apply_move(move, self.player)
            value = self._minimax(child, depth - 1, alpha, beta, False)
            if value > best_value:
                best_value = value
                best_moves = [move]
            elif value == best_value:
                best_moves.append(move)
            alpha = max(alpha, value)
        return random.choice(best_moves)
