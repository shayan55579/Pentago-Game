"""All drawing / hit-testing for the Pentago UI (pygame)."""
import math

import pygame

from .constans import (WIDTH, HEIGHT, BOARD_X, BOARD_Y, BOARD_SIZE, CELL,
                       BLOCK, HOLE_R, PANEL_PAD, BTN_R, ROT_BUTTONS,
                       EMPTY, BLACK_P, RED_P, DRAW,
                       BG_COLOR, PANEL_COLOR, DARK, WHITE, BLACK, RED, YELLOW)
from .game import BLOCK_ORIGINS

NAVY = (38, 92, 190)
NAVY_HI = (66, 122, 220)
MARBLE_HL = {BLACK_P: (90, 90, 90), RED_P: (250, 150, 140)}
PLAYER_NAME = {BLACK_P: "Black", RED_P: "Red"}

# menu buttons: (rect, mode, ai_level)
_MENU_W, _MENU_H = 340, 54
MENU_BUTTONS = [
    (pygame.Rect(WIDTH // 2 - _MENU_W // 2, 300, _MENU_W, _MENU_H), "pvp", None),
    (pygame.Rect(WIDTH // 2 - _MENU_W // 2, 368, _MENU_W, _MENU_H), "ai", 0),
    (pygame.Rect(WIDTH // 2 - _MENU_W // 2, 436, _MENU_W, _MENU_H), "ai", 2),
]
_MENU_LABELS = ["Two players", "Vs AI  ·  casual", "Vs AI  ·  smart"]


def cell_center(row, col):
    """Pixel centre of board cell ``(row, col)``."""
    return (BOARD_X + col * CELL + CELL // 2,
            BOARD_Y + row * CELL + CELL // 2)


def pos_to_cell(pos):
    """Map a pixel position to ``(row, col)`` or None if outside the board."""
    x, y = pos
    if not (BOARD_X <= x < BOARD_X + BOARD_SIZE and
            BOARD_Y <= y < BOARD_Y + BOARD_SIZE):
        return None
    return (y - BOARD_Y) // CELL, (x - BOARD_X) // CELL


def hit_button(pos):
    """Which rotation button (if any) covers ``pos``? -> (block, clockwise)."""
    x, y = pos
    for (bx, by), block, clockwise in ROT_BUTTONS:
        if (x - bx) ** 2 + (y - by) ** 2 <= (BTN_R + 6) ** 2:
            return block, clockwise
    return None


class Board:
    def __init__(self):
        self.font_big = pygame.font.SysFont("arial", 54, bold=True)
        self.font_mid = pygame.font.SysFont("arial", 26, bold=True)
        self.font_small = pygame.font.SysFont("arial", 17)

    # ------------------------------------------------------------------
    # primitives
    # ------------------------------------------------------------------
    @staticmethod
    def _draw_arrow_button(win, center, clockwise, active, hovered):
        fill = YELLOW if (active and hovered) else (WHITE if active else
                                                    (208, 216, 216))
        pygame.draw.circle(win, fill, center, BTN_R)
        pygame.draw.circle(win, DARK, center, BTN_R, 3)

        cx, cy = center
        r = BTN_R - 10
        if clockwise:                       # arrow travels clockwise
            a0, a1 = math.radians(130), math.radians(-150)
            tang = lambda a: (math.sin(a), math.cos(a))       # noqa: E731
        else:                               # counter-clockwise
            a0, a1 = math.radians(50), math.radians(330)
            tang = lambda a: (-math.sin(a), -math.cos(a))     # noqa: E731

        pts = [(cx + r * math.cos(a0 + (a1 - a0) * i / 24),
                cy - r * math.sin(a0 + (a1 - a0) * i / 24))
               for i in range(25)]
        pygame.draw.lines(win, DARK, False, pts, 4)

        tx, ty = tang(a1)
        ex, ey = pts[-1]
        tip = (ex + tx * 9, ey + ty * 9)
        nx, ny = -ty, tx
        pygame.draw.polygon(win, DARK, [tip,
                                        (ex + nx * 6, ey + ny * 6),
                                        (ex - nx * 6, ey - ny * 6)])

    @staticmethod
    def _draw_marble(win, row, col, player, highlight=False):
        x, y = cell_center(row, col)
        color = BLACK if player == BLACK_P else RED
        pygame.draw.circle(win, DARK, (x, y), HOLE_R + 2)
        pygame.draw.circle(win, color, (x, y), HOLE_R)
        pygame.draw.circle(win, MARBLE_HL[player], (x - 9, y - 9), 7)
        if highlight:
            pygame.draw.circle(win, YELLOW, (x, y), 7)
            pygame.draw.circle(win, DARK, (x, y), 7, 2)

    # ------------------------------------------------------------------
    # screens
    # ------------------------------------------------------------------
    def draw_menu(self, win, mouse_pos=None):
        win.fill(BG_COLOR)
        title = self.font_big.render("PENTAGO", True, WHITE)
        win.blit(title, title.get_rect(center=(WIDTH // 2, 160)))
        sub = self.font_small.render(
            "place a marble, twist a block — five in a row wins", True, WHITE)
        win.blit(sub, sub.get_rect(center=(WIDTH // 2, 208)))

        for (rect, _mode, _lvl), label in zip(MENU_BUTTONS, _MENU_LABELS):
            hovered = mouse_pos and rect.collidepoint(mouse_pos)
            pygame.draw.rect(win, YELLOW if hovered else WHITE, rect,
                             border_radius=12)
            pygame.draw.rect(win, DARK, rect, 3, border_radius=12)
            txt = self.font_mid.render(label, True, DARK)
            win.blit(txt, txt.get_rect(center=rect.center))

    def draw_game(self, win, game, phase, player, last_move=None,
                  hover_btn=None, message=None):
        win.fill(BG_COLOR)

        # quadrant panels (highlight the one under the mouse in rotate phase)
        for block, (br, bc) in BLOCK_ORIGINS.items():
            rect = pygame.Rect(BOARD_X + bc * CELL - PANEL_PAD,
                               BOARD_Y + br * CELL - PANEL_PAD,
                               BLOCK + 2 * PANEL_PAD, BLOCK + 2 * PANEL_PAD)
            active = (phase == "rotate" and hover_btn is not None and
                      hover_btn[0] == block)
            pygame.draw.rect(win, NAVY_HI if active else NAVY, rect,
                             border_radius=26)
            pygame.draw.rect(win, DARK, rect, 3, border_radius=26)

        # holes + marbles
        for row in range(6):
            for col in range(6):
                x, y = cell_center(row, col)
                if game.grid[row][col] == EMPTY:
                    pygame.draw.circle(win, DARK, (x, y), HOLE_R + 2)
                    pygame.draw.circle(win, WHITE, (x, y), HOLE_R)
                else:
                    self._draw_marble(win, row, col, game.grid[row][col],
                                      highlight=(row, col) == last_move)

        # rotation buttons
        for center, block, clockwise in ROT_BUTTONS:
            hovered = (hover_btn is not None and
                       hover_btn == (block, clockwise))
            self._draw_arrow_button(win, center, clockwise,
                                    active=phase == "rotate", hovered=hovered)

        # status / hint text in the free ring between the buttons
        if message is None:
            who = PLAYER_NAME[player]
            message = (f"{who}: place a marble" if phase == "place"
                       else f"{who}: twist a block")
        txt = self.font_mid.render(message, True, WHITE)
        win.blit(txt, txt.get_rect(center=(WIDTH // 2, 36)))
        hint = self.font_small.render("R — restart        M — menu", True, WHITE)
        win.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 18)))

    def draw_gameover(self, win, result):
        overlay = pygame.Surface((BOARD_SIZE + 60, 190), pygame.SRCALPHA)
        overlay.fill((0, 40, 36, 210))
        rect = overlay.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        win.blit(overlay, rect)
        inner = rect.inflate(-10, -10)
        pygame.draw.rect(win, WHITE, inner, 3, border_radius=14)

        if result == DRAW:
            big = "It's a draw!"
        else:
            big = f"{PLAYER_NAME[result]} wins!"
        txt = self.font_big.render(big, True, WHITE)
        win.blit(txt, txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 34)))
        small = self.font_small.render(
            "R — play again          M — main menu", True, WHITE)
        win.blit(small, small.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 52)))
