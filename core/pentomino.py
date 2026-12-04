from core.board import board
from core.piece import piece
from setting import COLORS
Y_Shape = [(0,0),(0,1),(0,2),(0,3),(1,1)]
L_Shape = [(0,0),(0,1),(0,2),(0,3),(0,4)]
T_Shape = [(0,0),(0,1),(0,2),(1,1),(2,1)]
Plus_Shape = [(0,1),(1,1),(2,1),(1,0),(1,2)]
W_Shape = [(1,0),(2,0),(0,1),(0,2),(1,1)]
C_Shape = [(0,0),(0,2),(1,0),(1,1),(1,2)]
LL_Shape = [(0,0),(1,0),(2,0),(2,1),(2,2)]
LLL_Shape = [(0,0),(1,0),(2,0),(3,0),(0,1)]
P_Shape = [(0,0),(0,1),(0,2),(1,1),(1,2)]
Z_Shape = [(0,0),(0,1),(1,1),(2,1),(2,2)]
ZZ_Shape = [(0,0),(1,0),(1,1),(2,1),(3,1)]
ZZZ_Shape = [(0,1),(1,0),(1,1),(2,0),(1,2)]

class pentomino_game:
    def __init__(self):
        self.__board = board(6,10,margin=150)
        self.__tileList = [
            piece( Y_Shape, COLORS["red"], 0, 0),
            piece( T_Shape, COLORS["blue"], 0, 0),
            piece( L_Shape, COLORS["yellow"], 0, 0),
            piece( Plus_Shape, COLORS["cyan"], 0, 0), 
            piece( W_Shape, COLORS["brown"], 0, 0),
            piece( C_Shape, COLORS["indigo"], 0, 0), 
            piece( LL_Shape, COLORS["yellow"], 0, 0),
            piece( P_Shape, COLORS["red"], 0, 0),
            piece( Z_Shape, COLORS["orange"], 0, 0),
            piece( ZZ_Shape, COLORS["pink"], 0, 0),
            piece( ZZZ_Shape, COLORS["lime"], 0, 0),  
            piece(LLL_Shape, COLORS["pink"],0,0),         
        ]
        
    def get_board(self):
        return self.__board    

    def get_pieces(self):
        return self.__tileList

    #take a piece off the board
    def pick_up(self, p):
        if p.get_grid_pos() is not None:
            row = p.get_grid_pos()[0]
            col = p.get_grid_pos()[1]
            self.__board.clear(p.get_blocks(), row, col)
            p.set_grid_pos(None)

    #put a piece on the board with its top-left at (row,col)
    #returns True is it fitted, False if not
    def drop(self, p, row, col):
        if self.__board.can_place(p.get_blocks(), row, col):
            self.__board.place(p.get_blocks(), row, col)
            p.set_grid_pos((row, col))
            return True
        return False

    def is_solved(self):
        return self.__board.is_full()