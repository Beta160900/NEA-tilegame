
#make board in to grid 2D 0,1
def make_grid(rows, cols, pieces):
    grid = [[0] * cols for _ in range(rows)]
    for p in pieces:
        if p.get_grid_pos() is not None:
            top, left = p.get_grid_pos()
            for (r, c) in p.get_blocks():
                grid[top + r][left + c] = 1
    return grid

class BackTracking:
    def __init__(self, _board, _pieces):
        self.__name = "back_tracking"
        self.__rows = len(_board)
        self.__cols = len(_board[0])
        self.__board = []
        for r in range(self.__rows):
            row = []
            for c in range(self.__cols):
                if _board[r][c]:
                    row.append(1)
                else:
                    row.append(0)
            self.__board.append(row)
        self.__pieces = _pieces
        self.__usePieces = [False] * len(self.__pieces)
        for i in range(len(self.__pieces)):
            if self.__pieces[i].get_grid_pos() is not None:
                self.__usePieces[i] = True
        self.__orientations = []
        for p in self.__pieces:
            self.__orientations.append(p.get_all_orientations())
        self.__solution = []  
        self.__steps = 0    
        self.__solved=False

    def get_name(self):
        return self.__name

    def get_solution(self):
        return self.__solution

    def get_steps(self):
        return self.__steps

    def is_solved(self):
        return self.__solved

    # def solve(self):
    #     self.__solution = []
    #     self.__steps = 0
    #     empty = 0
    #     for row in self.__board:
    #         empty += row.count(0)
    #     needed = 0
    #     for i in range(len(self.__pieces)):
    #         if not self.__usePieces[i]:
    #             needed += len(self.__pieces[i].get_blocks())
    #     if empty != needed:
    #         return False
    #     if not self.__floodfillCheck():
    #         return False
    #     return self.__solvePentomino()

    def solve(self):
        for move in self.solve_steps():
            pass
        return self.__solved

    def solve_steps(self):
        self.__solution=[]
        self.__steps = 0
        self.__solved = False
        empty = 0
        for row in self.__board:
            empty +=row.count(0)
        needed = 0
        for i in range(len(self.__pieces)):
            if not self.__usePieces[i]:
                needed +=len(self.__pieces[i].get_blocks())
        if empty != needed:
            return
        if not self.__floodfillCheck():
            return
        self.__solved = yield from self.__solvePentomino()

    def __solvePentomino(self):
        cell = self.__firstEmpty()
        if cell is None:
            return True                       
        row = cell[0]
        col = cell[1]
        for i in range(len(self.__pieces)):
            if self.__usePieces[i]:
                continue
            for blocks in self.__orientations[i]:
                # every cell above / left of (row,col) is already full, so the piece
                # must cover (row,col) with its FIRST block (blocks[0]).
                # Line that block up with the cell to get the piece's top-left.
                top = row - blocks[0][0]
                left = col - blocks[0][1]
                if self.__checkPlace(blocks, top, left):
                    self.__steps += 1
                    self.__place(blocks, top, left)
                    self.__usePieces[i] = True
                    self.__solution.append((i, blocks, top, left))
                    yield ("place", i, blocks, top, left, cell)
                    if self.__floodfillCheck():   # every empty region is a multiple of 5
                        if (yield from self.__solvePentomino()):
                            return True
                    else: yield ("prune", i, blocks, top, left, cell)
                    # undo, then try the next orientation / piece
                    self.__solution.pop()
                    self.__usePieces[i] = False
                    self.__remove(blocks, top, left)
                    yield("remove",i,blocks,top,left,cell)
        return False                          # nothing fits this cell -> backtrack

    # first empty cell, reading left to right, top to bottom
    def __firstEmpty(self):
        for r in range(self.__rows):
            for c in range(self.__cols):
                if self.__board[r][c] == 0:
                    return (r, c)
        return None

    def __checkPlace(self, blocks, top, left):
        for block in blocks:
            r = top + block[0]
            c = left + block[1]
            if r < 0 or r >= self.__rows or c < 0 or c >= self.__cols:
                return False                  # off the board
            if self.__board[r][c] != 0:
                return False                  # overlaps another piece
        return True

    def __place(self, blocks, top, left):
        for block in blocks:
            self.__board[top + block[0]][left + block[1]] = 1

    def __remove(self, blocks, top, left):
        for block in blocks:
            self.__board[top + block[0]][left + block[1]] = 0

    # flood fill every empty region; if any region's size isn't a multiple of 5
    # it can never be filled with pentominoes, so stop searching this branch now
    def __floodfillCheck(self):
        seen = [[False] * self.__cols for _ in range(self.__rows)]
        for r in range(self.__rows):
            for c in range(self.__cols):
                if self.__board[r][c] == 0 and not seen[r][c]:
                    if self.__regionSize(r, c, seen) % 5 != 0:
                        return False
        return True

    def __regionSize(self, start_r, start_c, seen):
        stack = [(start_r, start_c)]
        seen[start_r][start_c] = True
        size = 0
        while stack:
            r, c = stack.pop()
            size += 1
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr = r + dr
                nc = c + dc
                if 0 <= nr < self.__rows and 0 <= nc < self.__cols:
                    if self.__board[nr][nc] == 0 and not seen[nr][nc]:
                        seen[nr][nc] = True
                        stack.append((nr, nc))
        return size


class DLX:
    def __init__(self):
        self.__name = "dlx"

#bits board
#SAT solving