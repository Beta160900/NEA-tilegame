import pygame
from setting import COLORS
import random

min_size = 2
max_size = 15
MIN_PIECE = 2
MAX_PIECE = 10
NAMES = {3:"tromino", 4:"tetromino", 5:"pentomino", 6:"hexomino", 7:"heptomino", 8:"octomino", 9:"nonomino", 10:"decomino"}

class custom_size_scene:
    def __init__(self, manager):
        self.__name = "custom"
        self.__manager = manager
        self.__title_font = pygame.font.Font(None, 72)
        self.__font = pygame.font.Font(None, 40)
        self.__small_font=pygame.font.Font(None,30)
        self.__height_box = pygame.Rect(380,190,220,55)
        self.__width_box = pygame.Rect(380,280,220,55)
        self.__back_btn = pygame.Rect(100,500,220,70)
        self.__next_btn = pygame.Rect(500,500,220,70)
        self.on_enter()

    def get_name(self):
        return self.__name

    def on_enter(self):
        self.__text = {"height":"","width":""}
        self.__active = "height"
        self.__error = ""
        self.__hide_sizes()

    def __hide_sizes(self):
        self.__rows = None
        self.__cols = None
        self.__piece_size = None 
        self.__random_pick=False
        self.__size_btns = []
        self.__random_btn = None

    def handle_events(self,event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button ==1 :
            if self.__height_box.collidepoint(event.pos):
                self.__active="height"
            elif self.__width_box.collidepoint(event.pos):
                self.__active="width"
            elif self.__next_btn.collidepoint(event.pos):
                self.__confirm()
            elif self.__random_btn is not None and self.__random_btn.collidepoint(event.pos):
                self.__pick_random()
            elif self.__clicked_size(event.pos) is not None:
                self.__pick_size(self.__clicked_size(event.pos))
            elif self.__back_btn.collidepoint(event.pos):
                print("back cllicked")
            else: self.__active=None
        elif event.type == pygame.KEYDOWN and self.__active is not None:
            self.__error=""
            if event.key == pygame.K_BACKSPACE:
                self.__text[self.__active]=self.__text[self.__active][:-1]
            elif event.key == pygame.K_TAB:
                self.__switch_boc()
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.__active == "height":
                    self.__active = "width"
                else:
                    self.__confirm()
            elif event.unicode.isdigit() and len(self.__text[self.__active])<2:
                self.__text[self.__active]+=event.unicode
            #2ditgit max
    
    def __switch_box(self):
        if self.__active == "height":self.__active="width"
        else: self.__active=="height"

    def __confirm(self):
        for name in ("height","width"):
            if self.__text[name]=="":
                self.__error= f"please enter the {name}"
                self.__active = name
                return
            value = int(self.__text[name])
            if value<min_size or value>max_size:
                self.error=f"{name} must be between {min_size} and {max_size}"
                self.__active=name
                return
        rows=int(self.__text["height"])
        cols = int(self.__text["width"])
        if self.__rows is None:
            print("board size:", rows, "x", cols)
            self.__rows=rows
            self.__cols=cols
            self.__active = None
            if len(self.__valid_size())==0: self.__error = f"No piece size from {MIN_PIECE} to {MAX_PIECE} fits {rows*cols} squares - change the board size"
            else: self.__make_size_buttons()
            return
        if self.__piece_size is None:
            self.__error = "Choose a piece size or Random"
            return
        print("Create game:", rows, "x",cols,"piece size", self.__piece_size)
            

    def __draw_title(self,screen):
        title=self.__title_font.render("ENTER your board size",True,"white")
        rect=title.get_rect(center=(400,110))
        screen.blit(title,rect)
        pygame.draw.line(screen,"blue",(rect.left,rect.bottom+4),(rect.right,rect.bottom+1),4)

    def __draw_input(self,screen,name,box):
        label = self.__font.render(name,True,"white")
        screen.blit(label,label.get_rect(midleft=(230,box.centery)))
        if self.__active == name: colour = "blue"
        else: colour = "white"
        pygame.draw.rect(screen,colour,box,3)
        value = self.__font.render(self.__text[name],True,"white")
        value_rect = value.get_rect(midleft=(box.left+14,box.centery))
        screen.blit(value,value_rect)
        if self.__active == name and pygame.time.get_ticks()//500%2 == 0:
            x=value_rect.right+3
            pygame.draw.line(screen,"white",(x,box.top+12),(x,box.bottom-12),2)

    def __draw_button(self,screen,rect,text):
        pygame.draw.rect(screen,"white",rect,3,border_radius=8)
        label=self.__font.render(text,True,"white")
        screen.blit(label,label.get_rect(center=rect.center))

    def draw(self, screen):
        self.__draw_title(screen)
        self.__draw_input(screen,"height",self.__height_box)
        self.__draw_input(screen,"width",self.__width_box)
        if self.__error:
            label=self.__small_font.render(self.__error,True,COLORS["red"])
            screen.blit(label,label.get_rect(center=(400,390)))
        self.__draw_button(screen,self.__back_btn,"back")
        self.__draw_button(screen,self.__next_btn,"next")