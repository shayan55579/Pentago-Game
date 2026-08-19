"""Render the menu / gameplay / game-over screens headlessly.

Usage:  python3 scripts/make_screenshots.py
Writes screenshot.png, screenshot1.png and screenshot2.png next to main.py.
"""
import os
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..",
                                "Pentago Pygame-2"))

import pygame                                             # noqa: E402

from Pentago.constans import WIDTH, HEIGHT, BLACK_P, RED_P, ROT_BUTTONS  # noqa
from Pentago.game import Game                                          # noqa
from Pentago.board import Board, pos_to_cell, hit_button, cell_center  # noqa

OUT = os.path.join(os.path.dirname(__file__), "..", "Pentago Pygame-2")

pygame.init()
win = pygame.display.set_mode((WIDTH, HEIGHT))
ui = Board()

# -- sanity: hit-testing round-trips --------------------------------------
for row in range(6):
    for col in range(6):
        assert pos_to_cell(cell_center(row, col)) == (row, col)
for center, block, cw in ROT_BUTTONS:
    assert hit_button(center) == (block, cw)
print("hit-testing round-trips ok")

# -- 1) menu ----------------------------------------------------------------
ui.draw_menu(win)
pygame.image.save(win, os.path.join(OUT, "screenshot.png"))

# -- 2) a mid-game position, red to twist a block ---------------------------
game = Game()
for (r, c), p in [((2, 2), BLACK_P), ((3, 4), RED_P), ((2, 1), BLACK_P),
                  ((0, 4), RED_P), ((1, 1), BLACK_P), ((3, 5), RED_P),
                  ((4, 3), BLACK_P), ((5, 2), RED_P), ((4, 4), BLACK_P)]:
    game.place(r, c, p)
ui.draw_game(win, game, phase="rotate", player=RED_P, last_move=(4, 4),
             hover_btn=(3, True))
pygame.image.save(win, os.path.join(OUT, "screenshot1.png"))

# -- 3) game over overlay ----------------------------------------------------
game.place(0, 0, BLACK_P)
game.place(1, 2, BLACK_P)
game.place(5, 5, BLACK_P)
game.place(3, 1, BLACK_P)
ui.draw_game(win, game, phase="place", player=RED_P, last_move=(3, 1))
ui.draw_gameover(win, BLACK_P)
pygame.image.save(win, os.path.join(OUT, "screenshot2.png"))

pygame.quit()
print("screenshots written")
