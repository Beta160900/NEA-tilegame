import copy
import time
import pygame
from core.algorithm import BackTracking,DLX, make_grid

ROWS = 6    # same size as board(6, 10, ...) in pentomino_game
COLS = 10
SPEEDS = [0.05,0.1,0.25,0.5,1,2,5,20,100,1000]
SKIP_PER_FRAME = 3000
ALGORITHMS = [("Backtracking", BackTracking), ("DLX",DLX)]

class solution_scene:
    def __init__(self,manager):
        self.__name = "solution"
        self.__manager = manager
        self.__board = None
        self.__title_font = pygame.font.Font(None, 72)
        self.__font = pygame.font.Font(None, 32)
        self.__tiles = []
        self.__small_font = pygame.font.Font(None,24)
        #selected algorithm
        self.__algo_btn=pygame.Rect(335,500,150,70)
        self.__algorithm = 0
        self.__run_btn = pygame.Rect(500,500,220,70)
        self.__return_btn = pygame.Rect(100,500,220,70)

    
    def handle_events(self,event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.__algo_btn.collidepoint(event.pos):
                self.__algorithm = (self.__algorithm+1)% len(ALGORITHMS)
                self.__reset()
            elif self.__run_btn.collidepoint(event.pos):
                self.__start()
            return
        if event.type == pygame.KEYDOWN and self.__moves is not None:
            if event.key == pygame.K_SPACE:
                print("K_SPACE")
                self.__paused = not self.__paused
            elif event.key == pygame.K_UP:
                print("K_UP")
                self.__speed = min(self.__speed+1, len(SPEEDS)-1)
            elif event.key == pygame.K_DOWN:
                print("K_DOWN")
                self.__speed = max(self.__speed-1,0)
            elif event.key == pygame.K_RIGHT and self.__paused:
                print("NEXT MOVE")
                self.__next_move()
            elif event.key == pygame.K_RETURN and not self.__finished:
                print("KEY_RETURN")
                self.__skipping = True

    def get_name(self):
        return self.__name

    def on_enter(self,board,tiles):
        self.__board=board
        self.__player_tiles=tiles
        self.__speed = 4
        self.__reset()

    def __reset(self):
        self.__tiles = copy.deepcopy(self.__player_tiles)
        self.__start_blocks = []
        for p in self.__tiles:
            self.__start_blocks.append(list(p.get_blocks()))
        self.__solver = None
        self.__moves = None
        self.__finished = False
        self.__paused = False
        self.__skipping = False
        self.__on_solution = False
        self.__budget = 0.0
        self.__cell = None
        self.__pruned = None
        self.__placed = 0
        self.__pruned_count = 0
        self.__undone=0
        self.__solutions = 0

    def __start(self):
        self.__reset()
        grid = make_grid(ROWS,COLS,self.__tiles)
        solver_class=ALGORITHMS[self.__algorithm][1]
        self.__solver = solver_class(grid, self.__tiles)
        self.__moves = self.__solver.solve_steps()

    def __next_move(self):
        if self.__moves is None or self.__finished:
            return None
        
        move = next(self.__moves,None)
        if move is None:
            self.__finished = True
            self.__skipping=False
            self.__cell = None
            self.__pruned = None
            return
        kind, i, blocks, top, left, cell = move
        self.__on_solution = (kind=="solution")
        if kind == "solution":
            self.__solutions +=1
            self.__paused = True
            self.__skipping = False
            self.__cell = None
            return kind
        self.__cell=cell
        p=self.__tiles[i]
        if kind == "place":
            cell_size=self.__board.get_cell()
            bx,by = self.__board.get_origin()
            p.set_blocks(blocks)
            p.set_grid_pos((top,left))
            p.set_position(bx+left*cell_size,by+top*cell_size)
            self.__pruned = None
            self.__placed +=1
        elif kind == "prune":
            self.__pruned = i
            self.__pruned_count +=1
        elif kind == "remove":
            p.set_blocks(self.__start_blocks[i])
            p.set_grid_pos(None)
            self.__pruned=None
            self.__undone+=1
        return kind
    
    def __update(self):
        if self.__moves is None:
            return
        if self.__skipping:
            for n in range(SKIP_PER_FRAME):
                if self.__next_move() in ("solution",None):
                    break
            return
        if self.__paused or self.__finished:
            return
        self.__budget +=SPEEDS[self.__speed]
        while self.__budget >=1 and not self.__finished:
            self.__next_move()
            self.__budget -=1
        

    def __text_status(self,screen):
        name = ALGORITHMS[self.__algorithm][0]
        if self.__moves is None:
            text = f"{name} selected - press run"
        elif self.__finished and self.__solutions > 0:
            text = f"{name} Seaerch finished: {self.__solutions} solutions"
        elif self.__finished:
            text= f"{name} No solution with the pieces where they are"
        elif self.__skipping:
            text=f"{name} Looking for solution {self.__solutions+1}...."
        elif self.__on_solution:
            text = f"{name} Solution {self.__solutions} found ({self.__placed} placements so far)"
        else:
            text = f"{name} Placed{self.__placed} Pruned {self.__pruned_count} Undone {self.__undone}"
        label = self.__font.render(text,True,"white")
        screen.blit(label,label.get_rect(center=(400,110)))
        if self.__moves is not None and not self.__finished:
            speed=SPEEDS[self.__speed]
            state = "PAUSED" if self.__paused else f"{speed:g} moves/frame"
            help_text = f"{state}  SPACE pause  Right step  UP/DOWN speed  ENTER next solution"
            label = self.__small_font.render(help_text,True,(190,190,190))
            screen.blit(label,label.get_rect(center=(400,475)))
            
    def __draw_outline(self,screen,blocks,x,y,cell,colour):
        for block in blocks:
            rect = pygame.Rect(x+block[1]*cell, y+block[0]*cell,cell,cell)
            pygame.draw.rect(screen,colour,rect,4)

    def __draw_button(self,screen,rect,text):
        pygame.draw.rect(screen, "white", rect,3, border_radius=8)
        label = self.__font.render(text,True,"white")
        screen.blit(label,label.get_rect(center=rect.center))

    def __draw_button_algorithm(self,screen):
        pygame.draw.rect(screen,"white", self.__algo_btn,3,border_radius=8)
        name=ALGORITHMS[self.__algorithm][0]
        label=self.__small_font.render(name,True,"white")
        screen.blit(label,label.get_rect(center=self.__algo_btn.center))

    def __draw_buttons_run(self, screen):
        self.__draw_button(screen,self.__run_btn,"run")

    def __draw_buttons_return(self, screen):
        self.__draw_button(screen,self.__return_btn,"return to game")

    def __text_title(self, screen):
        title = self.__title_font.render("Solution", True, "white")
        screen.blit(title, title.get_rect(center=(400, 60)))
    
    def draw(self, screen):
        self.__update()
        self.__board.draw(screen)
        self.__text_title(screen)
        self.__draw_buttons_run(screen)
        self.__draw_buttons_return(screen)
        self.__draw_button_algorithm(screen)
        self.__text_status(screen)
        cell=self.__board.get_cell()
        for p in self.__tiles:
            if p.get_grid_pos() is not None:
                p.draw(screen,cell)
        if self.__pruned is not None:
            p = self.__tiles[self.__pruned]
            x,y = p.get_position()
            self.__draw_outline(screen,p.get_blocks(),x,y,cell,(255,40,40))
        if self.__cell is not None:
            bx,by = self.__board.get_origin()
            x=bx+self.__cell[1]*cell
            y=by+self.__cell[0]*cell
            self.__draw_outline(screen,[(0,0)],x,y,cell,(255,230,0))