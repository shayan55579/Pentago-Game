"""Shared constants: window geometry, board layout and colors.

NOTE: the module keeps the historic misspelled name ``constans`` so older
imports keep working.
"""

WIDTH, HEIGHT = 700, 700
ROWS, COLS = 6, 6

# Board geometry. The 6x6 board is centred with a ring around it that holds
# the eight rotation buttons (two per quadrant).
BOARD_SIZE = 504                      # 6 cells of 84 px
BOARD_X = (WIDTH - BOARD_SIZE) // 2   # 98
BOARD_Y = (HEIGHT - BOARD_SIZE) // 2  # 98
CELL = BOARD_SIZE // 6                # 84
BLOCK = CELL * 3                      # 252 (one 3x3 quadrant)
HOLE_R = 30                           # radius of a board hole / marble
PANEL_PAD = 8                         # padding of the blue quadrant panels

# Rotation buttons: ((x, y), block, clockwise).
# block numbering: 1 = top-left, 2 = top-right, 3 = bottom-left, 4 = bottom-right
BTN_R = 26
RING = 49                             # ring centre coordinate (top/left/... margins)
ROT_BUTTONS = [
    ((BOARD_X + BLOCK // 2, RING), 1, True),
    ((RING, BOARD_Y + BLOCK // 2), 1, False),
    ((BOARD_X + BOARD_SIZE - BLOCK // 2, RING), 2, False),
    ((WIDTH - RING, BOARD_Y + BLOCK // 2), 2, True),
    ((WIDTH - RING, BOARD_Y + BOARD_SIZE - BLOCK // 2), 4, False),
    ((BOARD_X + BOARD_SIZE - BLOCK // 2, HEIGHT - RING), 4, True),
    ((BOARD_X + BLOCK // 2, HEIGHT - RING), 3, True),
    ((RING, BOARD_Y + BOARD_SIZE - BLOCK // 2), 3, False),
]

# Player ids (grid cell values)
EMPTY, BLACK_P, RED_P = 0, 1, 2
DRAW = 3  # special result code

# Colors (RGB)
BG_COLOR = (28, 170, 156)
PANEL_COLOR = (24, 140, 128)
RED = (220, 50, 47)
GREEN = (0, 255, 0)
WHITE = (250, 250, 250)
BLACK = (30, 30, 30)
BLUE = (0, 0, 255)
YELLOW = (255, 210, 40)
GREY = (90, 90, 90)
DARK = (15, 90, 82)
