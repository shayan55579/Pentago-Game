"""Pentago — main entry point.

Game rules
----------
* Black moves first.
* A turn is: (1) place a marble in any empty hole, (2) twist one of the four
  3x3 quadrants 90° (click one of the eight arrow buttons in the ring).
* First player with five marbles in a row (after placing *or* twisting) wins.
* If a twist gives both players five in a row, or the board fills up, the
  game is a draw.

Controls: mouse to play, R restarts, M returns to the menu, ESC quits.
"""
import pygame

from Pentago.constans import WIDTH, HEIGHT, BLACK_P, RED_P, DRAW
from Pentago.game import Game
from Pentago.board import Board, MENU_BUTTONS, pos_to_cell, hit_button
from Pentago.AI import AI

pygame.init()
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pentago")


def other(player):
    return BLACK_P if player == RED_P else RED_P


def main():
    ui = Board()
    clock = pygame.time.Clock()

    state = "menu"              # menu | play | over
    game, mode, ai = None, None, None
    phase = "place"             # place | rotate
    player = BLACK_P
    result = 0
    last_move = None

    def start(new_mode, ai_level):
        nonlocal game, mode, ai, phase, player, result, last_move, state
        game = Game()
        mode = new_mode
        ai = AI(level=ai_level, player=RED_P) if new_mode == "ai" else None
        phase = "place"
        player = BLACK_P
        result = 0
        last_move = None
        state = "play"

    def finish_turn():
        """Evaluate the position and hand over to the next player."""
        nonlocal result, phase, player, state
        result = game.result()
        if result != 0:
            state = "over"
        else:
            phase = "place"
            player = other(player)

    def ai_turn():
        """Run one full AI turn with visible intermediate steps."""
        nonlocal result, last_move, state
        ui.draw_game(WIN, game, phase, player, last_move,
                     message="Red (AI) is thinking…")
        pygame.display.update()
        pygame.time.delay(400)

        move = ai.evaluate(game.copy())
        if move is None:                       # no moves left -> draw
            result = DRAW
            state = "over"
            return
        row, col, block, clockwise = move

        # 1) place
        game.place(row, col, player)
        last_move = (row, col)
        result = game.result()
        ui.draw_game(WIN, game, "rotate", player, last_move)
        pygame.display.update()
        if result != 0:
            state = "over"                     # five in a row by placement
            pygame.time.delay(500)
            return
        # 2) twist
        pygame.time.delay(600)
        game.rotate(block, clockwise)
        result = game.result()
        ui.draw_game(WIN, game, "place", player, last_move)
        pygame.display.update()
        if result != 0:
            state = "over"
        else:
            finish_turn()

    while True:
        mouse = pygame.mouse.get_pos()
        hover_btn = hit_button(mouse) if state == "play" and phase == "rotate" else None

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return
                if event.key == pygame.K_m:
                    state = "menu"
                if event.key == pygame.K_r and state in ("play", "over"):
                    start(mode, ai.level if ai else None)

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if state == "menu":
                    for rect, m, lvl in MENU_BUTTONS:
                        if rect.collidepoint(event.pos):
                            start(m, lvl)
                            break
                elif state == "play" and not (mode == "ai" and player == ai.player):
                    if phase == "place":
                        cell = pos_to_cell(event.pos)
                        if cell and game.is_empty(*cell):
                            game.place(*cell, player)
                            last_move = cell
                            result = game.result()
                            if result != 0:
                                state = "over"          # won by placement
                            else:
                                phase = "rotate"
                    elif phase == "rotate":
                        btn = hit_button(event.pos)
                        if btn:
                            game.rotate(*btn)
                            finish_turn()

        # ------------------------------------------------------------ drawing
        if state == "menu":
            ui.draw_menu(WIN, mouse)
        else:
            ui.draw_game(WIN, game, phase, player, last_move, hover_btn)
            if state == "over":
                ui.draw_gameover(WIN, result)
        pygame.display.update()

        # AI plays red and acts on its own
        if state == "play" and mode == "ai" and player == ai.player:
            ai_turn()

        clock.tick(60)


if __name__ == "__main__":
    main()
