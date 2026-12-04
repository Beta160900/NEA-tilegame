import copy
import time
import pygame
from core.algorithm import BackTracking, make_grid

ROWS = 6    # same size as board(6, 10, ...) in pentomino_game
COLS = 10
SPEEDS = [0.05,0.1,0.25,0.5,1,2,5,20,100,1000]

class solution_scene:
    def __init__(self,manager):
        self.__name = "solution"
        self.__manager = manager
        self.__board = None
        self.__title_font = pygame.font.Font(None, 72)
        self.__font = pygame.font.Font(None, 32)
        self.__tiles = []
        self.__small_font = pygame.font.Font(None,24)

    def get_name(self):
        return self.__name
    
    def on_enter(self,board,tiles):
        self.__board=board
        # solve on copies, so the player's own pieces in the game don't move
        self.__tiles = copy.deepcopy(tiles)
        self.__start_blocks = []
        for p in self.__tiles:
            self.__start_blocks.append(list(p.get_blocks()))
        grid = make_grid(ROWS, COLS, self.__tiles)
        self.__solver = BackTracking(grid, self.__tiles)
        self.__moves = self.__solver.solve_steps()
        self.__finished = False
        self.__paused = False
        self.__speed = 4
        self.__budget = 0.0
        self.__cell = None
        self.__pruned = None
        self.__placed = 0
        self.__pruned_count = 0
        self.__undone=0
        # grid = make_grid(ROWS, COLS, self.__tiles)
        # solver = BackTracking(grid, self.__tiles)
        # start = time.perf_counter()
        # solved = solver.solve()
        # taken = time.perf_counter() - start
        # if solved:
        #     cell = board.get_cell()
        #     bx, by = board.get_origin()
        #     for (i, blocks, row, col) in solver.get_solution():
        #         p = self.__tiles[i]
        #         p.set_blocks(blocks)                           # the orientation it used
        #         p.set_grid_pos((row, col))
        #         p.set_position(bx + col*cell, by + row*cell)   # same maths as __release
        #     self.__message = f"Solved in {taken:.2f}s ({solver.get_steps()} placements tried)"
        # else:
        #     self.__message = "No solution with the pieces where they are"

    def __next_move(self):
        if self.__finished:
            return
        move = next(self.__moves,None)
        if move is None:
            self.__finished = True
            self.__cell = None
            self.__pruned = None
            return
        kind, i, blocks, top, left, cell = move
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
    def __update(self):
        if self.__paused or self.__finished:
            return
        self.__budget +=SPEEDS[self.__speed]
        while self.__budget >=1 and not self.__finished:
            self.__next_move()
            self.__budget -=1

    def __text_status(self,screen):
        if self.__finished and self.__solver.is_solved():
            text = f"Solved! {self.__placed} placements tried"
        elif self.__finished:
            text= "No solution with the pieces where they are"
        else:
            text = f"Placed{self.__placed} Pruned {self.__pruned_count} Undone {self.__undone}"
        label = self.__font.render(text,True,"white")
        screen.blit(label,label.get_rect(center=(400,110)))
        if not self.__finished:
            speed=SPEEDS[self.__speed]
            state = "PAUSED" if self.__paused else f"{speed:g} moves/frame"
            help_text = f"{state}  SPACE pause  Right step  UP/DOWN speed  ENTER finish"
            label = self.__small_font.render(help_text,True,(190,190,190))
            screen.blit(label,label.get_rect(center=(400,560)))
            
    def __draw_outline(self,screen,blocks,x,y,cell,colour):
        for block in blocks:
            rect = pygame.Rect(x+block[1]*cell, y+block[0]*cell,cell,cell)
            pygame.draw.rect(screen,colour,rect,4)


    def handle_events(self,event):
        if event.type != pygame.KEYDOWN:
            return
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
        elif event.key == pygame.K_RETURN:
            print("KEY_RETURN")
            while not self.__finished:
                self.__next_move()

    

    def __text_title(self, screen):
        title = self.__title_font.render("Solution", True, "white")
        screen.blit(title, title.get_rect(center=(400, 60)))
    
    def draw(self, screen):
        self.__update()
        self.__board.draw(screen)
        self.__text_title(screen)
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