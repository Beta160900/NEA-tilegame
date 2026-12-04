import pygame
from core.pentomino import pentomino_game
class pentomino_scene:
    def __init__(self, manager):
        self.__name = "pentomino"
        self.__manager = manager
        self.__title_font = pygame.font.Font(None, 72)
        self.__font = pygame.font.Font(None, 32)
        self.__check_btn = pygame.Rect(500, 500, 220, 70)
        self.__solution_btn = pygame.Rect(100,500,220,70)
        self.__game = pentomino_game()
        self.__selected = None
        self.__offset_x=0
        self.__offset_y=0
    
    def get_name(self):
        return self.__name

    def handle_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.__grab(event.pos)
            if self.__check_btn.collidepoint(event.pos):
                print("check mode clicked")
                board = self.__game.get_board()
                print(board.is_full())
            elif self.__solution_btn.collidepoint(event.pos):
                print("solution mode clicked")
                board=self.__game.get_board()
                tiles=self.__game.get_pieces()
                self.__manager.change_scene("solution",board=board,tiles=tiles)
        elif event.type == pygame.MOUSEMOTION and self.__selected is not None:
            # moce the piece with the mouse, keeping the same grab point
            self.__selected.set_position(event.pos[0]-self.__offset_x, event.pos[1]-self.__offset_y)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.__selected is not None:
            self.__release()

        elif event.type == pygame.KEYDOWN and self.__selected is not None:
            if event.key == pygame.K_r:
                self.__selected.rotate()
                self.__recenter()
            elif event.key == pygame.K_f:
                self.__selected.flip_x()
                self.__recenter()
            elif event.key == pygame.K_w:
                self.__selected.flip_y()
                self.__recenter()

    def __grab(self, pos):
        cell = self.__game.get_board().get_cell()
        for p in self.__game.get_pieces():
            if p.contains(pos, cell):
                self.__selected = p
                px, py = p.get_position()
                self.__offset_x = pos[0] - px
                self.__offset_y = pos[1] - py
                self.__game.pick_up(p)
                return

    def __release(self):
        board = self.__game.get_board()
        cell = board.get_cell()
        bx,by = board.get_origin()
        px,py = self.__selected.get_position()

        row = round((py - by) / cell)
        col = round((px - bx) / cell)

        if self.__game.drop(self.__selected, row, col):
            self.__selected.set_position(bx + col*cell, by + row*cell)
        else:
            self.__selected.go_home()
        self.__selected = None

    def __recenter(self):
        cell = self.__game.get_board().get_cell()
        rows, cols = self.__selected.get_size()
        self.__offset_x = cols * cell//2
        self.__offset_y = rows *cell //2
        mx, my = pygame.mouse.get_pos()
        self.__selected.set_position(mx-self.__offset_x, my - self.__offset_y)

    def __draw_button(self, screen, rect, text):
        pygame.draw.rect(screen, "white", rect, 3, border_radius=8)
        label = self.__font.render(text, True, "white")
        screen.blit(label, label.get_rect(center=rect.center))

    def __draw_buttons_check(self, screen):
        self.__draw_button(screen, self.__check_btn, "Check")

    def __draw_buttons_solution(self, screen):
        self.__draw_button(screen, self.__solution_btn, "Solution")

    def __text_title(self, screen):
        title = self.__title_font.render("Game", True, "white")
        screen.blit(title, title.get_rect(center=(400, 60)))

    def draw(self, screen):
        board = self.__game.get_board()
        board.draw(screen)
        self.__draw_buttons_check(screen)
        self.__draw_buttons_solution(screen)
        self.__text_title(screen)
        cell=board.get_cell()
        for p in self.__game.get_pieces():
            if p is not self.__selected:
                p.draw(screen,  cell)
        if self.__selected is not None:
            self.__selected.draw(screen, cell)