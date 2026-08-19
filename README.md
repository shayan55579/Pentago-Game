# Pentago-Game

An implementation of the board game **Pentago** in Python.
The UI is built with **Pygame** and the AI opponent uses a **minimax search
with alpha-beta pruning** over full Pentago moves (marble placement *and*
quadrant twist).

![Menu](Pentago%20Pygame-2/screenshot.png)
![Gameplay](Pentago%20Pygame-2/screenshot1.png)
![Game over](Pentago%20Pygame-2/screenshot2.png)

## Rules

- Black moves first.
- A turn consists of two mandatory parts:
  1. **Place** a marble in any empty hole.
  2. **Twist** one of the four 3×3 blocks by 90° (clockwise or
     counter-clockwise) using the arrow buttons around the board.
- The first player with **five marbles in a row** (horizontally, vertically
  or diagonally) — after placing *or* twisting — wins.
- If a twist creates five-in-a-row for **both** players, or the board fills
  up, the game is a draw.

## Controls

| Input | Action |
|-------|--------|
| Mouse click | place a marble / press a twist button |
| `R` | restart the current game |
| `M` | back to the main menu |
| `ESC` | quit |

Game modes (chosen on the start screen): *Two players*, *Vs AI · casual*
(random moves) and *Vs AI · smart* (2-ply minimax — you play Black).

## Run it

```bash
pip install -r requirements.txt
cd "Pentago Pygame-2"
python3 main.py
```

## Run the tests

```bash
python3 tests/test_game.py     # 13 logic checks, no display needed
```

## Project structure

```
Pentago Pygame-2/
├── main.py            # event loop, turn phases, menu & game-over states
└── Pentago/
    ├── constans.py    # geometry, colors, rotation-button layout
    ├── game.py        # board state, twists, win/draw detection, move gen
    ├── board.py       # all pygame drawing and mouse hit-testing
    └── AI.py          # random + minimax (alpha-beta) opponent
tests/test_game.py     # engine tests (rotations, wins, AI quality)
scripts/make_screenshots.py
```
