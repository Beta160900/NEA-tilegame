import pygame
class piece:
    def __init__(self, shape, color, x, y):
        self.__color = color
        self.__list = shape # y = [(0,0),(0,1),(0,2),(0,3),(1,1)]
        self.__x = x
        self.__y = y
        self.__home = (x,y)
        self.__grid_pos = None

    def get_id(self):
        return self.__id

    def get_color(self):
        return self.__color

    def get_blocks(self):
        return self.__list

    def get_position(self):
        return self.__x, self.__y

    def set_position(self, x, y):
        self.__x = x
        self.__y = y

    def set_blocks(self,blocks):
        self.__list=list(blocks)

    def go_home(self):
        self.__x = self.__home[0]
        self.__y = self.__home[1]

    def get_grid_pos(self):
        return self.__grid_pos

    def set_grid_pos(self, pos):
        self.__grid_pos = pos

    #check if the mouse is on the piece
    def contains(self, pos, cell_size):
        for block in self.__list:
            r = block[0]
            c = block[1]
            rect = pygame.Rect(self.__x + c * cell_size, self.__y + r * cell_size, cell_size, cell_size)
            if rect.collidepoint(pos):
                return True
        return False

    def rotate(self):
        rotated = []
        for block in self.__list:
            r = block[0]
            c = block[1]
            rotated.append((-c, r))
        self.__list = self.__normalise(rotated)
        #rotation matrix = [[0, -1], [1, 0]] # anticlock wise rotation
    
    def flip_x(self):
        flipped = []
        for block in self.__list:
            r = block[0]
            c = block[1]
            flipped.append((r,-c))
        self.__list = self.__normalise(flipped)

    def flip_y(self):
        flipped = []
        for block in self.__list:
            r = block[0]
            c = block[1]
            flipped.append((-r,c))
        self.__list = self.__normalise(flipped)

    def change_main(pieces,i):
        block=pieces[i]
        normalised = []
        for j in range(len(pieces)):
            if j==i: normalised.append((r, c))
            else:
                r = pieces[j][0] - block[0]
                c = pieces[j][1] - block[0]
                normalised.append((r, c))
        return normalised

    def get_all_orientations(self):
        orientations=[]
        seen = set()
        shape=self.__list
        for flip in range(2):
            for turn in range(4):
                normalised = sorted(self.__normalise(shape))
                key=tuple(normalised)
                if key not in seen:
                    seen.add(key)
                    orientations.append(normalised)
                rotated=[]
                for block in shape:
                    r=block[0]
                    c=block[1]
                    rotated.append((-c,r))
                shape=rotated
            flipped=[]
            for block in shape:
                r=block[0]
                c=block[1]
                flipped.append((r,-c))
            shape=flipped
        return orientations




    @staticmethod
    def __normalise(lists):
        min_row = min(block[0] for block in lists)
        min_col = min(block[1] for block in lists)
        normalised = []
        for block in lists:
            r = block[0] - min_row
            c = block[1] - min_col
            normalised.append((r, c))
        return normalised

    def get_size(self):
        rows = max(block[0] for block in self.__list) + 1
        cols = max(block[1] for block in self.__list) + 1
        return rows, cols

    def draw(self, screen, cell_size):
        dark = (self.__color[0]*7//10, self.__color[1]*7//10, self.__color[2]*7//10)
        for block in self.__list:
            r = block[0]
            c = block[1]
            rect = pygame.Rect(self.__x + c*cell_size, self.__y + r*cell_size, cell_size, cell_size)
            pygame.draw.rect(screen, self.__color, rect)#fill the block
            pygame.draw.rect(screen, dark, rect, 2)   #darker edge