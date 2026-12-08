
#make board in to grid 2D 0,1
def make_grid(rows, cols, pieces):
    grid = [[0] * cols for _ in range(rows)]
    for p in pieces:
        if p.get_grid_pos() is not None:
            top, left = p.get_grid_pos()
            for (r, c) in p.get_blocks():
                grid[top + r][left + c] = 1
    return grid


#I need to edit it for any other game apart from pentominoes!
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
        self.__count=0

    def get_name(self):
        return self.__name

    def get_solution(self):
        return self.__solution

    def get_steps(self):
        return self.__steps

    # def is_solved(self):
    #     return self.__solved

    def is_solved(self):
        return self.__count>0
    def get_count(self):
        return self.__count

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

    # def solve(self):
    #     for move in self.solve_steps():
    #         pass
    #     return self.__solved

    def solve(self):
        for move in self.solve_steps():
            if move[0] == "solution":
                return True
        return False

    def solve_steps(self):
        self.__solution=[]
        self.__steps = 0
        self.__count = 0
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
        yield from self.__solvePentomino()

    def __solvePentomino(self):
        cell = self.__firstEmpty()
        if cell is None:
            self.__count +=1
            yield("solution",None,None,None,None,None)
            return                     
        row = cell[0]
        col = cell[1]
        for i in range(len(self.__pieces)):
            if self.__usePieces[i]:
                continue
            for blocks in self.__orientations[i]:
                top = row - blocks[0][0]
                left = col - blocks[0][1]
                if self.__checkPlace(blocks, top, left):
                    self.__steps += 1
                    self.__place(blocks, top, left)
                    self.__usePieces[i] = True
                    self.__solution.append((i, blocks, top, left))
                    yield ("place", i, blocks, top, left, cell)
                    if self.__floodfillCheck():
                        yield from self.__solvePentomino()
                    else: yield ("prune", i, blocks, top, left, cell)
                    self.__solution.pop()
                    self.__usePieces[i] = False
                    self.__remove(blocks, top, left)
                    yield("remove",i,blocks,top,left,cell)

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


class _Node:
    def __init__(self,column=None, row_id=None):
        self.left=self
        self.right=self
        self.up=self
        self.down=self
        self.column = column
        self.row_id=row_id
class _Column(_Node):
    def __init__(self,name):
        super().__init__()
        self.column = self
        self.size=0
        self.name=name
class DLX:
    def __init__(self,_board,_pieces):
        self.__name = "dlx"
        self.__rows=len(_board)
        self.__cols=len(_board[0])
        self.__pieces=_pieces
        self.__solution = []
        self.__steps = 0
        self.__count = 0
        self.__placements = []
        self.__possible = True
        self.__root=_Column("root")
        self.__build(_board)
    def get_name(self):
        return self.__name
    def get_solution(self):
        return self.__solution
    def get_steps(self):
        return self.__steps
    def is_solved(self):
        return self.__count>0
    def get_count(self):
        return self.__count
    def get_row_count(self):
        return len(self.__placements)

    def solve_steps(self):
        self.__solution=[]
        self.__steps = 0
        self.__count = 0
        if not self.__possible:
            return
        yield from self.__search()

    def __build(self,board):
        columns = {}
        needed = 0
        empty = 0
        for i in range(len(self.__pieces)):
            if self.__pieces[i].get_grid_pos() is None:
                columns[("piece",i)]=self.__addColumn(("piece",i))
                needed+=len(self.__pieces[i].get_blocks())
        for r in range(self.__rows):
            for c in range(self.__cols):
                if not board[r][c]:
                    columns[("cell",r,c)]=self.__addColumn(("cell",r,c))
                    empty +=1
        if empty != needed:
            self.__possible=False
            return
        for i in range(len(self.__pieces)):
            if ("piece",i) not in columns:
                continue
            for blocks in self.__pieces[i].get_all_orientations():
                for top in range(self.__rows):
                    for left in range(self.__cols):
                        row=[columns[("piece",i)]]
                        for block in blocks:
                            key = ("cell",top+block[0],left+block[1])
                            if key not in columns:
                                row=None
                                break
                            row.append(columns[key])
                        if row is not None:
                            self.__addRow(row,(i,blocks,top,left))
    def __addColumn(self,name):
        col=_Column(name)
        col.right=self.__root
        col.left=self.__root.left
        self.__root.left.right=col
        self.__root.left=col
        return col

    def __addRow(self, columns, placement):
        row_id=len(self.__placements)
        self.__placements.append(placement)
        first = None
        for col in columns:
            node = _Node(col, row_id)
            node.down = col
            node.up=col.up
            col.up.down=node
            col.up=node
            col.size+=1
            if first is None:
                first = node
            else:
                node.right = first
                node.left = first.left
                first.left.right = node
                first.left = node

    #--dancing line take col out and every row that uses it would clash
    def __cover(self,col):
        col.right.left=col.left
        col.left.right=col.right
        i = col.down
        while i is not col:
            j=i.right
            while j is not i:
                j.down.up=j.up
                j.up.down=j.down
                j.column.size -=1
                j=j.right
            i=i.down
    #exactly the reverse of cover, in the reverse order
    def __uncover(self, col):
        i=col.up
        while i is not col:
            j = i.left
            while j is not i:
                j.column.size+=1
                j.down.up = j
                j.up.down = j
                j=j.left
            i=i.up
        col.right.left=col
        col.left.right=col

    def __chooseColumn(self):
        best=None
        col=self.__root.right
        while col is not self.__root:
            if best is None or col.size<best.size:
                best=col
            col = col.right
        return best
    #some cell or piece can no loger be coverd by anything
    def __deadEnd(self):
        col=self.__root.right
        while col is not self.__root:
            if col.size ==0:
                return True
            col=col.right
        return False
    def __search(self):
        if self.__root.right is self.__root:
            self.__count+=1
            yield("solution",None,None,None,None,None)
            return
        col = self.__chooseColumn()
        if col.name[0]=="cell":
            cell=(col.name[1],col.name[2])
        else: cell =None
        self.__cover(col)
        row=col.down
        while row is not col:
            i, blocks,top,left=self.__placements[row.row_id]
            j=row.right
            while j is not row:
                self.__cover(j.column)
                j=j.right
            self.__steps+=1
            self.__solution.append((i,blocks,top,left))
            yield ("place",i,blocks,top,left,cell)   
            if self.__deadEnd():
                yield ("prune",i,blocks,top,left,cell)
            else: yield from self.__search()
            self.__solution.pop()
            j=row.left
            while j is not row:
                self.__uncover(j.column)
                j=j.left
            yield("remove",i, blocks, top, left, cell)
            row=row.down
        self.__uncover(col)



                        
    

#bits board
#SAT solving